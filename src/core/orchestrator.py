"""
Multi-Agent Orchestrator - Coordinates autonomous agents.
"""

import asyncio
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.agents.compliance_agent import ComplianceAgent
from src.agents.execution_agent import ExecutionAgent
from src.agents.market_agent import MarketAgent
from src.agents.optimization_agent import OptimizationAgent
from src.agents.portfolio_agent import PortfolioAgent
from src.agents.risk_agent import RiskAgent
from src.models.trade import OrderSide, OrderStatus, OrderType, TradeOrder

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates the multi-agent workflow for portfolio management.
    
    Workflow:
    1. Portfolio Agent analyzes current state
    2. Market Agent provides market conditions
    3. Risk Agent assesses risk
    4. Optimization Agent calculates optimal weights
    5. Compliance Agent validates proposed trades
    6. Execution Agent executes approved trades
    """

    def __init__(self):
        self.portfolio_agent = PortfolioAgent()
        self.market_agent = MarketAgent()
        self.risk_agent = RiskAgent()
        self.compliance_agent = ComplianceAgent()
        self.optimization_agent = OptimizationAgent()
        self.execution_agent = ExecutionAgent()

    async def process_client_portfolio(
        self,
        client_id: str,
        portfolio_id: str,
        current_date: datetime,
        scenario: str = "NORMAL",
        rebalance_threshold: float = 0.05,
    ) -> Dict[str, Any]:
        """
        Process a single client portfolio through the multi-agent workflow.
        
        Args:
            client_id: Client identifier
            portfolio_id: Portfolio identifier
            current_date: Current simulation date
            scenario: Market scenario
            rebalance_threshold: Drift threshold for rebalancing
            
        Returns:
            Workflow results dictionary
        """
        logger.info(f"Processing portfolio {portfolio_id} for client {client_id}")
        
        workflow_results = {
            "client_id": client_id,
            "portfolio_id": portfolio_id,
            "timestamp": current_date,
            "scenario": scenario,
        }
        
        try:
            # Step 1: Portfolio Analysis
            logger.debug("Step 1: Portfolio analysis")
            portfolio_context = {
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "rebalance_threshold": rebalance_threshold,
            }
            
            portfolio_decision = await self.portfolio_agent.execute(
                portfolio_context, client_id=client_id, portfolio_id=portfolio_id
            )
            workflow_results["portfolio_analysis"] = portfolio_decision.output_data
            
            needs_rebalance = portfolio_decision.output_data.get("needs_rebalance", False)
            
            # Step 2: Market Analysis (run in parallel with portfolio)
            logger.debug("Step 2: Market analysis")
            market_context = {
                "date": current_date,
                "scenario": scenario,
            }
            
            market_decision = await self.market_agent.execute(
                market_context, client_id=client_id
            )
            workflow_results["market_analysis"] = market_decision.output_data
            
            forecasts = market_decision.output_data.get("forecasts", {})
            
            # Step 3: Risk Assessment
            logger.debug("Step 3: Risk assessment")
            risk_context = {
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "forecasts": forecasts,
            }
            
            risk_decision = await self.risk_agent.execute(
                risk_context, client_id=client_id, portfolio_id=portfolio_id
            )
            workflow_results["risk_assessment"] = risk_decision.output_data
            
            risk_approved = risk_decision.output_data.get("risk_approved", False)
            
            # Decide if we should proceed with rebalancing
            if not needs_rebalance:
                logger.info(f"Portfolio {portfolio_id} does not need rebalancing")
                workflow_results["action"] = "NO_REBALANCE_NEEDED"
                workflow_results["trades_proposed"] = 0
                workflow_results["trades_executed"] = 0
                return workflow_results
            
            if not risk_approved:
                logger.warning(f"Portfolio {portfolio_id} has risk violations")
                workflow_results["action"] = "REBALANCE_BLOCKED_BY_RISK"
                workflow_results["trades_proposed"] = 0
                workflow_results["trades_executed"] = 0
                return workflow_results
            
            # Step 4: Optimization
            logger.debug("Step 4: Portfolio optimization")
            optimization_context = {
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "forecasts": forecasts,
            }
            
            optimization_decision = await self.optimization_agent.execute(
                optimization_context, client_id=client_id, portfolio_id=portfolio_id
            )
            workflow_results["optimization"] = optimization_decision.output_data
            
            trade_recommendations = optimization_decision.output_data.get(
                "trade_recommendations", []
            )
            
            if not trade_recommendations:
                logger.info(f"No trades recommended for portfolio {portfolio_id}")
                workflow_results["action"] = "NO_TRADES_RECOMMENDED"
                workflow_results["trades_proposed"] = 0
                workflow_results["trades_executed"] = 0
                return workflow_results
            
            # Step 5 & 6: Validate and Execute Trades
            logger.debug("Step 5 & 6: Trade validation and execution")
            execution_results = await self._validate_and_execute_trades(
                client_id,
                portfolio_id,
                trade_recommendations,
                market_decision.output_data.get("current_prices", {}),
            )
            
            workflow_results["execution"] = execution_results
            workflow_results["action"] = "REBALANCED"
            workflow_results["trades_proposed"] = execution_results["proposed"]
            workflow_results["trades_executed"] = execution_results["executed"]
            workflow_results["trades_rejected"] = execution_results["rejected"]
            
            logger.info(
                f"Completed processing portfolio {portfolio_id}: "
                f"{execution_results['executed']} trades executed"
            )
            
        except Exception as e:
            logger.error(f"Error processing portfolio {portfolio_id}: {e}", exc_info=True)
            workflow_results["error"] = str(e)
            workflow_results["action"] = "ERROR"
        
        return workflow_results

    async def _validate_and_execute_trades(
        self,
        client_id: str,
        portfolio_id: str,
        trade_recommendations: List[Dict[str, Any]],
        current_prices: Dict[str, float],
    ) -> Dict[str, Any]:
        """
        Validate and execute proposed trades.
        
        Args:
            client_id: Client ID
            portfolio_id: Portfolio ID
            trade_recommendations: List of trade recommendations
            current_prices: Current market prices
            
        Returns:
            Execution summary
        """
        results = {
            "proposed": 0,
            "approved": 0,
            "rejected": 0,
            "executed": 0,
            "failed": 0,
            "trades": [],
        }
        
        for trade_rec in trade_recommendations:
            try:
                # Create trade order
                order_id = f"ORD_{uuid.uuid4().hex[:12]}"
                idempotency_key = f"{portfolio_id}_{trade_rec['ticker']}_{uuid.uuid4().hex[:8]}"
                
                ticker = trade_rec["ticker"]
                side = OrderSide.BUY if trade_rec["action"] == "BUY" else OrderSide.SELL
                quantity = trade_rec["quantity"]
                price = current_prices.get(ticker, 100.0)
                total_value = quantity * price
                
                # Propose trade
                order = TradeOrder(
                    order_id=order_id,
                    client_id=client_id,
                    portfolio_id=portfolio_id,
                    ticker=ticker,
                    side=side,
                    order_type=OrderType.REBALANCE,
                    quantity=quantity,
                    price=price,
                    total_value=total_value,
                    status=OrderStatus.PROPOSED,
                    proposed_by_agent=AgentType.OPTIMIZATION.value,
                    reasoning=f"Optimization recommended: target weight {trade_rec['target_weight']:.1f}%",
                    idempotency_key=idempotency_key,
                )
                
                await order.insert()
                results["proposed"] += 1
                
                # Step 5: Compliance validation
                compliance_context = {
                    "client_id": client_id,
                    "portfolio_id": portfolio_id,
                    "order_id": order_id,
                    "proposed_trade": {
                        "ticker": ticker,
                        "side": side.value,
                        "quantity": quantity,
                        "price": price,
                        "total_value": total_value,
                    },
                }
                
                compliance_decision = await self.compliance_agent.execute(
                    compliance_context,
                    client_id=client_id,
                    portfolio_id=portfolio_id,
                    order_id=order_id,
                )
                
                compliance_passed = compliance_decision.output_data.get("compliance_passed", False)
                
                # Update order with compliance check
                order.compliance_checked = True
                order.compliance_passed = compliance_passed
                
                if compliance_passed:
                    order.status = OrderStatus.APPROVED
                    order.approved_at = datetime.utcnow()
                    await order.save()
                    results["approved"] += 1
                    
                    # Step 6: Execute trade
                    execution_context = {"order_id": order_id}
                    
                    execution_decision = await self.execution_agent.execute(
                        execution_context,
                        client_id=client_id,
                        portfolio_id=portfolio_id,
                        order_id=order_id,
                    )
                    
                    execution_success = execution_decision.output_data.get(
                        "execution_success", False
                    )
                    
                    if execution_success:
                        results["executed"] += 1
                    else:
                        results["failed"] += 1
                    
                else:
                    # Compliance rejected
                    order.status = OrderStatus.REJECTED
                    violations = compliance_decision.output_data.get("violations", [])
                    order.rejection_reason = "; ".join([v["message"] for v in violations])
                    await order.save()
                    results["rejected"] += 1
                
                results["trades"].append({
                    "order_id": order_id,
                    "ticker": ticker,
                    "side": side.value,
                    "quantity": quantity,
                    "status": order.status.value,
                })
                
            except Exception as e:
                logger.error(f"Error processing trade recommendation: {e}")
                results["failed"] += 1
        
        return results
