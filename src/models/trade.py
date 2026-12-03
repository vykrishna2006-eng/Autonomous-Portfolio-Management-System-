"""
Trade order models.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Indexed
from pydantic import Field


class OrderSide(str, Enum):
    """Trade side."""

    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(str, Enum):
    """Order execution status."""

    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXECUTED = "EXECUTED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class OrderType(str, Enum):
    """Order type."""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    REBALANCE = "REBALANCE"


class TradeOrder(Document):
    """Trade order document."""

    order_id: Indexed(str, unique=True) = Field(..., description="Unique order identifier")
    client_id: str = Field(..., description="Client ID")
    portfolio_id: str = Field(..., description="Portfolio ID")
    
    # Order details
    ticker: str = Field(..., description="Asset ticker")
    side: OrderSide = Field(..., description="Buy or sell")
    order_type: OrderType = Field(default=OrderType.MARKET)
    
    # Quantity and pricing
    quantity: float = Field(gt=0, description="Order quantity")
    price: Optional[float] = Field(None, gt=0, description="Order price")
    total_value: float = Field(gt=0, description="Total order value")
    
    # Execution details
    status: OrderStatus = Field(default=OrderStatus.PROPOSED)
    executed_price: Optional[float] = Field(None, description="Actual execution price")
    executed_quantity: Optional[float] = Field(None, description="Actual executed quantity")
    executed_value: Optional[float] = Field(None, description="Total executed value")
    
    # Agent and reasoning
    proposed_by_agent: str = Field(..., description="Agent that proposed this trade")
    reasoning: str = Field(description="Explanation for the trade")
    
    # Compliance
    compliance_checked: bool = Field(default=False)
    compliance_passed: bool = Field(default=False)
    rejection_reason: Optional[str] = Field(None, description="Why trade was rejected")
    
    # Risk assessment
    pre_trade_risk_score: Optional[float] = Field(None, description="Risk score before trade")
    post_trade_risk_score: Optional[float] = Field(None, description="Risk score after trade")
    
    # Impact analysis
    portfolio_value_before: Optional[float] = None
    portfolio_value_after: Optional[float] = None
    allocation_change: Optional[dict] = None
    
    # Idempotency and versioning
    idempotency_key: Indexed(str, unique=True) = Field(..., description="Idempotency key")
    
    # Timestamps
    proposed_at: datetime = Field(default_factory=datetime.utcnow)
    approved_at: Optional[datetime] = None
    executed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "trade_orders"
        indexes = [
            [("client_id", 1)],
            [("portfolio_id", 1)],
            [("ticker", 1)],
            [("status", 1)],
            [("client_id", 1), ("created_at", -1)],
            [("portfolio_id", 1), ("status", 1)],
        ]
