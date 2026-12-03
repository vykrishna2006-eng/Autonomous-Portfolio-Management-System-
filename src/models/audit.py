"""
Audit log models for immutable event tracking.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from beanie import Document, Indexed
from pydantic import Field


class EventType(str, Enum):
    """Types of auditable events."""

    # Portfolio events
    PORTFOLIO_CREATED = "PORTFOLIO_CREATED"
    PORTFOLIO_UPDATED = "PORTFOLIO_UPDATED"
    PORTFOLIO_REBALANCED = "PORTFOLIO_REBALANCED"
    
    # Trading events
    TRADE_PROPOSED = "TRADE_PROPOSED"
    TRADE_APPROVED = "TRADE_APPROVED"
    TRADE_REJECTED = "TRADE_REJECTED"
    TRADE_EXECUTED = "TRADE_EXECUTED"
    TRADE_FAILED = "TRADE_FAILED"
    
    # Compliance events
    COMPLIANCE_CHECK_PASSED = "COMPLIANCE_CHECK_PASSED"
    COMPLIANCE_CHECK_FAILED = "COMPLIANCE_CHECK_FAILED"
    COMPLIANCE_BREACH = "COMPLIANCE_BREACH"
    
    # Agent events
    AGENT_DECISION = "AGENT_DECISION"
    AGENT_RECOMMENDATION = "AGENT_RECOMMENDATION"
    
    # System events
    SIMULATION_STARTED = "SIMULATION_STARTED"
    SIMULATION_COMPLETED = "SIMULATION_COMPLETED"
    SYSTEM_ERROR = "SYSTEM_ERROR"


class EventSeverity(str, Enum):
    """Event severity levels."""

    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AuditLog(Document):
    """Immutable audit log entry."""

    log_id: Indexed(str, unique=True) = Field(..., description="Unique log identifier")
    event_type: EventType = Field(..., description="Type of event")
    severity: EventSeverity = Field(default=EventSeverity.INFO)
    
    # Context
    client_id: Optional[str] = Field(None, description="Related client ID")
    portfolio_id: Optional[str] = Field(None, description="Related portfolio ID")
    order_id: Optional[str] = Field(None, description="Related order ID")
    agent_type: Optional[str] = Field(None, description="Agent that triggered event")
    
    # Event details
    event_description: str = Field(description="Human-readable description")
    event_data: Dict[str, Any] = Field(default_factory=dict, description="Event payload")
    
    # State changes
    before_state: Optional[Dict[str, Any]] = Field(None, description="State before event")
    after_state: Optional[Dict[str, Any]] = Field(None, description="State after event")
    
    # Metadata
    source_system: str = Field(default="yubi_wealth", description="Source system")
    source_module: Optional[str] = Field(None, description="Source module/component")
    user_id: Optional[str] = Field(None, description="User ID if applicable")
    
    # Simulation context
    simulation_run_id: Optional[str] = Field(None, description="Related simulation")
    simulation_month: Optional[int] = Field(None, description="Simulation month")
    
    # Timestamp - immutable, never updated
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "audit_logs"
        indexes = [
            [("event_type", 1)],
            [("client_id", 1)],
            [("timestamp", 1)],
            [("severity", 1)],
            [("client_id", 1), ("timestamp", -1)],
            [("event_type", 1), ("timestamp", -1)],
            [("simulation_run_id", 1)],
        ]
        
        # Audit logs are append-only
        use_state_management = False
