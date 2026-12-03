"""
Client and investment policy models.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from beanie import Document, Indexed
from pydantic import BaseModel, Field


class RiskProfile(str, Enum):
    """Client risk tolerance levels."""

    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"


class InvestmentObjective(str, Enum):
    """Investment objectives."""

    CAPITAL_PRESERVATION = "CAPITAL_PRESERVATION"
    INCOME_GENERATION = "INCOME_GENERATION"
    BALANCED_GROWTH = "BALANCED_GROWTH"
    CAPITAL_GROWTH = "CAPITAL_GROWTH"
    AGGRESSIVE_GROWTH = "AGGRESSIVE_GROWTH"


class InvestmentConstraints(BaseModel):
    """Client-specific investment constraints."""

    max_equity_allocation: float = Field(ge=0, le=100, description="Maximum equity allocation %")
    min_equity_allocation: float = Field(ge=0, le=100, description="Minimum equity allocation %")
    max_bond_allocation: float = Field(ge=0, le=100, description="Maximum bond allocation %")
    min_bond_allocation: float = Field(ge=0, le=100, description="Minimum bond allocation %")
    max_cash_allocation: float = Field(ge=0, le=100, description="Maximum cash allocation %")
    min_cash_allocation: float = Field(ge=0, le=100, description="Minimum cash allocation %")
    max_single_asset_allocation: float = Field(
        ge=0, le=100, description="Maximum allocation to any single asset %"
    )
    max_sector_concentration: float = Field(
        ge=0, le=100, description="Maximum sector concentration %"
    )
    restricted_assets: List[str] = Field(default_factory=list, description="List of restricted asset tickers")
    allowed_asset_classes: List[str] = Field(
        default_factory=lambda: ["EQUITY", "BOND", "CASH"], description="Allowed asset classes"
    )


class Client(Document):
    """Client profile document."""

    client_id: Indexed(str, unique=True) = Field(..., description="Unique client identifier")
    name: str = Field(..., description="Client name")
    email: Optional[str] = Field(None, description="Client email")
    
    # Risk and objectives
    risk_profile: RiskProfile = Field(..., description="Client risk tolerance")
    investment_objective: InvestmentObjective = Field(..., description="Investment goal")
    investment_horizon_years: int = Field(ge=1, le=50, description="Investment time horizon")
    
    # Financial details
    initial_capital: float = Field(gt=0, description="Initial investment amount")
    current_value: float = Field(default=0, description="Current portfolio value")
    
    # Constraints
    constraints: InvestmentConstraints = Field(
        default_factory=InvestmentConstraints, description="Investment constraints"
    )
    
    # Status
    status: str = Field(default="ACTIVE", description="Client account status")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "clients"
        indexes = [
            [("status", 1)],
            [("risk_profile", 1)],
        ]


class InvestmentPolicy(Document):
    """Investment policy document containing detailed rules and limits."""

    policy_id: Indexed(str, unique=True) = Field(..., description="Unique policy identifier")
    client_id: Indexed(str) = Field(..., description="Associated client ID")
    
    # Risk limits
    max_portfolio_volatility: float = Field(gt=0, description="Maximum portfolio volatility (annualized)")
    max_drawdown_limit: float = Field(ge=0, le=100, description="Maximum allowed drawdown %")
    target_sharpe_ratio: Optional[float] = Field(None, description="Target Sharpe ratio")
    
    # Concentration limits
    max_single_position: float = Field(ge=0, le=100, description="Max single position %")
    max_sector_exposure: Dict[str, float] = Field(
        default_factory=dict, description="Max exposure by sector"
    )
    
    # Rebalancing rules
    rebalance_frequency_days: int = Field(default=30, description="Rebalancing frequency")
    rebalance_threshold: float = Field(
        default=0.05, ge=0, le=1, description="Drift threshold for rebalancing"
    )
    
    # Trading limits
    max_trade_size_percent: float = Field(
        default=10, ge=0, le=100, description="Max trade size as % of portfolio"
    )
    min_trade_size: float = Field(default=100, description="Minimum trade size")
    
    # Compliance flags
    requires_esg_screening: bool = Field(default=False)
    requires_tax_optimization: bool = Field(default=False)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "investment_policies"
        indexes = [
            [("client_id", 1)],
        ]
