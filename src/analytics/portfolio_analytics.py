"""
Portfolio analytics and reporting.
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import numpy as np

from src.analytics.financial_metrics import FinancialMetrics
from src.models.portfolio import Holding, Portfolio, PortfolioSnapshot

logger = logging.getLogger(__name__)


class PortfolioAnalytics:
    """
    Comprehensive portfolio analytics and reporting.
    """

    @staticmethod
    async def calculate_portfolio_metrics(
        portfolio: Portfolio,
        holdings: List[Holding],
        risk_free_rate: float = 0.02,
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive portfolio metrics.
        
        Args:
            portfolio: Portfolio document
            holdings: List of holdings
            risk_free_rate: Risk-free rate for Sharpe calculation
            
        Returns:
            Dictionary of metrics
        """
        # Get historical snapshots for time-series analysis
        snapshots = await PortfolioSnapshot.find(
            PortfolioSnapshot.portfolio_id == portfolio.portfolio_id
        ).sort(("snapshot_date", 1)).to_list()
        
        metrics = {
            "total_value": portfolio.total_value,
            "cash_balance": portfolio.cash_balance,
            "invested_value": portfolio.invested_value,
            "total_return": portfolio.total_return,
            "daily_return": portfolio.daily_return,
            "num_holdings": len(holdings),
        }
        
        # Calculate allocation metrics
        allocation = PortfolioAnalytics._calculate_allocation(holdings, portfolio.cash_balance, portfolio.total_value)
        metrics["allocation"] = allocation
        
        # Calculate concentration metrics
        concentration = PortfolioAnalytics._calculate_concentration(holdings)
        metrics["concentration"] = concentration
        
        # Time-series metrics if we have snapshots
        if len(snapshots) >= 2:
            time_series_metrics = PortfolioAnalytics._calculate_time_series_metrics(
                snapshots, risk_free_rate
            )
            metrics.update(time_series_metrics)
        else:
            # Default values
            metrics["annualized_return"] = 0.0
            metrics["volatility"] = 0.0
            metrics["sharpe_ratio"] = 0.0
            metrics["max_drawdown"] = 0.0
            metrics["beta"] = 1.0
        
        return metrics

    @staticmethod
    def _calculate_allocation(
        holdings: List[Holding], cash_balance: float, total_value: float
    ) -> Dict[str, float]:
        """Calculate asset class allocation."""
        allocation = {
            "equity": 0.0,
            "bonds": 0.0,
            "cash": (cash_balance / total_value * 100) if total_value > 0 else 0.0,
            "other": 0.0,
        }
        
        for holding in holdings:
            asset_class = holding.asset_class.lower()
            if asset_class == "equity":
                allocation["equity"] += holding.weight
            elif asset_class == "bond":
                allocation["bonds"] += holding.weight
            else:
                allocation["other"] += holding.weight
        
        return allocation

    @staticmethod
    def _calculate_concentration(holdings: List[Holding]) -> Dict[str, Any]:
        """Calculate concentration metrics."""
        if not holdings:
            return {
                "herfindahl_index": 0.0,
                "top_holding": None,
                "top_holding_weight": 0.0,
                "top_3_weight": 0.0,
                "top_5_weight": 0.0,
            }
        
        # Sort by weight
        sorted_holdings = sorted(holdings, key=lambda h: h.weight, reverse=True)
        weights = [h.weight for h in sorted_holdings]
        
        # Herfindahl-Hirschman Index
        hhi = sum((w / 100) ** 2 for w in weights)
        
        return {
            "herfindahl_index": hhi,
            "top_holding": sorted_holdings[0].ticker,
            "top_holding_weight": weights[0],
            "top_3_weight": sum(weights[:3]) if len(weights) >= 3 else sum(weights),
            "top_5_weight": sum(weights[:5]) if len(weights) >= 5 else sum(weights),
        }

    @staticmethod
    def _calculate_time_series_metrics(
        snapshots: List[PortfolioSnapshot], risk_free_rate: float
    ) -> Dict[str, Any]:
        """Calculate metrics from time series of snapshots."""
        # Extract values and returns
        values = [s.total_value for s in snapshots]
        returns = [s.daily_return for s in snapshots if s.daily_return != 0]
        
        # If we don't have returns, calculate from values
        if len(returns) < len(values) - 1:
            values_array = np.array(values)
            returns = (np.diff(values_array) / values_array[:-1]).tolist()
        
        # Calculate metrics
        metrics = {}
        
        # Annualized return
        if len(values) >= 2:
            total_return = (values[-1] - values[0]) / values[0]
            periods = len(values) - 1
            metrics["annualized_return"] = FinancialMetrics.annualized_return(
                total_return, periods, periods_per_year=12  # Monthly snapshots
            )
        else:
            metrics["annualized_return"] = 0.0
        
        # Volatility
        if len(returns) >= 2:
            metrics["volatility"] = FinancialMetrics.volatility(
                returns, annualize=True, periods_per_year=12
            )
        else:
            metrics["volatility"] = 0.0
        
        # Sharpe ratio
        if len(returns) >= 2:
            metrics["sharpe_ratio"] = FinancialMetrics.sharpe_ratio(
                returns, risk_free_rate=risk_free_rate, periods_per_year=12
            )
        else:
            metrics["sharpe_ratio"] = 0.0
        
        # Max drawdown
        if len(values) >= 2:
            max_dd, peak_idx, trough_idx = FinancialMetrics.max_drawdown(values)
            metrics["max_drawdown"] = max_dd
            metrics["max_drawdown_peak_date"] = snapshots[peak_idx].snapshot_date.isoformat()
            metrics["max_drawdown_trough_date"] = snapshots[trough_idx].snapshot_date.isoformat()
        else:
            metrics["max_drawdown"] = 0.0
        
        # VaR and CVaR
        if len(returns) >= 10 and values:
            metrics["var_95"] = FinancialMetrics.value_at_risk(
                returns, confidence_level=0.95, portfolio_value=values[-1]
            )
            metrics["cvar_95"] = FinancialMetrics.conditional_var(
                returns, confidence_level=0.95, portfolio_value=values[-1]
            )
        else:
            metrics["var_95"] = 0.0
            metrics["cvar_95"] = 0.0
        
        # Beta (against a simple market proxy - simplified)
        if len(returns) >= 2:
            # For simulation, assume market returns are normally distributed
            market_returns = np.random.normal(0.08 / 12, 0.15 / np.sqrt(12), len(returns)).tolist()
            metrics["beta"] = FinancialMetrics.calculate_beta(returns, market_returns)
        else:
            metrics["beta"] = 1.0
        
        return metrics

    @staticmethod
    async def generate_performance_report(
        portfolio_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Generate comprehensive performance report.
        
        Args:
            portfolio_id: Portfolio ID
            start_date: Start date for report
            end_date: End date for report
            
        Returns:
            Performance report dictionary
        """
        # Fetch portfolio
        portfolio = await Portfolio.find_one(Portfolio.portfolio_id == portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio not found: {portfolio_id}")
        
        # Fetch holdings
        holdings = await Holding.find(Holding.portfolio_id == portfolio_id).to_list()
        
        # Build query for snapshots
        query = {"portfolio_id": portfolio_id}
        if start_date:
            query["snapshot_date"] = {"$gte": start_date}
        if end_date:
            if "snapshot_date" in query:
                query["snapshot_date"]["$lte"] = end_date
            else:
                query["snapshot_date"] = {"$lte": end_date}
        
        snapshots = await PortfolioSnapshot.find(query).sort(("snapshot_date", 1)).to_list()
        
        # Calculate metrics
        metrics = await PortfolioAnalytics.calculate_portfolio_metrics(portfolio, holdings)
        
        # Build report
        report = {
            "portfolio_id": portfolio_id,
            "client_id": portfolio.client_id,
            "report_date": datetime.utcnow().isoformat(),
            "period_start": start_date.isoformat() if start_date else None,
            "period_end": end_date.isoformat() if end_date else None,
            "current_metrics": metrics,
            "holdings_count": len(holdings),
            "snapshots_count": len(snapshots),
        }
        
        # Add holdings summary
        if holdings:
            holdings_summary = [
                {
                    "ticker": h.ticker,
                    "asset_class": h.asset_class,
                    "quantity": h.quantity,
                    "market_value": h.market_value,
                    "weight": h.weight,
                    "unrealized_gain_loss": h.unrealized_gain_loss,
                }
                for h in sorted(holdings, key=lambda x: x.weight, reverse=True)
            ]
            report["holdings"] = holdings_summary
        
        # Add performance over time if we have snapshots
        if snapshots:
            performance_history = [
                {
                    "date": s.snapshot_date.isoformat(),
                    "total_value": s.total_value,
                    "daily_return": s.daily_return,
                    "cumulative_return": s.cumulative_return,
                }
                for s in snapshots
            ]
            report["performance_history"] = performance_history
        
        return report
