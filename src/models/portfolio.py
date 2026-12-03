"""
Portfolio and holdings models.
"""

from datetime import datetime
from typing import Dict, Optional

from beanie import Document, Indexed
from pydantic import BaseModel, Field


class PortfolioMetrics(BaseModel):
    """Portfolio performance metrics."""

    total_value: float = Field(description="Total portfolio value")
    total_return: float = Field(description="Total return")
    annualized_return: float = Field(description="Annualized return")
    volatility: float = Field(description="Portfolio volatility")
    sharpe_ratio: float = Field(description="Sharpe ratio")
    max_drawdown: float = Field(description="Maximum drawdown")
    beta: Optional[float] = Field(None, description="Portfolio beta")
    
    # Allocation metrics
    equity_allocation: float = Field(ge=0, le=100)
    bond_allocation: float = Field(ge=0, le=100)
    cash_allocation: float = Field(ge=0, le=100)
    
    # Risk metrics
    var_95: Optional[float] = Field(None, description="Value at Risk (95%)")
    expected_shortfall: Optional[float] = Field(None, description="Conditional VaR")


class Portfolio(Document):
    """Portfolio document containing aggregate information."""

    portfolio_id: Indexed(str, unique=True) = Field(..., description="Unique portfolio identifier")
    client_id: Indexed(str) = Field(..., description="Associated client ID")
    
    # Portfolio state
    total_value: float = Field(ge=0, description="Current total value")
    cash_balance: float = Field(ge=0, description="Available cash")
    invested_value: float = Field(ge=0, description="Value in investments")
    
    # Performance
    total_return: float = Field(description="Total return since inception")
    daily_return: float = Field(default=0, description="Most recent daily return")
    
    # Metrics
    metrics: Optional[PortfolioMetrics] = None
    
    # Versioning for optimistic locking
    version: int = Field(default=1, description="Version number for concurrency control")
    
    # Timestamps
    inception_date: datetime = Field(default_factory=datetime.utcnow)
    last_rebalance_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "portfolios"
        indexes = [
            [("client_id", 1)],
            [("updated_at", 1)],
        ]


class Holding(Document):
    """Individual asset holding within a portfolio."""

    holding_id: Indexed(str, unique=True) = Field(..., description="Unique holding identifier")
    portfolio_id: Indexed(str) = Field(..., description="Parent portfolio ID")
    client_id: Indexed(str) = Field(..., description="Client ID")
    
    # Asset details
    ticker: Indexed(str) = Field(..., description="Asset ticker")
    asset_class: str = Field(..., description="Asset class")
    
    # Position details
    quantity: float = Field(ge=0, description="Number of units held")
    average_cost: float = Field(gt=0, description="Average cost per unit")
    current_price: float = Field(gt=0, description="Current market price")
    
    # Calculated values
    cost_basis: float = Field(ge=0, description="Total cost basis")
    market_value: float = Field(ge=0, description="Current market value")
    unrealized_gain_loss: float = Field(description="Unrealized P&L")
    weight: float = Field(ge=0, le=100, description="Weight in portfolio %")
    
    # Timestamps
    first_purchase_date: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "holdings"
        indexes = [
            [("portfolio_id", 1)],
            [("client_id", 1)],
            [("ticker", 1)],
            [("portfolio_id", 1), ("ticker", 1)],
        ]


class PortfolioSnapshot(Document):
    """Point-in-time snapshot of portfolio state."""

    snapshot_id: Indexed(str, unique=True) = Field(..., description="Unique snapshot identifier")
    portfolio_id: str = Field(..., description="Portfolio ID")
    client_id: str = Field(..., description="Client ID")
    snapshot_date: datetime = Field(..., description="Snapshot timestamp")
    
    # Portfolio state
    total_value: float = Field(ge=0)
    cash_balance: float = Field(ge=0)
    invested_value: float = Field(ge=0)
    
    # Holdings snapshot
    holdings: Dict[str, Dict] = Field(
        default_factory=dict, description="Holdings at snapshot time"
    )
    
    # Performance metrics
    daily_return: float = Field(default=0)
    cumulative_return: float = Field(default=0)
    
    # Allocation
    allocation: Dict[str, float] = Field(
        default_factory=dict, description="Asset class allocation"
    )
    
    # Metadata
    simulation_month: Optional[int] = Field(None, description="Simulation month number")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "portfolio_snapshots"
        indexes = [
            [("portfolio_id", 1)],
            [("client_id", 1)],
            [("snapshot_date", 1)],
            [("portfolio_id", 1), ("snapshot_date", -1)],
            [("simulation_month", 1)],
        ]
