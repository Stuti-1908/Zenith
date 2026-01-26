"""Type definitions for Sovereign Neural Fabric"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ComplianceStatus(str, Enum):
    """Legal compliance status"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    REQUIRES_REVIEW = "requires_review"
    UNKNOWN = "unknown"


class ConfidenceLevel(str, Enum):
    """Confidence level for AI decisions"""
    HIGH = "high"  # >= 0.95
    MEDIUM = "medium"  # 0.80 - 0.94
    LOW = "low"  # < 0.80


class LegalDocument(BaseModel):
    """UAE Legal Document Model"""
    document_id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., description="Document title")
    document_type: str = Field(..., description="Type of legal document")
    issue_date: datetime = Field(..., description="Date of issuance")
    effective_date: Optional[datetime] = Field(None, description="Effective date")
    authority: str = Field(..., description="Issuing authority")
    content: str = Field(..., description="Full document content")
    url: Optional[str] = Field(None, description="Source URL")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "uae-2026-ai-decree-47",
                "title": "Federal Decree-Law No. 47 of 2026 on AI Governance",
                "document_type": "federal_decree",
                "issue_date": "2026-03-15T00:00:00Z",
                "authority": "UAE Federal Government",
                "content": "Article 1: Definitions...",
            }
        }


class LegalTriplet(BaseModel):
    """Knowledge Graph Triplet (Subject-Predicate-Object)"""
    subject: str = Field(..., description="Subject entity")
    predicate: str = Field(..., description="Relationship type")
    object: str = Field(..., description="Object entity")
    source_document: str = Field(..., description="Source document ID")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ComplianceQuery(BaseModel):
    """Legal compliance query"""
    query_id: str = Field(..., description="Unique query identifier")
    question: str = Field(..., description="Compliance question")
    context: Dict[str, Any] = Field(default_factory=dict, description="Query context")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ComplianceResult(BaseModel):
    """Legal compliance analysis result"""
    query_id: str = Field(..., description="Related query ID")
    status: ComplianceStatus = Field(..., description="Compliance status")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    confidence_level: ConfidenceLevel = Field(..., description="Confidence level")
    reasoning: str = Field(..., description="Legal reasoning")
    evidence: List[str] = Field(default_factory=list, description="Evidence sources")
    cypher_query: Optional[str] = Field(None, description="Neo4j Cypher query used")
    requires_human_review: bool = Field(..., description="Human review required flag")
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    
    @classmethod
    def from_score(
        cls,
        query_id: str,
        confidence_score: float,
        reasoning: str,
        evidence: List[str],
        threshold: float = 0.95,
        **kwargs
    ):
        """Create result from confidence score"""
        # Determine status and level
        if confidence_score >= threshold:
            confidence_level = ConfidenceLevel.HIGH
            status = ComplianceStatus.COMPLIANT
            requires_review = False
        elif confidence_score >= 0.80:
            confidence_level = ConfidenceLevel.MEDIUM
            status = ComplianceStatus.REQUIRES_REVIEW
            requires_review = True
        else:
            confidence_level = ConfidenceLevel.LOW
            status = ComplianceStatus.UNKNOWN
            requires_review = True
        
        return cls(
            query_id=query_id,
            status=status,
            confidence_score=confidence_score,
            confidence_level=confidence_level,
            reasoning=reasoning,
            evidence=evidence,
            requires_human_review=requires_review,
            **kwargs
        )


class AgentState(BaseModel):
    """State for LangGraph agent"""
    messages: List[Dict[str, Any]] = Field(default_factory=list)
    query: Optional[str] = None
    context: Dict[str, Any] = Field(default_factory=dict)
    result: Optional[ComplianceResult] = None
    error: Optional[str] = None


class AuditRecord(BaseModel):
    """Audit trail record"""
    record_id: str = Field(..., description="Unique record ID")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user: str = Field(..., description="User or system component")
    action: str = Field(..., description="Action performed")
    details: str = Field(..., description="Action details")
    query_id: Optional[str] = Field(None, description="Related query ID")
    compliance_result: Optional[ComplianceResult] = Field(None)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class KillSwitchStatus(BaseModel):
    """Sovereign kill switch status"""
    is_active: bool = Field(..., description="Kill switch active status")
    activated_at: Optional[datetime] = Field(None, description="Activation timestamp")
    activated_by: Optional[str] = Field(None, description="Who activated it")
    reason: Optional[str] = Field(None, description="Activation reason")
    failed_attempts: int = Field(default=0, description="Failed authentication attempts")
