"""
Triplet Extractor for Knowledge Graph
Phase 1: THE REASONER - Relationship Extraction
"""

from typing import List
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import (
    DEFAULT_LLM_TEMPERATURE,
    MAX_TOKENS_LEGAL_ANALYSIS
)
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import LegalDocument, LegalTriplet

logger = get_logger(__name__)


class TripletList(BaseModel):
    """Container for multiple triplets"""
    triplets: List[LegalTriplet] = Field(description="List of extracted triplets")


class TripletExtractor:
    """
    Extract knowledge graph triplets from legal documents using LLM
    
    Triplets are in the form: (Subject) -[Predicate]-> (Object)
    Example: (Contract X) -[VIOLATES]-> (AI Decree Article 4)
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.openai_model,
            temperature=DEFAULT_LLM_TEMPERATURE,
            max_tokens=MAX_TOKENS_LEGAL_ANALYSIS,
            api_key=settings.openai_api_key
        )
        
        self.parser = PydanticOutputParser(pydantic_object=TripletList)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert legal analyst specializing in UAE law.
            
Your task is to extract knowledge graph triplets from legal documents.
A triplet consists of: (Subject) -[Predicate]-> (Object)

Valid relationship types (predicates):
- REFERENCES: One law references another
- AMENDS: One law amends another
- SUPERSEDES: One law replaces another
- IMPLEMENTS: Something implements a requirement
- VIOLATES: Something violates a law
- COMPLIES_WITH: Something complies with a law
- REQUIRES: A law requires something

Extract clear, factual relationships only.
Focus on legal requirements, compliance, and cross-references.

{format_instructions}"""),
            ("user", """Document: {title}
ID: {document_id}
Authority: {authority}

Content:
{content}

Extract all relevant legal knowledge graph triplets from this document.""")
        ])
        
        logger.info("Initialized Triplet Extractor")
    
    def extract_triplets(self, document: LegalDocument) -> List[LegalTriplet]:
        """
        Extract triplets from a legal document
        
        Args:
            document: Legal document to process
        
        Returns:
            List of extracted triplets
        """
        logger.info(f"Extracting triplets from: {document.document_id}")
        
        try:
            # Format prompt
            formatted_prompt = self.prompt.format_messages(
                format_instructions=self.parser.get_format_instructions(),
                title=document.title,
                document_id=document.document_id,
                authority=document.authority,
                content=document.content[:8000]  # Limit content length
            )
            
            # Get LLM response
            response = self.llm.invoke(formatted_prompt)
            
            # Parse triplets
            result = self.parser.parse(response.content)
            triplets = result.triplets
            
            # Add source document to each triplet
            for triplet in triplets:
                triplet.source_document = document.document_id
            
            logger.info(f"Extracted {len(triplets)} triplets from {document.document_id}")
            
            audit_log(
                user="SYSTEM",
                action="EXTRACT_TRIPLETS",
                details=f"Extracted {len(triplets)} triplets from {document.document_id}"
            )
            
            return triplets
        
        except Exception as e:
            logger.error(f"Failed to extract triplets from {document.document_id}: {e}")
            return []
    
    def extract_batch(self, documents: List[LegalDocument]) -> List[LegalTriplet]:
        """
        Extract triplets from multiple documents
        
        Args:
            documents: List of legal documents
        
        Returns:
            Combined list of all triplets
        """
        logger.info(f"Extracting triplets from {len(documents)} documents")
        
        all_triplets = []
        for document in documents:
            triplets = self.extract_triplets(document)
            all_triplets.extend(triplets)
        
        logger.info(f"Total triplets extracted: {len(all_triplets)}")
        
        return all_triplets
    
    def extract_compliance_relationships(
        self,
        contract_text: str,
        contract_id: str,
        relevant_laws: List[str]
    ) -> List[LegalTriplet]:
        """
        Extract compliance relationships between a contract and relevant laws
        
        Args:
            contract_text: Text of the contract
            contract_id: Contract identifier
            relevant_laws: List of relevant law identifiers
        
        Returns:
            List of compliance triplets
        """
        logger.info(f"Analyzing compliance for contract: {contract_id}")
        
        compliance_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert UAE legal compliance analyst.

Analyze if the given contract complies with or violates the specified laws.
Extract triplets showing the compliance relationships.

Use these predicates only:
- COMPLIES_WITH: Contract follows the law
- VIOLATES: Contract breaks the law
- REQUIRES_REVIEW: Unclear, needs human review

{format_instructions}"""),
            ("user", """Contract ID: {contract_id}

Contract Text:
{contract_text}

Relevant Laws: {relevant_laws}

Analyze compliance and extract triplets.""")
        ])
        
        try:
            formatted_prompt = compliance_prompt.format_messages(
                format_instructions=self.parser.get_format_instructions(),
                contract_id=contract_id,
                contract_text=contract_text[:6000],
                relevant_laws=", ".join(relevant_laws)
            )
            
            response = self.llm.invoke(formatted_prompt)
            result = self.parser.parse(response.content)
            triplets = result.triplets
            
            for triplet in triplets:
                triplet.source_document = contract_id
            
            logger.info(f"Extracted {len(triplets)} compliance relationships")
            
            return triplets
        
        except Exception as e:
            logger.error(f"Failed to extract compliance relationships: {e}")
            return []
