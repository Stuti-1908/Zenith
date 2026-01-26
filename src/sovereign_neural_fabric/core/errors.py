"""Custom exceptions for Sovereign Neural Fabric"""


class SNFError(Exception):
    """Base exception for Sovereign Neural Fabric"""
    pass


class LegalComplianceError(SNFError):
    """Raised when legal compliance checks fail"""
    
    def __init__(
        self,
        message: str,
        confidence_score: float = 0.0,
        evidence: list = None,
        cypher_query: str = None
    ):
        self.message = message
        self.confidence_score = confidence_score
        self.evidence = evidence or []
        self.cypher_query = cypher_query
        super().__init__(self.message)
    
    def __str__(self):
        return (
            f"LegalComplianceError: {self.message} "
            f"(confidence: {self.confidence_score:.2%})"
        )


class HumanEscalationRequired(SNFError):
    """Raised when confidence is below threshold and human review is needed"""
    
    def __init__(
        self,
        reason: str,
        confidence_score: float,
        threshold: float = 0.95
    ):
        self.reason = reason
        self.confidence_score = confidence_score
        self.threshold = threshold
        message = (
            f"Human escalation required: {reason}. "
            f"Confidence {confidence_score:.2%} below threshold {threshold:.2%}"
        )
        super().__init__(message)


class KnowledgeGraphError(SNFError):
    """Raised for Neo4j knowledge graph errors"""
    pass


class VectorStoreError(SNFError):
    """Raised for Pinecone vector store errors"""
    pass


class ScrapingError(SNFError):
    """Raised when UAE Gazette scraping fails"""
    pass


class AgentExecutionError(SNFError):
    """Raised when agent execution fails"""
    
    def __init__(self, agent_name: str, message: str):
        self.agent_name = agent_name
        super().__init__(f"Agent '{agent_name}' failed: {message}")


class KillSwitchActivated(SNFError):
    """Raised when sovereign kill switch is activated"""
    
    def __init__(self, reason: str):
        super().__init__(f"🚨 KILL SWITCH ACTIVATED: {reason}")


class AuditTrailError(SNFError):
    """Raised when audit trail logging fails"""
    pass


class ConfigurationError(SNFError):
    """Raised for configuration errors"""
    pass


class AzureConnectionError(SNFError):
    """Raised for Azure cloud connection errors"""
    pass
