"""
Portfolio Agent - Analyzes current holdings and client objectives.
"""

import logging
from typing import Any, Dict, List

import numpy as np

from src.agents.base_agent import BaseAgent
from src.models.client import Client
from src.models.decision import AgentType, DecisionType
from src.models.portfolio import Holding, Portfolio

logger = logging.getLogger(__name__)


class PortfolioAgent(BaseAgent):
    """
    Portfolio Agent analyzes current portfolio holdings against client objectives
    and identifies drift from target allocations.
    """

    def __init__(self):
        super().__init__(AgentType.PORTFOLIO, "PortfolioAnalyzer")

    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze portfolio and identify rebalancing needs.
        
        Args:
            context: Contains client_id, portfolio_id, current_prices
            
        Returns:
            Analysis results with recommendations
        """
        client_id = context.get("client_id")
        portfolio_id = context.get("portfolio_id")
        
        if not client_id or not portfolio_id:
            raise ValueError("client_id and portfolio_id are required")
        
        # Fetch client and portfolio data
        client = await Client.find_one(Client.client_id == client_id)
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        
        if not client or not portfolio:
            raise ValueError(f"Client or portfolio not found: {client_id}, {portfolio_id}")
        
        # Analyze portfolio
        analysis = await self._analyze_portfolio(client, portfolio, holdings, context)
        
        # Determine if rebalancing is needed
        needs_rebalance = analysis["max_drift"] > context.get("rebalance_threshold", 0.05)
        
        # Generate recommendations
        recommendations = []
        if needs_rebalance:
            recommendations.append(
                f"Rebalancing recommended: {analysis['max_drift']:.2%} drift exceeds threshold"
            )
            recommendations.extend(analysis["rebalance_actions"])
        else:
            recommendations.append("Portfolio within acceptable drift limits")
        
        # Create reasoning
        reasoning = self._create_reasoning({
            "Current Allocation": f"Equity: {analysis['current_allocation']['equity']:.1f}%, "
                                f"Bonds: {analysis['current_allocation']['bonds']:.1f}%, "
                                f"Cash: {analysis['current_allocation']['cash']:.1f}%",
            "Target Allocation": f"Equity: {analysis['target_allocation']['equity']:.1f}%, "
                               f"Bonds: {analysis['target_allocation']['bonds']:.1f}%, "
                               f"Cash: {analysis['target_allocation']['cash']:.1f}%",
            "Max Drift": f"{analysis['max_drift']:.2%}",
            "Rebalancing Needed": "Yes" if needs_rebalance else "No",
        })
        
        return {
            "decision_type": DecisionType.ANALYSIS,
            "needs_rebalance": needs_rebalance,
            "analysis": analysis,
            "recommendations": recommendations,
            "reasoning": reasoning,
            "confidence_score": 0.95,  # High confidence for quantitative analysis
        }

    async def _analyze_portfolio(
        self,
        client: Client,
        portfolio: Portfolio,
        holdings: List[Holding],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Perform detailed portfolio analysis.
        
        Args:
            client: Client document
            portfolio: Portfolio document
            holdings: List of holdings
            context: Additional context
            
        Returns:
            Analysis results dictionary
        """
        # Calculate current allocation
        total_value = portfolio.total_value
        current_allocation = {
            "equity": 0.0,
            "bonds": 0.0,
            "cash": portfolio.cash_balance / total_value * 100 if total_value > 0 else 0.0,
        }
        
        # Sum up holdings by asset class
        for holding in holdings:
            asset_class = holding.asset_class.lower()
            if asset_class == "equity":
                current_allocation["equity"] += holding.weight
            elif asset_class == "bond":
                current_allocation["bonds"] += holding.weight
        
        # Determine target allocation based on risk profile
        target_allocation = self._get_target_allocation(client)
        
        # Calculate drift
        drift = {
            "equity": abs(current_allocation["equity"] - target_allocation["equity"]),
            "bonds": abs(current_allocation["bonds"] - target_allocation["bonds"]),
            "cash": abs(current_allocation["cash"] - target_allocation["cash"]),
        }
        
        max_drift = max(drift.values()) / 100  # Convert to decimal
        
        # Identify rebalancing actions needed
        rebalance_actions = []
        for asset_class in ["equity", "bonds", "cash"]:
            current = current_allocation[asset_class]
            target = target_allocation[asset_class]
            difference = target - current
            
            if abs(difference) > 1.0:  # More than 1% difference
                action = "increase" if difference > 0 else "decrease"
                rebalance_actions.append(
                    f"{action.capitalize()} {asset_class} allocation by {abs(difference):.1f}%"
                )
        
        # Calculate concentration metrics
        concentration = self._calculate_concentration(holdings)
        
        return {
            "current_allocation": current_allocation,
            "target_allocation": target_allocation,
            "drift": drift,
            "max_drift": max_drift,
            "rebalance_actions": rebalance_actions,
            "concentration": concentration,
            "total_value": total_value,
            "num_holdings": len(holdings),
        }

    def _get_target_allocation(self, client: Client) -> Dict[str, float]:
        """
        Get target allocation based on client risk profile.
        
        Args:
            client: Client document
            
        Returns:
            Target allocation percentages
        """
        # Target allocations based on risk profile
        allocations = {
            "CONSERVATIVE": {"equity": 30.0, "bonds": 60.0, "cash": 10.0},
            "MODERATE": {"equity": 60.0, "bonds": 30.0, "cash": 10.0},
            "AGGRESSIVE": {"equity": 80.0, "bonds": 15.0, "cash": 5.0},
        }
        
        # Apply client-specific constraints if they differ from defaults
        base_allocation = allocations.get(
            client.risk_profile.value, allocations["MODERATE"]
        )
        
        # Adjust based on client constraints
        constraints = client.constraints
        target = dict(base_allocation)
        
        # Ensure targets respect client constraints
        if constraints.max_equity_allocation < target["equity"]:
            target["equity"] = constraints.max_equity_allocation
        if constraints.min_equity_allocation > target["equity"]:
            target["equity"] = constraints.min_equity_allocation
        
        if constraints.max_cash_allocation < target["cash"]:
            target["cash"] = constraints.max_cash_allocation
        if constraints.min_cash_allocation > target["cash"]:
            target["cash"] = constraints.min_cash_allocation
        
        # Adjust bonds to maintain 100% total
        target["bonds"] = 100.0 - target["equity"] - target["cash"]
        
        return target

    def _calculate_concentration(self, holdings: List[Holding]) -> Dict[str, float]:
        """
        Calculate portfolio concentration metrics.
        
        Args:
            holdings: List of holdings
            
        Returns:
            Concentration metrics
        """
        if not holdings:
            return {
                "herfindahl_index": 0.0,
                "top_holding_weight": 0.0,
                "top_3_weight": 0.0,
            }
        
        # Sort holdings by weight
        weights = sorted([h.weight for h in holdings], reverse=True)
        
        # Herfindahl-Hirschman Index (sum of squared weights)
        hhi = sum(w ** 2 for w in weights) / 100  # Normalize
        
        return {
            "herfindahl_index": hhi,
            "top_holding_weight": weights[0] if weights else 0.0,
            "top_3_weight": sum(weights[:3]) if len(weights) >= 3 else sum(weights),
        }
