"""
Optimization Agent - Calculates optimal portfolio weights using Modern Portfolio Theory.
"""

import logging
from typing import Any, Dict, List, Optional

import numpy as np
from scipy.optimize import minimize

from src.agents.base_agent import BaseAgent
from src.models.client import Client
from src.models.decision import AgentType, DecisionType
from src.models.portfolio import Holding, Portfolio

logger = logging.getLogger(__name__)


class OptimizationAgent(BaseAgent):
    """
    Optimization Agent calculates optimal portfolio weights using
    constrained mean-variance optimization (Markowitz).
    """

    def __init__(self):
        super().__init__(AgentType.OPTIMIZATION, "PortfolioOptimizer")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate optimal portfolio allocation.
        
        Args:
            context: Contains client_id, portfolio_id, forecasts, target_return
            
        Returns:
            Optimal weights and trade recommendations
        """
        client_id = context.get("client_id")
        portfolio_id = context.get("portfolio_id")
        forecasts = context.get("forecasts", {})
        
        if not client_id or not portfolio_id or not forecasts:
            raise ValueError("client_id, portfolio_id, and forecasts are required")
        
        # Fetch data
        client = await Client.find_one(Client.client_id == client_id)
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        
        if not client or not portfolio:
            raise ValueError("Client or portfolio not found")
        
        # Get risk aversion parameter
        risk_aversion = self._get_risk_aversion(client)
        
        # Perform optimization
        optimization_result = await self._optimize_portfolio(
            holdings, forecasts, client, portfolio, risk_aversion
        )
        
        # Generate trade recommendations
        trade_recommendations = self._generate_trade_recommendations(
            holdings, optimization_result["optimal_weights"], portfolio
        )
        
        # Calculate expected improvement
        expected_improvement = self._calculate_improvement(
            optimization_result, context.get("current_metrics", {})
        )
        
        # Generate recommendations
        recommendations = []
        if trade_recommendations:
            recommendations.append(
                f"Rebalancing to optimal weights can improve Sharpe ratio by "
                f"{expected_improvement['sharpe_improvement']:.3f}"
            )
            recommendations.extend([
                f"{tr['action']} {tr['ticker']}: {tr['quantity']:.2f} units"
                for tr in trade_recommendations[:5]  # Top 5
            ])
        else:
            recommendations.append("Portfolio is already near optimal allocation")
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Optimization Method": "Mean-Variance (Markowitz)",
            "Risk Aversion": f"{risk_aversion:.2f}",
            "Expected Return": f"{optimization_result['expected_return']:.2%}",
            "Expected Volatility": f"{optimization_result['expected_volatility']:.2%}",
            "Target Sharpe": f"{optimization_result['sharpe_ratio']:.3f}",
        })
        
        return {
            "decision_type": DecisionType.RECOMMENDATION,
            "optimal_weights": optimization_result["optimal_weights"],
            "expected_metrics": {
                "return": optimization_result["expected_return"],
                "volatility": optimization_result["expected_volatility"],
                "sharpe_ratio": optimization_result["sharpe_ratio"],
            },
            "trade_recommendations": trade_recommendations,
            "expected_improvement": expected_improvement,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 0.85,
        }

    def _get_risk_aversion(self, client: Client) -> float:
        """Get risk aversion parameter based on risk profile."""
        risk_aversion_map = {
            "CONSERVATIVE": 4.0,
            "MODERATE": 2.5,
            "AGGRESSIVE": 1.5,
        }
        return risk_aversion_map.get(client.risk_profile.value, 2.5)

    async def _optimize_portfolio(
        self,
        holdings: List[Holding],
        forecasts: Dict[str, Dict],
        client: Client,
        portfolio: Portfolio,
        risk_aversion: float,
    ) -> Dict[str, Any]:
        """
        Perform mean-variance optimization.
        
        Args:
            holdings: Current holdings
            forecasts: Return/volatility forecasts
            client: Client document
            portfolio: Portfolio document
            risk_aversion: Risk aversion parameter
            
        Returns:
            Optimization results
        """
        # Get list of assets
        tickers = list(forecasts.keys())
        n = len(tickers)
        
        if n == 0:
            raise ValueError("No assets to optimize")
        
        # Build expected returns vector
        expected_returns = np.array([
            forecasts[ticker]["expected_return"] for ticker in tickers
        ])
        
        # Build covariance matrix (simplified - using volatilities and assumed correlation)
        volatilities = np.array([
            forecasts[ticker]["volatility"] for ticker in tickers
        ])
        
        # Simplified covariance matrix (assumes constant correlation)
        correlation = 0.5
        cov_matrix = np.outer(volatilities, volatilities) * correlation
        np.fill_diagonal(cov_matrix, volatilities ** 2)
        
        # Add small epsilon to diagonal for numerical stability
        cov_matrix += np.eye(n) * 1e-8
        
        # Objective function: maximize risk-adjusted return
        # max w^T μ - (λ/2) w^T Σ w
        def objective(weights):
            portfolio_return = np.dot(weights, expected_returns)
            portfolio_variance = np.dot(weights, np.dot(cov_matrix, weights))
            # Minimize negative utility
            return -(portfolio_return - (risk_aversion / 2) * portfolio_variance)
        
        # Constraints
        constraints = [
            {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},  # Weights sum to 1
        ]
        
        # Bounds: 0 <= w_i <= max_single_asset
        max_single = client.constraints.max_single_asset_allocation / 100
        bounds = tuple((0.0, max_single) for _ in range(n))
        
        # Initial guess: equal weight
        x0 = np.array([1.0 / n] * n)
        
        # Optimize
        result = minimize(
            objective,
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"maxiter": 1000},
        )
        
        if not result.success:
            logger.warning(f"Optimization did not converge: {result.message}")
        
        optimal_weights = result.x
        
        # Calculate portfolio metrics
        portfolio_return = np.dot(optimal_weights, expected_returns)
        portfolio_variance = np.dot(optimal_weights, np.dot(cov_matrix, optimal_weights))
        portfolio_volatility = np.sqrt(portfolio_variance)
        
        # Sharpe ratio (assuming risk-free rate from config)
        from src.core.config import settings
        risk_free_rate = settings.RISK_FREE_RATE
        sharpe_ratio = (
            (portfolio_return - risk_free_rate) / portfolio_volatility
            if portfolio_volatility > 0
            else 0
        )
        
        # Create weights dictionary
        weights_dict = {ticker: float(w) for ticker, w in zip(tickers, optimal_weights)}
        
        return {
            "optimal_weights": weights_dict,
            "expected_return": float(portfolio_return),
            "expected_volatility": float(portfolio_volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "optimization_success": result.success,
        }

    def _generate_trade_recommendations(
        self,
        holdings: List[Holding],
        optimal_weights: Dict[str, float],
        portfolio: Portfolio,
    ) -> List[Dict[str, Any]]:
        """Generate specific trade recommendations to reach optimal weights."""
        recommendations = []
        
        # Current weights
        current_weights = {h.ticker: h.weight / 100 for h in holdings}
        
        # Calculate trades needed
        for ticker, target_weight in optimal_weights.items():
            current_weight = current_weights.get(ticker, 0.0)
            weight_diff = target_weight - current_weight
            
            # Only recommend trades for significant differences (>0.5%)
            if abs(weight_diff) > 0.005:
                value_change = weight_diff * portfolio.total_value
                
                # Determine action
                if weight_diff > 0:
                    action = "BUY"
                    # Find current price (simplified)
                    current_holding = next((h for h in holdings if h.ticker == ticker), None)
                    price = current_holding.current_price if current_holding else 100.0
                    quantity = value_change / price
                else:
                    action = "SELL"
                    quantity = abs(value_change) / (
                        next((h for h in holdings if h.ticker == ticker), None).current_price
                        if any(h.ticker == ticker for h in holdings)
                        else 100.0
                    )
                
                recommendations.append({
                    "ticker": ticker,
                    "action": action,
                    "quantity": abs(quantity),
                    "target_weight": target_weight * 100,
                    "current_weight": current_weight * 100,
                    "weight_change": weight_diff * 100,
                    "estimated_value": abs(value_change),
                })
        
        # Sort by absolute value change (largest first)
        recommendations.sort(key=lambda x: abs(x["weight_change"]), reverse=True)
        
        return recommendations

    def _calculate_improvement(
        self, optimization_result: Dict, current_metrics: Dict
    ) -> Dict[str, float]:
        """Calculate expected improvement from rebalancing."""
        current_sharpe = current_metrics.get("sharpe_ratio", 0.0)
        optimal_sharpe = optimization_result["sharpe_ratio"]
        
        return {
            "sharpe_improvement": optimal_sharpe - current_sharpe,
            "return_improvement": optimization_result["expected_return"]
            - current_metrics.get("expected_return", 0.0),
            "volatility_change": optimization_result["expected_volatility"]
            - current_metrics.get("volatility", 0.0),
        }
