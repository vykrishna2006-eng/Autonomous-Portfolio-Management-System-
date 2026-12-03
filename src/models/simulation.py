"""
Simulation run models.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field


class SimulationStatus(str, Enum):
    """Simulation execution status."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class MarketScenario(str, Enum):
    """Market scenarios for simulation."""

    NORMAL = "NORMAL"
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    CRISIS = "CRISIS"


class SimulationRun(Document):
    """Simulation run configuration and results."""

    run_id: Indexed(str, unique=True) = Field(..., description="Unique simulation identifier")
    name: str = Field(..., description="Simulation name")
    description: Optional[str] = Field(None, description="Simulation description")
    
    # Configuration
    num_clients: int = Field(gt=0, description="Number of clients")
    simulation_months: int = Field(gt=0, description="Simulation duration in months")
    start_date: datetime = Field(..., description="Simulation start date")
    end_date: datetime = Field(..., description="Simulation end date")
    
    # Market scenario
    market_scenario: MarketScenario = Field(
        default=MarketScenario.NORMAL, description="Market scenario"
    )
    random_seed: int = Field(default=42, description="Random seed for reproducibility")
    
    # Execution status
    status: SimulationStatus = Field(default=SimulationStatus.PENDING)
    current_month: int = Field(default=0, description="Current simulation month")
    progress_percent: float = Field(default=0, ge=0, le=100, description="Progress %")
    
    # Results summary
    total_trades_proposed: int = Field(default=0, ge=0)
    total_trades_executed: int = Field(default=0, ge=0)
    total_trades_rejected: int = Field(default=0, ge=0)
    total_compliance_checks: int = Field(default=0, ge=0)
    compliance_breaches: int = Field(default=0, ge=0)
    
    # Performance metrics
    aggregate_metrics: Dict[str, float] = Field(
        default_factory=dict, description="Aggregate performance metrics"
    )
    
    # Client results
    client_results: List[Dict[str, Any]] = Field(
        default_factory=list, description="Per-client results"
    )
    
    # Monthly snapshots
    monthly_results: List[Dict[str, Any]] = Field(
        default_factory=list, description="Monthly performance data"
    )
    
    # Agent statistics
    agent_statistics: Dict[str, Dict] = Field(
        default_factory=dict, description="Agent performance statistics"
    )
    
    # Error tracking
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Errors encountered")
    warnings: List[str] = Field(default_factory=list, description="Warnings")
    
    # Timing
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    
    # Metadata
    created_by: Optional[str] = Field(None, description="User who created simulation")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "simulation_runs"
        indexes = [
            [("status", 1)],
            [("created_at", 1)],
            [("market_scenario", 1)],
        ]
