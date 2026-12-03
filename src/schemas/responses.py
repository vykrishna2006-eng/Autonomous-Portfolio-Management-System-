"""
Common response schemas.
"""

from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    """Generic success response."""

    success: bool = True
    message: str
    data: Optional[T] = None


class ErrorResponse(BaseModel):
    """Error response."""

    success: bool = False
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response."""

    success: bool = True
    data: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class DashboardMetrics(BaseModel):
    """Executive dashboard metrics."""

    # AUM metrics
    total_aum: float = Field(description="Total Assets Under Management")
    total_clients: int = Field(description="Number of active clients")
    average_portfolio_value: float = Field(description="Average portfolio value")
    
    # Performance metrics
    total_return: float = Field(description="Total return across all portfolios")
    daily_return: float = Field(description="Daily return")
    monthly_return: float = Field(description="Monthly return")
    ytd_return: float = Field(description="Year-to-date return")
    
    # Risk metrics
    average_sharpe_ratio: float = Field(description="Average Sharpe ratio")
    average_volatility: float = Field(description="Average portfolio volatility")
    max_drawdown: float = Field(description="Maximum drawdown")
    
    # Allocation metrics
    equity_allocation: float = Field(description="Equity allocation %")
    bond_allocation: float = Field(description="Bond allocation %")
    cash_allocation: float = Field(description="Cash allocation %")
    
    # Trading metrics
    trades_today: int = Field(description="Trades executed today")
    trades_this_month: int = Field(description="Trades this month")
    pending_trades: int = Field(description="Pending trades")
    
    # Compliance metrics
    compliance_status: str = Field(description="Overall compliance status")
    compliance_checks_today: int = Field(description="Compliance checks today")
    compliance_breaches: int = Field(description="Compliance breaches")
    
    # Agent metrics
    agent_decisions_today: int = Field(description="Agent decisions today")
    agent_uptime: float = Field(description="Agent system uptime %")


class ClientSummary(BaseModel):
    """Client summary for lists."""

    client_id: str
    name: str
    risk_profile: str
    investment_objective: str
    current_value: float
    total_return: float
    status: str


class PortfolioSummary(BaseModel):
    """Portfolio summary."""

    portfolio_id: str
    client_id: str
    client_name: str
    total_value: float
    cash_balance: float
    total_return: float
    daily_return: float
    sharpe_ratio: Optional[float] = None
    last_rebalance_date: Optional[str] = None


class AgentStatus(BaseModel):
    """Agent status information."""

    agent_type: str
    agent_name: str
    status: str
    decisions_count: int
    last_decision_time: Optional[str] = None
    success_rate: float
    average_processing_time_ms: float
    current_workload: int


class ComplianceSummary(BaseModel):
    """Compliance summary."""

    total_checks: int
    checks_passed: int
    checks_failed: int
    pass_rate: float
    recent_violations: List[Dict[str, Any]]
    risk_level: str
