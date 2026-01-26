"""Base Agent for Sovereign Neural Fabric"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from datetime import datetime

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import AgentState, ComplianceResult

logger = get_logger(__name__)


class BaseAgent(ABC):
    """
    Base class for all SNF agents
    
    All agents follow the Board of Directors pattern:
    - Each agent has a specific role and expertise
    - Agents collaborate through LangGraph orchestration
    - All actions are audited for compliance
    """
    
    def __init__(self, agent_name: str, role: str):
        self.agent_name = agent_name
        self.role = role
        self.created_at = datetime.utcnow()
        
        logger.info(f"Initialized {self.agent_name} (role={self.role})")
    
    @abstractmethod
    async def process(self, state: AgentState) -> AgentState:
        """
        Process the agent state and return updated state
        
        Args:
            state: Current agent state
        
        Returns:
            Updated agent state
        """
        pass
    
    def log_action(self, action: str, details: str, **kwargs):
        """
        Log an agent action to audit trail
        
        Args:
            action: Action being performed
            details: Action details
            **kwargs: Additional metadata
        """
        audit_log(
            user=self.agent_name,
            action=action,
            details=details,
            role=self.role,
            **kwargs
        )
    
    def validate_state(self, state: AgentState) -> bool:
        """
        Validate that the agent state is valid
        
        Args:
            state: Agent state to validate
        
        Returns:
            True if valid
        """
        if not isinstance(state, AgentState):
            logger.error("Invalid state: not an AgentState instance")
            return False
        
        return True
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.agent_name}, role={self.role})"
