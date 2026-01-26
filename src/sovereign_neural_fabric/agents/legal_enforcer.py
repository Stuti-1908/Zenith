"""
Legal Enforcer Agent - Phase 2: THE ENFORCER
Performs multi-hop reasoning for legal compliance
"""

from typing import List, Dict, Any, Optional
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate

from sovereign_neural_fabric.agents.base_agent import BaseAgent
from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import (
    LEGAL_CONFIDENCE_THRESHOLD,
    MAX_REASONING_HOPS,
    MIN_EVIDENCE_SOURCES,
    DEFAULT_LLM_TEMPERATURE
)
from sovereign_neural_fabric.core.errors import (
    LegalComplianceError,
    HumanEscalationRequired
)
from sovereign_neural_fabric.core.logging import get_logger
from sovereign_neural_fabric.core.types import (
    AgentState,
    ComplianceResult,
    ComplianceQuery,
    ComplianceStatus
)
from sovereign_neural_fabric.etl.knowledge_builder import KnowledgeGraphBuilder

logger = get_logger(__name__)


class LegalEnforcerAgent(BaseAgent):
    """
    Legal Enforcer Agent with Multi-Hop Reasoning
    
    Capabilities:
    - Multi-hop knowledge graph traversal
    - Legal compliance analysis
    - Automated reasoning with confidence scoring
    - Human escalation for low-confidence decisions
    
    Example Query: "Does Contract X violate 2026 AI Decree Article 4?"
    """
    
    def __init__(self):
        super().__init__(
            agent_name="Legal Enforcer",
            role="Legal Compliance & Multi-Hop Reasoning"
        )
        
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            temperature=DEFAULT_LLM_TEMPERATURE,
            api_key=settings.openai_api_key
        )
        
        self.kg_builder = KnowledgeGraphBuilder()
        
        self.reasoning_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert UAE legal compliance analyst.

Your task is to analyze legal compliance questions using evidence from the knowledge graph.

Rules:
1. Base your analysis ONLY on the provided evidence
2. Provide clear legal reasoning
3. Assign a confidence score (0.0-1.0) based on evidence strength
4. If confidence < 0.95, recommend human review

Evidence Quality Factors:
- Strong: Multiple sources, direct references, clear legal language
- Medium: Single source, indirect references, interpretable clauses
- Weak: Unclear connections, ambiguous language, missing references

Format your response as JSON:
{{
    "status": "compliant|non_compliant|requires_review",
    "confidence_score": 0.XX,
    "reasoning": "Your detailed legal reasoning...",
    "evidence_summary": "Summary of evidence used...",
    "requires_human_review": true|false
}}"""),
            ("user", """Question: {question}

Evidence from Knowledge Graph:
{evidence}

Graph Paths Found:
{paths}

Cypher Query Used:
{cypher_query}

