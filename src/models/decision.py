"""
Agent decision models.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field


class AgentType(str, Enum):
    """Types of autonomous agents."""

    PORTFOLIO = "PORTFOLIO"
    MARKET = "MARKET"
    RISK = "RISK"
    COMPLIANCE = "COMPLIANCE"
    OPTIMIZATION = "OPTIMIZATION"
    EXECUTION = "EXECUTION"


class DecisionType(str, Enum):
    """Type of decision made by agent."""

    ANALYSIS = "ANALYSIS"
    RECOMMENDATION = "RECOMMENDATION"
    APPROVAL = "APPROVAL"
    REJECTION = "REJECTION"
    EXECUTION = "EXECUTION"


class DecisionStatus(str, Enum):
    """Status of agent decision."""

    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SUPERSEDED = "SUPERSEDED"


class AgentDecision(Document):
    """Agent decision and reasoning document."""

    decision_id: Indexed(str, unique=True) = Field(..., description="Unique decision identifier")
    agent_type: AgentType = Field(..., description="Type of agent")
    agent_name: str = Field(..., description="Agent instance name")
    
    # Context
    client_id: Optional[str] = Field(None, description="Related client ID")
    portfolio_id: Optional[str] = Field(None, description="Related portfolio ID")
    order_id: Optional[str] = Field(None, description="Related order ID")
    
    # Decision details
    decision_type: DecisionType = Field(..., description="Type of decision")
    status: DecisionStatus = Field(default=DecisionStatus.PENDING)
    
    # Input and output
    input_data: Dict[str, Any] = Field(default_factory=dict, description="Input to agent")
    output_data: Dict[str, Any] = Field(default_factory=dict, description="Agent output")
    
    # Reasoning and explanation
    reasoning: str = Field(description="Explanation of decision")
    confidence_score: Optional[float] = Field(
        None, ge=0, le=1, description="Confidence in decision"
    )
    
    # Recommendations
    recommendations: List[str] = Field(
        default_factory=list, description="List of recommendations"
    )
    
    # Metrics and performance
    processing_time_ms: Optional[float] = Field(None, ge=0, description="Processing time")
    success: bool = Field(default=True, description="Whether decision succeeded")
    error_message: Optional[str] = Field(None, description="Error if failed")
    
    # Simulation context
    simulation_run_id: Optional[str] = Field(None, description="Related simulation run")
    simulation_month: Optional[int] = Field(None, description="Simulation month")
    
    # Timestamps
    decision_time: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "agent_decisions"
        indexes = [
            [("agent_type", 1)],
            [("client_id", 1)],
            [("portfolio_id", 1)],
            [("order_id", 1)],
            [("decision_time", 1)],
            [("simulation_run_id", 1)],
            [("agent_type", 1), ("decision_time", -1)],
            [("client_id", 1), ("decision_time", -1)],
        ]
