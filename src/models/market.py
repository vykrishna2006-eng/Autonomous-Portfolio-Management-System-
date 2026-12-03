"""
Market data models for assets and prices.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Indexed
from pydantic import Field


class AssetClass(str, Enum):
    """Asset classification."""

    EQUITY = "EQUITY"
    BOND = "BOND"
    CASH = "CASH"
    COMMODITY = "COMMODITY"
    REAL_ESTATE = "REAL_ESTATE"
    ALTERNATIVE = "ALTERNATIVE"


class Sector(str, Enum):
    """Stock market sectors."""

    TECHNOLOGY = "TECHNOLOGY"
    HEALTHCARE = "HEALTHCARE"
    FINANCIAL = "FINANCIAL"
    CONSUMER_DISCRETIONARY = "CONSUMER_DISCRETIONARY"
    CONSUMER_STAPLES = "CONSUMER_STAPLES"
    ENERGY = "ENERGY"
    UTILITIES = "UTILITIES"
    INDUSTRIALS = "INDUSTRIALS"
    MATERIALS = "MATERIALS"
    REAL_ESTATE = "REAL_ESTATE"
    TELECOMMUNICATIONS = "TELECOMMUNICATIONS"
    GOVERNMENT = "GOVERNMENT"  # For bonds
    CORPORATE = "CORPORATE"  # For bonds
    CASH_EQUIVALENT = "CASH_EQUIVALENT"


class Asset(Document):
    """Asset master data."""

    ticker: Indexed(str, unique=True) = Field(..., description="Asset ticker symbol")
    name: str = Field(..., description="Asset name")
    asset_class: AssetClass = Field(..., description="Asset classification")
    sector: Optional[Sector] = Field(None, description="Sector classification")
    
    # Asset characteristics
    expected_return: float = Field(description="Expected annual return")
    volatility: float = Field(gt=0, description="Annualized volatility")
    beta: Optional[float] = Field(None, description="Market beta")
    
    # Trading information
    is_tradable: bool = Field(default=True)
    min_lot_size: float = Field(default=1.0)
    
    # Metadata
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "assets"
        indexes = [
            [("asset_class", 1)],
            [("sector", 1)],
        ]


class MarketPrice(Document):
    """Historical market price data."""

    ticker: str = Field(..., description="Asset ticker symbol")
    date: datetime = Field(..., description="Price date")
    
    # OHLC data
    open_price: float = Field(gt=0, description="Opening price")
    high_price: float = Field(gt=0, description="Highest price")
    low_price: float = Field(gt=0, description="Lowest price")
    close_price: float = Field(gt=0, description="Closing price")
    
    # Volume and returns
    volume: Optional[float] = Field(None, ge=0, description="Trading volume")
    returns: Optional[float] = Field(None, description="Daily return")
    
    # Metadata
    is_simulated: bool = Field(default=False, description="Whether price is simulated")
    simulation_scenario: Optional[str] = Field(None, description="Simulation scenario name")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "market_prices"
        indexes = [
            [("ticker", 1)],
            [("date", 1)],
            [("ticker", 1), ("date", -1)],
            [("simulation_scenario", 1)],
        ]