Analyze this legal compliance question.""")
        ])
    
    async def process(self, state: AgentState) -> AgentState:
        """
        Process legal compliance query
        
        Args:
            state: Agent state with query
        
        Returns:
            Updated state with compliance result
        """
        if not self.validate_state(state):
            state.error = "Invalid agent state"
            return state
        
        query = state.query
        if not query:
            state.error = "No query provided"
            return state
        
        self.log_action("PROCESS_LEGAL_QUERY", f"Processing: {query}")
        
        try:
            # Perform compliance analysis
            result = await self.analyze_compliance(query, state.context)
            state.result = result
            
            # Log the result
            self.log_action(
                "COMPLIANCE_ANALYSIS_COMPLETE",
                f"Status: {result.status}, Confidence: {result.confidence_score:.2%}"
            )
            
        except HumanEscalationRequired as e:
            logger.warning(str(e))
            state.error = str(e)
        except Exception as e:
            logger.error(f"Legal analysis failed: {e}")
            state.error = str(e)
        
        return state
    
    async def analyze_compliance(
        self,
        question: str,
        context: Dict[str, Any]
    ) -> ComplianceResult:
        """
        Analyze legal compliance question with multi-hop reasoning
        
        Args:
            question: Compliance question
            context: Additional context (contract details, etc.)
        
        Returns:
            ComplianceResult with analysis
        """
        logger.info(f"Analyzing compliance: {question}")
        
        # Create query object
        query = ComplianceQuery(
            query_id=context.get("query_id", "unknown"),
            question=question,
            context=context
        )
        
        # Extract entities from question
        entities = self._extract_entities(question, context)
        
        # Perform multi-hop graph search
        evidence = self._gather_evidence(entities)
        
        # Generate reasoning with LLM
        result = await self._generate_compliance_reasoning(
            query=query,
            evidence=evidence
        )
        
        # Check if human review is required
        if result.requires_human_review:
            raise HumanEscalationRequired(
                reason=f"Confidence {result.confidence_score:.2%} below threshold",
                confidence_score=result.confidence_score,
                threshold=settings.legal_confidence_threshold
            )
        
        return result
    
    def _extract_entities(
        self,
        question: str,
        context: Dict[str, Any]
    ) -> Dict[str, List[str]]:
        """
        Extract relevant entities from question and context
        
        Args:
            question: Compliance question
            context: Additional context
        
        Returns:
            Dictionary of entity types and values
        """
        entities = {
            "contracts": [],
            "laws": [],
            "articles": [],
            "requirements": []
        }
        
        # Extract from context
        if "contract_id" in context:
            entities["contracts"].append(context["contract_id"])
        
        if "relevant_laws" in context:
            entities["laws"].extend(context["relevant_laws"])
        
        # Simple keyword extraction from question
        if "AI Decree" in question or "2026" in question:
            entities["laws"].append("uae-2026-ai-decree-47")
        
        if "Article" in question:
            # Extract article numbers
            import re
            articles = re.findall(r'Article\s+(\d+)', question)
            entities["articles"].extend([f"Article {a}" for a in articles])
        
        logger.debug(f"Extracted entities: {entities}")
        return entities
    
    def _gather_evidence(
        self,
        entities: Dict[str, List[str]]
    ) -> Dict[str, Any]:
        """
        Gather evidence from knowledge graph using multi-hop queries
        
        Args:
            entities: Extracted entities
        
        Returns:
            Evidence dictionary with paths and relationships
        """
        evidence = {
            "paths": [],
            "violations": [],
            "compliance": [],
            "cypher_queries": []
        }
        
        # Search for contract-law relationships
        if entities["contracts"] and entities["laws"]:
            for contract in entities["contracts"]:
                for law in entities["laws"]:
                    # Multi-hop query
                    paths = self.kg_builder.multi_hop_query(
                        start_entity=contract,
                        target_entity=law,
                        max_hops=MAX_REASONING_HOPS
                    )
                    evidence["paths"].extend(paths)
                    
                    # Get compliance path for audit
                    cypher = self.kg_builder.get_compliance_path(contract, law)
                    evidence["cypher_queries"].append(cypher)
        
        # Find violations
        if entities["contracts"]:
            for contract in entities["contracts"]:
                violations = self.kg_builder.find_violations(contract)
                evidence["violations"].extend(violations)
        
        logger.info(f"Gathered evidence: {len(evidence['paths'])} paths, {len(evidence['violations'])} violations")
        
        return evidence
    
    async def _generate_compliance_reasoning(
        self,
        query: ComplianceQuery,
        evidence: Dict[str, Any]
    ) -> ComplianceResult:
        """
        Generate legal reasoning using LLM with evidence
        
        Args:
            query: Compliance query
            evidence: Evidence from knowledge graph
        
        Returns:
            ComplianceResult with reasoning
        """
        # Format evidence for LLM
        evidence_text = self._format_evidence(evidence)
        paths_text = self._format_paths(evidence.get("paths", []))
        cypher_text = "\n".join(evidence.get("cypher_queries", []))
        
        # Get LLM reasoning
        messages = self.reasoning_prompt.format_messages(
            question=query.question,
            evidence=evidence_text,
            paths=paths_text,
            cypher_query=cypher_text
        )
        
        response = await self.llm.ainvoke(messages)
        
        # Parse response (simplified - in production use proper JSON parsing)
        import json
        try:
            analysis = json.loads(response.content)
        except:
            # Fallback if JSON parsing fails
            analysis = {
                "status": "requires_review",
                "confidence_score": 0.5,
                "reasoning": response.content,
                "evidence_summary": evidence_text,
                "requires_human_review": True
            }
        
        # Create compliance result
        result = ComplianceResult(
            query_id=query.query_id,
            status=ComplianceStatus(analysis["status"]),
            confidence_score=analysis["confidence_score"],
            confidence_level=self._get_confidence_level(analysis["confidence_score"]),
            reasoning=analysis["reasoning"],
            evidence=[evidence_text],
            cypher_query=cypher_text,
            requires_human_review=analysis.get("requires_human_review", True)
        )
        
        return result
    
    def _format_evidence(self, evidence: Dict[str, Any]) -> str:
        """Format evidence dictionary for LLM"""
        formatted = []
        
        if evidence.get("violations"):
            formatted.append("VIOLATIONS FOUND:")
            for v in evidence["violations"]:
                formatted.append(f"  - {v['violated_law']} (confidence: {v['confidence']:.2%})")
        
        if evidence.get("paths"):
            formatted.append(f"\nGRAPH PATHS: {len(evidence['paths'])} paths found")
        
        return "\n".join(formatted) if formatted else "No evidence found"
    
    def _format_paths(self, paths: List[Dict[str, Any]]) -> str:
        """Format graph paths for LLM"""
        if not paths:
            return "No paths found"
        
        formatted = []
        for i, path in enumerate(paths[:3], 1):  # Limit to top 3
            relationships = " -> ".join(path.get("relationship_types", []))
            formatted.append(f"Path {i}: {relationships} (length: {path.get('path_length', 0)})")
        
        return "\n".join(formatted)
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level from score"""
        from sovereign_neural_fabric.core.types import ConfidenceLevel
        
        if score >= 0.95:
            return ConfidenceLevel.HIGH
        elif score >= 0.80:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW
    
    def close(self):
        """Close knowledge graph connection"""
        self.kg_builder.close()
