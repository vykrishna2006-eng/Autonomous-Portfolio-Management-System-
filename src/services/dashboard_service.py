"""
Dashboard service for executive metrics.
"""

from datetime import datetime, timedelta
from typing import Dict

from src.models.client import Client
from src.models.compliance import ComplianceCheck
from src.models.decision import AgentDecision
from src.models.portfolio import Portfolio
from src.models.trade import OrderStatus, TradeOrder
from src.schemas.responses import DashboardMetrics


class DashboardService:
    """Service for dashboard data aggregation."""

    @staticmethod
    async def get_dashboard_metrics() -> DashboardMetrics:
        """Get executive dashboard metrics."""
        
        # Get all active clients
        clients = await Client.find(Client.status == "ACTIVE").to_list()
        num_clients = len(clients)
        
        # Get all portfolios
        portfolios = await Portfolio.find().to_list()
        
        # Calculate AUM metrics
        total_aum = sum(p.total_value for p in portfolios)
        avg_portfolio_value = total_aum / num_clients if num_clients > 0 else 0
        
        # Calculate performance metrics
        total_return = sum(p.total_return for p in portfolios) / len(portfolios) if portfolios else 0
        daily_return = sum(p.daily_return for p in portfolios) / len(portfolios) if portfolios else 0
        
        # Calculate allocations
        total_cash = sum(p.cash_balance for p in portfolios)
        total_invested = sum(p.invested_value for p in portfolios)
        
        equity_allocation = 0
        bond_allocation = 0
        cash_allocation = (total_cash / total_aum * 100) if total_aum > 0 else 0
        
        # Get trades
        today = datetime.utcnow().date()
        trades_today = await TradeOrder.find(
            TradeOrder.created_at >= datetime.combine(today, datetime.min.time())
        ).count()
        
        this_month_start = datetime(datetime.utcnow().year, datetime.utcnow().month, 1)
        trades_this_month = await TradeOrder.find(
            TradeOrder.created_at >= this_month_start
        ).count()
        
        pending_trades = await TradeOrder.find(
            TradeOrder.status == OrderStatus.PROPOSED
        ).count()
        
        # Get compliance metrics
        compliance_checks_today = await ComplianceCheck.find(
            ComplianceCheck.checked_at >= datetime.combine(today, datetime.min.time())
        ).count()
        
        compliance_breaches = await ComplianceCheck.find(
            ComplianceCheck.passed == False
        ).count()
        
        # Get agent metrics
        agent_decisions_today = await AgentDecision.find(
            AgentDecision.decision_time >= datetime.combine(today, datetime.min.time())
        ).count()
        
        return DashboardMetrics(
            total_aum=total_aum,
            total_clients=num_clients,
            average_portfolio_value=avg_portfolio_value,
            total_return=total_return,
            daily_return=daily_return,
            monthly_return=0,  # Placeholder
            ytd_return=0,  # Placeholder
            average_sharpe_ratio=0,  # Placeholder
            average_volatility=0,  # Placeholder
            max_drawdown=0,  # Placeholder
            equity_allocation=equity_allocation,
            bond_allocation=bond_allocation,
            cash_allocation=cash_allocation,
            trades_today=trades_today,
            trades_this_month=trades_this_month,
            pending_trades=pending_trades,
            compliance_status="PASS" if compliance_breaches == 0 else "VIOLATIONS",
            compliance_checks_today=compliance_checks_today,
            compliance_breaches=compliance_breaches,
            agent_decisions_today=agent_decisions_today,
            agent_uptime=100.0,
        )
