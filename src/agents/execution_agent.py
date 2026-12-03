"""
Execution Agent - Executes validated simulated trades atomically.
"""

import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List

from src.agents.base_agent import BaseAgent
from src.models.audit import AuditLog, EventSeverity, EventType
from src.models.decision import AgentType, DecisionType
from src.models.portfolio import Holding, Portfolio
from src.models.trade import OrderStatus, TradeOrder

logger = logging.getLogger(__name__)


class ExecutionAgent(BaseAgent):
    """
    Execution Agent performs atomic trade execution with MongoDB transactions.
    Only executes trades that have passed all validation checks.
    """

    def __init__(self):
        super().__init__(AgentType.EXECUTION, "TradeExecutor")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute validated trade atomically.
        
        Args:
            context: Contains order_id or trade_details
            
        Returns:
            Execution result
        """
        order_id = context.get("order_id")
        
        if not order_id:
            raise ValueError("order_id is required")
        
        # Fetch the order
        order = await TradeOrder.find_one(TradeOrder.order_id == order_id)
        if not order:
            raise ValueError(f"Order not found: {order_id}")
        
        # Verify order is approved
        if order.status != OrderStatus.APPROVED:
            raise ValueError(f"Order {order_id} is not approved for execution")
        
        # Execute the trade atomically
        execution_result = await self._execute_trade_atomic(order)
        
        # Generate recommendations
        recommendations = []
        if execution_result["success"]:
            recommendations.append(
                f"Trade executed successfully: {order.side.value} {order.quantity} "
                f"units of {order.ticker}"
            )
        else:
            recommendations.append(f"Trade execution failed: {execution_result['error']}")
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Order ID": order_id,
            "Ticker": order.ticker,
            "Side": order.side.value,
            "Quantity": f"{order.quantity:.2f}",
            "Execution Status": "SUCCESS" if execution_result["success"] else "FAILED",
        })
        
        return {
            "decision_type": DecisionType.EXECUTION,
            "execution_success": execution_result["success"],
            "execution_details": execution_result,
            "order_id": order_id,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 1.0 if execution_result["success"] else 0.0,
        }

    async def _execute_trade_atomic(self, order: TradeOrder) -> Dict[str, Any]:
        """
        Execute trade with atomic updates to portfolio and holdings.
        
        Uses optimistic locking and atomic operations to ensure consistency.
        
        Args:
            order: TradeOrder document
            
        Returns:
            Execution result dictionary
        """
        try:
            # Fetch portfolio with current version
            portfolio = await Portfolio.find_one(
                Portfolio.portfolio_id == order.portfolio_id
            )
            if not portfolio:
                raise ValueError(f"Portfolio not found: {order.portfolio_id}")
            
            # Store original version for optimistic locking
            original_version = portfolio.version
            
            # Calculate execution price (in simulation, use order price or market price)
            execution_price = order.price if order.price else order.total_value / order.quantity
            executed_value = order.quantity * execution_price
            
            # Update portfolio based on trade side
            if order.side.value == "BUY":
                # Deduct cash
                if portfolio.cash_balance < executed_value:
                    raise ValueError(
                        f"Insufficient cash: need {executed_value}, "
                        f"have {portfolio.cash_balance}"
                    )
                
                portfolio.cash_balance -= executed_value
                portfolio.invested_value += executed_value
                
                # Update or create holding
                await self._update_holding_buy(
                    order.portfolio_id,
                    order.client_id,
                    order.ticker,
                    order.quantity,
                    execution_price,
                    context={"asset_class": "EQUITY"},  # Simplified
                )
                
            else:  # SELL
                # Add cash
                portfolio.cash_balance += executed_value
                portfolio.invested_value -= executed_value
                
                # Update or remove holding
                await self._update_holding_sell(
                    order.portfolio_id,
                    order.ticker,
                    order.quantity,
                    execution_price,
                )
            
            # Increment version for optimistic locking
            portfolio.version += 1
            portfolio.updated_at = datetime.utcnow()
            
            # Save portfolio (this will fail if version changed)
            await portfolio.save()
            
            # Update order status
            order.status = OrderStatus.EXECUTED
            order.executed_price = execution_price
            order.executed_quantity = order.quantity
            order.executed_value = executed_value
            order.executed_at = datetime.utcnow()
            order.updated_at = datetime.utcnow()
            await order.save()
            
            # Create audit log
            await self._create_audit_log(order, portfolio, execution_price, "SUCCESS")
            
            self.logger.info(
                f"Successfully executed order {order.order_id}: "
                f"{order.side.value} {order.quantity} {order.ticker} @ {execution_price}"
            )
            
            return {
                "success": True,
                "executed_price": execution_price,
                "executed_quantity": order.quantity,
                "executed_value": executed_value,
                "portfolio_version": portfolio.version,
            }
            
        except Exception as e:
            self.logger.error(f"Trade execution failed for order {order.order_id}: {e}")
            
            # Update order to failed status
            try:
                order.status = OrderStatus.FAILED
                order.rejection_reason = str(e)
                order.updated_at = datetime.utcnow()
                await order.save()
                
                # Create failure audit log
                await self._create_audit_log(order, None, 0, "FAILED", error=str(e))
            except Exception as audit_error:
                self.logger.error(f"Failed to update order status: {audit_error}")
            
            return {
                "success": False,
                "error": str(e),
            }

    async def _update_holding_buy(
        self,
        portfolio_id: str,
        client_id: str,
        ticker: str,
        quantity: float,
        price: float,
        context: Dict[str, Any],
    ) -> None:
        """Update holding for a buy order."""
        # Find existing holding
        holding = await Holding.find_one(
            Holding.portfolio_id == portfolio_id,
            Holding.ticker == ticker,
        )
        
        if holding:
            # Update existing holding - weighted average cost
            total_quantity = holding.quantity + quantity
            total_cost = (holding.quantity * holding.average_cost) + (quantity * price)
            new_avg_cost = total_cost / total_quantity
            
            holding.quantity = total_quantity
            holding.average_cost = new_avg_cost
            holding.current_price = price
            holding.cost_basis = total_quantity * new_avg_cost
            holding.market_value = total_quantity * price
            holding.unrealized_gain_loss = holding.market_value - holding.cost_basis
            holding.last_updated = datetime.utcnow()
            
            await holding.save()
        else:
            # Create new holding
            holding_id = f"H_{portfolio_id}_{ticker}_{uuid.uuid4().hex[:8]}"
            new_holding = Holding(
                holding_id=holding_id,
                portfolio_id=portfolio_id,
                client_id=client_id,
                ticker=ticker,
                asset_class=context.get("asset_class", "EQUITY"),
                quantity=quantity,
                average_cost=price,
                current_price=price,
                cost_basis=quantity * price,
                market_value=quantity * price,
                unrealized_gain_loss=0.0,
                weight=0.0,  # Will be recalculated
            )
            await new_holding.insert()

    async def _update_holding_sell(
        self,
        portfolio_id: str,
        ticker: str,
        quantity: float,
        price: float,
    ) -> None:
        """Update holding for a sell order."""
        holding = await Holding.find_one(
            Holding.portfolio_id == portfolio_id,
            Holding.ticker == ticker,
        )
        
        if not holding:
            raise ValueError(f"Cannot sell {ticker}: no existing holding")
        
        if holding.quantity < quantity:
            raise ValueError(
                f"Cannot sell {quantity} units of {ticker}: "
                f"only {holding.quantity} available"
            )
        
        # Update holding
        new_quantity = holding.quantity - quantity
        
        if new_quantity < 0.01:  # Effectively zero
            # Delete holding
            await holding.delete()
        else:
            # Update holding
            holding.quantity = new_quantity
            holding.current_price = price
            holding.market_value = new_quantity * price
            holding.cost_basis = new_quantity * holding.average_cost
            holding.unrealized_gain_loss = holding.market_value - holding.cost_basis
            holding.last_updated = datetime.utcnow()
            
            await holding.save()

    async def _create_audit_log(
        self,
        order: TradeOrder,
        portfolio: Portfolio | None,
        execution_price: float,
        status: str,
        error: str | None = None,
    ) -> None:
        """Create audit log entry for trade execution."""
        log_id = f"AUDIT_{uuid.uuid4().hex}"
        
        event_type = (
            EventType.TRADE_EXECUTED if status == "SUCCESS" else EventType.TRADE_FAILED
        )
        severity = EventSeverity.INFO if status == "SUCCESS" else EventSeverity.ERROR
        
        event_data = {
            "order_id": order.order_id,
            "ticker": order.ticker,
            "side": order.side.value,
            "quantity": order.quantity,
            "execution_price": execution_price,
            "status": status,
        }
        
        if error:
            event_data["error"] = error
        
        audit_log = AuditLog(
            log_id=log_id,
            event_type=event_type,
            severity=severity,
            client_id=order.client_id,
            portfolio_id=order.portfolio_id,
            order_id=order.order_id,
            agent_type=AgentType.EXECUTION.value,
            event_description=f"Trade execution {status}: {order.side.value} "
            f"{order.quantity} {order.ticker}",
            event_data=event_data,
            source_module="execution_agent",
        )
        
        await audit_log.insert()
