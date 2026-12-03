"""
Base agent class with common functionality.
"""

import logging
import time
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional

from src.models.decision import AgentDecision, AgentType, DecisionStatus, DecisionType

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all autonomous agents."""

    def __init__(self, agent_type: AgentType, name: str):
        """
        Initialize base agent.
        
        Args:
            agent_type: Type of agent
            name: Agent instance name
        """
        self.agent_type = agent_type
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    async def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input and generate output.
        
        Args:
            context: Input context dictionary
            
        Returns:
            Output dictionary with agent decision
        """
        pass

    async def execute(
        self,
        context: Dict[str, Any],
        client_id: Optional[str] = None,
        portfolio_id: Optional[str] = None,
        order_id: Optional[str] = None,
    ) -> AgentDecision:
        """
        Execute agent with timing and decision tracking.
        
        Args:
            context: Input context
            client_id: Related client ID
            portfolio_id: Related portfolio ID
            order_id: Related order ID
            
        Returns:
            AgentDecision document
        """
        decision_id = f"{self.agent_type.value}_{uuid.uuid4().hex[:12]}"
        start_time = time.time()
        
        self.logger.info(f"Agent {self.name} starting execution: {decision_id}")
        
        try:
            # Process the request
            output = await self.process(context)
            
            # Calculate processing time
            processing_time_ms = (time.time() - start_time) * 1000
            
            # Create decision record
            decision = AgentDecision(
                decision_id=decision_id,
                agent_type=self.agent_type,
                agent_name=self.name,
                client_id=client_id,
                portfolio_id=portfolio_id,
                order_id=order_id,
                decision_type=output.get("decision_type", DecisionType.ANALYSIS),
                status=DecisionStatus.COMPLETED,
                input_data=self._sanitize_input(context),
                output_data=output,
                reasoning=output.get("reasoning", ""),
                confidence_score=output.get("confidence_score"),
                recommendations=output.get("recommendations", []),
                processing_time_ms=processing_time_ms,
                success=True,
                decision_time=datetime.utcnow(),
            )
            
            # Save decision to database
            await decision.insert()
            
            self.logger.info(
                f"Agent {self.name} completed successfully in {processing_time_ms:.2f}ms"
            )
            
            return decision
            
        except Exception as e:
            # Calculate processing time even for failures
            processing_time_ms = (time.time() - start_time) * 1000
            
            self.logger.error(f"Agent {self.name} failed: {e}", exc_info=True)
            
            # Create failure decision record
            decision = AgentDecision(
                decision_id=decision_id,
                agent_type=self.agent_type,
                agent_name=self.name,
                client_id=client_id,
                portfolio_id=portfolio_id,
                order_id=order_id,
                decision_type=DecisionType.ANALYSIS,
                status=DecisionStatus.FAILED,
                input_data=self._sanitize_input(context),
                output_data={},
                reasoning=f"Agent execution failed: {str(e)}",
                processing_time_ms=processing_time_ms,
                success=False,
                error_message=str(e),
                decision_time=datetime.utcnow(),
            )
            
            # Save failure decision
            await decision.insert()
            
            raise

    def _sanitize_input(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize input data for storage (remove sensitive info).
        
        Args:
            context: Input context
            
        Returns:
            Sanitized context
        """
        # Create a shallow copy to avoid modifying original
        sanitized = dict(context)
        
        # Remove any sensitive fields if present
        sensitive_keys = ["password", "secret", "token", "api_key"]
        for key in sensitive_keys:
            if key in sanitized:
                sanitized[key] = "***REDACTED***"
        
        return sanitized

    def _create_reasoning(self, factors: Dict[str, Any]) -> str:
        """
        Create human-readable reasoning from factors.
        
        Args:
            factors: Dictionary of reasoning factors
            
        Returns:
            Formatted reasoning string
        """
        reasoning_parts = []
        for key, value in factors.items():
            reasoning_parts.append(f"{key}: {value}")
        
        return " | ".join(reasoning_parts)
