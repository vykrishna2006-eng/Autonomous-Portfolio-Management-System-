"""
Multi-Agent Orchestrator - Coordinates autonomous agents.
ENHANCED FOR HIGH PERFORMANCE & STRESS RESISTANCE
"""

import asyncio
import logging
import uuid
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.agents.compliance_agent import ComplianceAgent
from src.agents.execution_agent import ExecutionAgent
from src.agents.market_agent import MarketAgent
from src.agents.optimization_agent import OptimizationAgent
from src.agents.portfolio_agent import PortfolioAgent
from src.agents.risk_agent import RiskAgent
from src.models.trade import OrderSide, OrderStatus, OrderType, TradeOrder
from src.core.config import settings

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates the multi-agent workflow for portfolio management.
    
    PRODUCTION FEATURES:
    - Async/await for concurrent execution
    - Error handling with retry logic
    - Performance monitoring
    - Circuit breaker pattern
    - Graceful degradation
    
    Workflow:
    1. Portfolio Agent analyzes current state
    2. Market Agent provides market conditions (PARALLEL)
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
        
        # Performance tracking
        self.total_executions = 0
        self.total_errors = 0
        self.circuit_breaker_open = False
        self.circuit_breaker_failures = 0

    async def process_client_portfolio(
        self,
        client_id: str,
        portfolio_id: str,
        current_date: datetime,
        scenario: str = "NORMAL",
        rebalance_threshold: float = 0.05,
        max_retries: int = 3,
    ) -> Dict[str, Any]:
        """
        Process a single client portfolio through the multi-agent workflow.
        
        ENHANCED WITH:
        - Retry logic for transient failures
        - Performance timing
        - Circuit breaker for cascading failures
        - Graceful error handling
        
        Args:
            client_id: Client identifier
            portfolio_id: Portfolio identifier
            current_date: Current simulation date
            scenario: Market scenario
            rebalance_threshold: Drift threshold for rebalancing
            max_retries: Maximum retry attempts
            
        Returns:
            Workflow results dictionary
        """
        start_time = time.time()
        
        # Check circuit breaker
        if self.circuit_breaker_open:
            logger.warning(f"Circuit breaker OPEN - skipping portfolio {portfolio_id}")
            return {
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "status": "CIRCUIT_BREAKER_OPEN",
                "error": "Too many failures, circuit breaker activated"
            }
        
        logger.info(f"⚡ Processing portfolio {portfolio_id} for client {client_id}")
        
        workflow_results = {
            "client_id": client_id,
            "portfolio_id": portfolio_id,
            "timestamp": current_date,
            "scenario": scenario,
            "start_time": start_time,
        }
        
        # Retry loop
        last_exception = None
        for attempt in range(max_retries):
            try:
                # Execute workflow
                result = await self._execute_workflow(
                    client_id, portfolio_id, current_date, scenario, rebalance_threshold
                )
                
                # Success - merge results
                workflow_results.update(result)
                
                # Performance metrics
                elapsed_time = time.time() - start_time
                workflow_results["execution_time_seconds"] = round(elapsed_time, 3)
                
                self.total_executions += 1
                self.circuit_breaker_failures = 0  # Reset on success
                
                if settings.ENABLE_PERFORMANCE_LOGGING:
                    logger.info(f"✅ Portfolio {portfolio_id} processed in {elapsed_time:.3f}s")
                
                return workflow_results
                
            except Exception as e:
                last_exception = e
                self.total_errors += 1
                self.circuit_breaker_failures += 1
                
                logger.error(f"❌ Attempt {attempt + 1}/{max_retries} failed for portfolio {portfolio_id}: {e}")
                
                if attempt < max_retries - 1:
                    # Wait before retry (exponential backoff)
                    wait_time = settings.AGENT_RETRY_DELAY_SECONDS * (2 ** attempt)
                    logger.info(f"Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    # All retries exhausted
                    logger.error(f"All {max_retries} attempts failed for portfolio {portfolio_id}")
        
        # Check if circuit breaker should open
        if settings.ENABLE_CIRCUIT_BREAKER and self.circuit_breaker_failures >= settings.CIRCUIT_BREAKER_THRESHOLD:
            self.circuit_breaker_open = True
            logger.critical(f"🚨 CIRCUIT BREAKER OPENED after {self.circuit_breaker_failures} failures")
            
            # Schedule circuit breaker reset
            asyncio.create_task(self._reset_circuit_breaker(settings.CIRCUIT_BREAKER_TIMEOUT))
        
        # Return error result
        workflow_results["status"] = "ERROR"
        workflow_results["error"] = str(last_exception)
        workflow_results["execution_time_seconds"] = round(time.time() - start_time, 3)
        return workflow_results

    async def _execute_workflow(
        self,
        client_id: str,
        portfolio_id: str,
        current_date: datetime,
        scenario: str,
        rebalance_threshold: float,
    ) -> Dict[str, Any]:
        """Execute the core workflow logic."""
        workflow_results = {}
        
        try:
            # Step 1 & 2: Portfolio and Market Analysis IN PARALLEL
            logger.debug("Steps 1-2: Portfolio and Market analysis (parallel)")
            
            portfolio_context = {
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "rebalance_threshold": rebalance_threshold,
            }
            
            market_context = {
                "date": current_date,
                "scenario": scenario,
            }
            
            # Run in parallel for performance
            portfolio_decision, market_decision = await asyncio.gather(
                self.portfolio_agent.execute(portfolio_context, client_id=client_id, portfolio_id=portfolio_id),
                self.market_agent.execute(market_context, client_id=client_id),
            )
            
            workflow_results["portfolio_analysis"] = portfolio_decision.output_data
            workflow_results["market_analysis"] = market_decision.output_data
            
            needs_rebalance = portfolio_decision.output_data.get("needs_rebalance", False)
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

    async def _reset_circuit_breaker(self, timeout_seconds: int):
        """Reset circuit breaker after timeout."""
        logger.info(f"Circuit breaker will reset in {timeout_seconds} seconds")
        await asyncio.sleep(timeout_seconds)
        self.circuit_breaker_open = False
        self.circuit_breaker_failures = 0
        logger.info("✅ Circuit breaker RESET")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get orchestrator performance metrics."""
        return {
            "total_executions": self.total_executions,
            "total_errors": self.total_errors,
            "error_rate": self.total_errors / max(self.total_executions, 1),
            "circuit_breaker_open": self.circuit_breaker_open,
            "circuit_breaker_failures": self.circuit_breaker_failures,
        }
