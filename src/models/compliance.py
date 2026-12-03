"""
Compliance check models.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field


class ComplianceCheckType(str, Enum):
    """Type of compliance check."""

    PRE_TRADE = "PRE_TRADE"
    POST_TRADE = "POST_TRADE"
    PORTFOLIO_REVIEW = "PORTFOLIO_REVIEW"
    MANDATE_VALIDATION = "MANDATE_VALIDATION"
    RISK_LIMIT = "RISK_LIMIT"


class ComplianceStatus(str, Enum):
    """Compliance check result."""

    PASSED = "PASSED"
    FAILED = "FAILED"
    WARNING = "WARNING"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"


class ViolationType(str, Enum):
    """Types of compliance violations."""

    ALLOCATION_BREACH = "ALLOCATION_BREACH"
    CONCENTRATION_BREACH = "CONCENTRATION_BREACH"
    RESTRICTED_ASSET = "RESTRICTED_ASSET"
    INSUFFICIENT_CASH = "INSUFFICIENT_CASH"
    MANDATE_VIOLATION = "MANDATE_VIOLATION"
    RISK_LIMIT_BREACH = "RISK_LIMIT_BREACH"
    SUITABILITY_MISMATCH = "SUITABILITY_MISMATCH"
    TRANSACTION_SIZE = "TRANSACTION_SIZE"


class ComplianceCheck(Document):
    """Compliance check document."""

    check_id: Indexed(str, unique=True) = Field(..., description="Unique check identifier")
    check_type: ComplianceCheckType = Field(..., description="Type of check")
    
    # Context
    client_id: str = Field(..., description="Client ID")
    portfolio_id: Optional[str] = Field(None, description="Portfolio ID")
    order_id: Optional[str] = Field(None, description="Order ID being checked")
    
    # Check details
    status: ComplianceStatus = Field(..., description="Check result")
    passed: bool = Field(description="Whether check passed")
    
    # Violations
    violations: List[ViolationType] = Field(
        default_factory=list, description="List of violations found"
    )
    violation_details: List[Dict] = Field(
        default_factory=list, description="Detailed violation information"
    )
    
    # Rules checked
    rules_checked: List[str] = Field(default_factory=list, description="Rules validated")
    rules_passed: List[str] = Field(default_factory=list, description="Rules that passed")
    rules_failed: List[str] = Field(default_factory=list, description="Rules that failed")
    
    # Measured values
    measured_values: Dict[str, float] = Field(
        default_factory=dict, description="Actual measured values"
    )
    limit_values: Dict[str, float] = Field(
        default_factory=dict, description="Allowed limit values"
    )
    
    # Action taken
    action_taken: Optional[str] = Field(None, description="Action taken based on check")
    override_applied: bool = Field(default=False, description="Whether override was applied")
    override_reason: Optional[str] = Field(None, description="Reason for override")
    
    # Explanation
    summary: str = Field(description="Summary of compliance check")
    recommendations: List[str] = Field(
        default_factory=list, description="Recommended actions"
    )
    
    # Timestamps
    checked_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "compliance_checks"
        indexes = [
            [("check_type", 1)],
            [("client_id", 1)],
            [("portfolio_id", 1)],
            [("order_id", 1)],
            [("status", 1)],
            [("passed", 1)],
            [("checked_at", 1)],
            [("client_id", 1), ("checked_at", -1)],
            [("order_id", 1), ("check_type", 1)],
        ]
