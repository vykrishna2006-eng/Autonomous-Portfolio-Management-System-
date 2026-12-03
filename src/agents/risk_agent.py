"""
Risk Agent - Calculates volatility, exposure, and risk limits.
"""

import logging
from typing import Any, Dict, List

import numpy as np

from src.agents.base_agent import BaseAgent
from src.models.client import Client, InvestmentPolicy
from src.models.decision import AgentType, DecisionType
from src.models.portfolio import Holding, Portfolio

logger = logging.getLogger(__name__)


class RiskAgent(BaseAgent):
    """
    Risk Agent calculates portfolio risk metrics including volatility,
    concentration, drawdown, and validates against risk limits.
    """

    def __init__(self):
        super().__init__(AgentType.RISK, "RiskAnalyzer")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess portfolio risk and validate against limits.
        
        Args:
            context: Contains client_id, portfolio_id, forecasts, proposed_trades
            
        Returns:
            Risk assessment with approval/rejection
        """
        client_id = context.get("client_id")
        portfolio_id = context.get("portfolio_id")
        
        if not client_id or not portfolio_id:
            raise ValueError("client_id and portfolio_id are required")
        
        # Fetch data
        client = await Client.find_one(Client.client_id == client_id)
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        policy = await InvestmentPolicy.find_one(InvestmentPolicy.client_id == client_id)
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        
        if not client or not portfolio:
            raise ValueError(f"Client or portfolio not found")
        
        # Calculate risk metrics
        risk_metrics = await self._calculate_risk_metrics(
            holdings, context.get("forecasts", {}), portfolio
        )
        
        # Check proposed trades impact (if any)
        if context.get("proposed_trades"):
            post_trade_risk = await self._assess_post_trade_risk(
                holdings, context["proposed_trades"], context.get("forecasts", {})
            )
            risk_metrics["post_trade"] = post_trade_risk
        
        # Validate against limits
        violations = await self._check_risk_limits(
            risk_metrics, client, policy, portfolio, holdings
        )
        
        # Determine approval
        risk_approved = len(violations) == 0
        risk_level = self._determine_risk_level(risk_metrics, violations)
        
        # Generate recommendations
        recommendations = []
        if violations:
            recommendations.extend([v["message"] for v in violations])
        else:
            recommendations.append("All risk limits within acceptable ranges")
        
        # Add proactive recommendations
        if risk_metrics["volatility"] > 0.20:
            recommendations.append("Consider diversification to reduce volatility")
        if risk_metrics["concentration"]["top_holding_weight"] > 20:
            recommendations.append("High concentration in top holding - monitor closely")
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Portfolio Volatility": f"{risk_metrics['volatility']:.2%}",
            "Max Drawdown": f"{risk_metrics['max_drawdown']:.2%}",
            "Risk Level": risk_level,
            "Violations": len(violations),
            "Risk Approved": "Yes" if risk_approved else "No",
        })
        
        return {
            "decision_type": DecisionType.APPROVAL if risk_approved else DecisionType.REJECTION,
            "risk_approved": risk_approved,
            "risk_level": risk_level,
            "risk_metrics": risk_metrics,
            "violations": violations,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 0.90,  # High confidence for quantitative risk assessment
        }

    async def _calculate_risk_metrics(
        self,
        holdings: List[Holding],
        forecasts: Dict[str, Dict],
        portfolio: Portfolio,
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive risk metrics.
        
        Args:
            holdings: List of holdings
            forecasts: Return/volatility forecasts by ticker
            portfolio: Portfolio document
            
        Returns:
            Risk metrics dictionary
        """
        if not holdings:
            return {
                "volatility": 0.0,
                "var_95": 0.0,
                "expected_shortfall": 0.0,
                "max_drawdown": 0.0,
                "beta": 1.0,
                "concentration": {
                    "herfindahl_index": 0.0,
                    "top_holding_weight": 0.0,
                },
            }
        
        # Build portfolio weights and characteristics
        weights = np.array([h.weight / 100 for h in holdings])  # Convert to decimal
        
        # Get volatilities and expected returns from forecasts
        volatilities = []
        betas = []
        
        for holding in holdings:
            forecast = forecasts.get(holding.ticker, {})
            vol = forecast.get("volatility", 0.15)  # Default 15%
            beta = forecast.get("beta", 1.0)
            
            volatilities.append(vol)
            betas.append(beta)
        
        volatilities = np.array(volatilities)
        betas = np.array(betas)
        
        # Calculate portfolio volatility (simplified - assumes correlations)
        # In production, use full covariance matrix
        # Simplified calculation: weighted average with correlation factor
        correlation_factor = 0.6  # Assumed average correlation
        
        weighted_var = np.sum((weights * volatilities) ** 2)
        cross_term = correlation_factor * np.sum(
            [
                weights[i] * weights[j] * volatilities[i] * volatilities[j]
                for i in range(len(weights))
                for j in range(i + 1, len(weights))
            ]
        )
        
        portfolio_volatility = np.sqrt(weighted_var + 2 * cross_term)
        
        # Calculate portfolio beta
        portfolio_beta = np.sum(weights * betas)
        
        # Estimate VaR (95% confidence)
        var_95 = portfolio.total_value * 1.645 * portfolio_volatility / np.sqrt(252)
        
        # Estimate Expected Shortfall (CVaR)
        expected_shortfall = var_95 * 1.3  # Approximation
        
        # Estimate max drawdown (conservative estimate based on volatility)
        max_drawdown = portfolio_volatility * 2.5  # Rule of thumb
        
        # Concentration metrics
        sorted_weights = sorted(weights, reverse=True)
        hhi = np.sum(weights ** 2)
        
        concentration = {
            "herfindahl_index": float(hhi),
            "top_holding_weight": float(sorted_weights[0] * 100),
            "top_3_weight": float(sum(sorted_weights[:3]) * 100) if len(sorted_weights) >= 3 else 0.0,
        }
        
        return {
            "volatility": float(portfolio_volatility),
            "var_95": float(var_95),
            "expected_shortfall": float(expected_shortfall),
            "max_drawdown": float(max_drawdown),
            "beta": float(portfolio_beta),
            "concentration": concentration,
        }

    async def _assess_post_trade_risk(
        self,
        holdings: List[Holding],
        proposed_trades: List[Dict],
        forecasts: Dict[str, Dict],
    ) -> Dict[str, Any]:
        """
        Assess risk after proposed trades.
        
        Args:
            holdings: Current holdings
            proposed_trades: Proposed trades
            forecasts: Forecasts
            
        Returns:
            Post-trade risk metrics
        """
        # This would simulate portfolio after trades and recalculate metrics
        # Simplified implementation for now
        return {
            "volatility_change": 0.0,
            "concentration_change": 0.0,
        }

    async def _check_risk_limits(
        self,
        risk_metrics: Dict[str, Any],
        client: Client,
        policy: InvestmentPolicy,
        portfolio: Portfolio,
        holdings: List[Holding],
    ) -> List[Dict[str, str]]:
        """
        Check risk metrics against policy limits.
        
        Args:
            risk_metrics: Calculated risk metrics
            client: Client document
            policy: Investment policy
            portfolio: Portfolio
            holdings: Holdings
            
        Returns:
            List of violations
        """
        violations = []
        
        # Check volatility limit
        if policy and risk_metrics["volatility"] > policy.max_portfolio_volatility:
            violations.append({
                "type": "VOLATILITY_BREACH",
                "message": f"Portfolio volatility {risk_metrics['volatility']:.2%} "
                          f"exceeds limit {policy.max_portfolio_volatility:.2%}",
                "severity": "HIGH",
            })
        
        # Check drawdown limit
        if policy and risk_metrics["max_drawdown"] > policy.max_drawdown_limit / 100:
            violations.append({
                "type": "DRAWDOWN_BREACH",
                "message": f"Estimated max drawdown {risk_metrics['max_drawdown']:.2%} "
                          f"exceeds limit {policy.max_drawdown_limit}%",
                "severity": "HIGH",
            })
        
        # Check concentration limits
        if policy:
            top_holding_pct = risk_metrics["concentration"]["top_holding_weight"]
            if top_holding_pct > policy.max_single_position:
                violations.append({
                    "type": "CONCENTRATION_BREACH",
                    "message": f"Top holding {top_holding_pct:.1f}% "
                              f"exceeds limit {policy.max_single_position}%",
                    "severity": "MEDIUM",
                })
        
        # Check client constraints
        max_single = client.constraints.max_single_asset_allocation
        for holding in holdings:
            if holding.weight > max_single:
                violations.append({
                    "type": "ALLOCATION_BREACH",
                    "message": f"Asset {holding.ticker} weight {holding.weight:.1f}% "
                              f"exceeds limit {max_single}%",
                    "severity": "HIGH",
                })
        
        return violations

    def _determine_risk_level(
        self, risk_metrics: Dict[str, Any], violations: List[Dict]
    ) -> str:
        """
        Determine overall risk level.
        
        Args:
            risk_metrics: Risk metrics
            violations: List of violations
            
        Returns:
            Risk level string
        """
        if violations:
            # Check severity
            high_severity = any(v["severity"] == "HIGH" for v in violations)
            if high_severity:
                return "HIGH"
            return "ELEVATED"
        
        # Check metrics
        if risk_metrics["volatility"] > 0.25:
            return "ELEVATED"
        elif risk_metrics["volatility"] > 0.15:
            return "MODERATE"
        else:
            return "LOW"
