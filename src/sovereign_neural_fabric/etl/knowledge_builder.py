"""
Knowledge Graph Builder using Neo4j and neo4j-graphrag
Phase 1: THE REASONER - Graph Construction
"""

from typing import List, Optional, Dict, Any
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import GRAPH_RELATIONSHIP_TYPES
from sovereign_neural_fabric.core.errors import KnowledgeGraphError
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import LegalDocument, LegalTriplet

logger = get_logger(__name__)


class KnowledgeGraphBuilder:
    """
    Build and manage the UAE Legal Knowledge Graph in Neo4j
    
    Graph Schema:
        - Nodes: LegalDocument, LegalEntity, Requirement, Article
        - Relationships: REFERENCES, AMENDS, VIOLATES, COMPLIES_WITH, etc.
    """
    
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        self.database = settings.neo4j_database
        
        logger.info(f"Initialized Knowledge Graph Builder (database={self.database})")
        
        # Initialize schema
        self._create_indexes()
    
    def close(self):
        """Close the Neo4j driver connection"""
        if self.driver:
            self.driver.close()
            logger.info("Knowledge Graph connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def _create_indexes(self):
        """Create indexes for better query performance"""
        indexes = [
            "CREATE INDEX legal_doc_id IF NOT EXISTS FOR (d:LegalDocument) ON (d.document_id)",
            "CREATE INDEX legal_entity_name IF NOT EXISTS FOR (e:LegalEntity) ON (e.name)",
            "CREATE INDEX article_id IF NOT EXISTS FOR (a:Article) ON (a.article_id)",
        ]
        
        with self.driver.session(database=self.database) as session:
            for index_query in indexes:
                try:
                    session.run(index_query)
                    logger.debug(f"Created index: {index_query}")
                except Neo4jError as e:
                    logger.warning(f"Index creation warning: {e}")
    
    def add_document(self, document: LegalDocument) -> bool:
        """
        Add a legal document to the knowledge graph
        
        Args:
            document: Legal document to add
        
        Returns:
            True if successful
        """
        query = """
        MERGE (d:LegalDocument {document_id: $document_id})
        SET d.title = $title,
            d.document_type = $document_type,
            d.issue_date = datetime($issue_date),
            d.authority = $authority,
            d.content = $content,
            d.url = $url,
            d.created_at = datetime(),
            d.metadata = $metadata
        RETURN d.document_id AS id
        """
        
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(
                    query,
                    document_id=document.document_id,
                    title=document.title,
                    document_type=document.document_type,
                    issue_date=document.issue_date.isoformat(),
                    authority=document.authority,
                    content=document.content,
                    url=document.url,
                    metadata=document.metadata
                )
                
                record = result.single()
                if record:
                    logger.info(f"Added document to graph: {record['id']}")
                    audit_log(
                        user="SYSTEM",
                        action="ADD_DOCUMENT_TO_GRAPH",
                        details=f"Added {document.document_id} to knowledge graph"
                    )
                    return True
                return False
        
        except Neo4jError as e:
            logger.error(f"Failed to add document to graph: {e}")
            raise KnowledgeGraphError(f"Failed to add document: {e}")
    
    def add_triplet(self, triplet: LegalTriplet) -> bool:
        """
        Add a triplet to the knowledge graph
        
        Args:
            triplet: Legal triplet to add
        
        Returns:
            True if successful
        """
        # Validate relationship type
        if triplet.predicate not in GRAPH_RELATIONSHIP_TYPES:
            logger.warning(f"Unknown relationship type: {triplet.predicate}")
        
        query = f"""
        MERGE (s:LegalEntity {{name: $subject}})
        MERGE (o:LegalEntity {{name: $object}})
        MERGE (s)-[r:{triplet.predicate}]->(o)
        SET r.source_document = $source_document,
            r.confidence = $confidence,
            r.created_at = datetime(),
            r.metadata = $metadata
        RETURN id(r) AS relationship_id
        """
        
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(
                    query,
                    subject=triplet.subject,
                    object=triplet.object,
                    source_document=triplet.source_document,
                    confidence=triplet.confidence,
                    metadata=triplet.metadata
                )
                
                record = result.single()
                if record:
                    logger.debug(
                        f"Added triplet: ({triplet.subject})-[{triplet.predicate}]->({triplet.object})"
                    )
                    return True
                return False
        
        except Neo4jError as e:
            logger.error(f"Failed to add triplet: {e}")
            raise KnowledgeGraphError(f"Failed to add triplet: {e}")
    
    def add_batch(
        self,
        documents: List[LegalDocument],
        triplets: List[LegalTriplet]
    ) -> Dict[str, int]:
        """
        Add multiple documents and triplets in batch
        
        Args:
            documents: List of documents
            triplets: List of triplets
        
        Returns:
            Dictionary with counts of added items
        """
        logger.info(f"Adding batch: {len(documents)} documents, {len(triplets)} triplets")
        
        doc_count = 0
        triplet_count = 0
        
        # Add documents
        for document in documents:
            if self.add_document(document):
                doc_count += 1
        
        # Add triplets
        for triplet in triplets:
            if self.add_triplet(triplet):
                triplet_count += 1
        
        result = {
            "documents": doc_count,
            "triplets": triplet_count
        }
        
        logger.info(f"Batch complete: {result}")
        audit_log(
            user="SYSTEM",
            action="ADD_BATCH_TO_GRAPH",
            details=f"Added {doc_count} documents and {triplet_count} triplets"
        )
        
        return result
    
    def multi_hop_query(
        self,
        start_entity: str,
        target_entity: str,
        max_hops: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Perform multi-hop reasoning query
        
        Args:
            start_entity: Starting entity name
            target_entity: Target entity name
            max_hops: Maximum number of hops
        
        Returns:
            List of paths from start to target
        """
        query = """
        MATCH path = (start:LegalEntity {name: $start})-[*1..$max_hops]-(end:LegalEntity {name: $target})
        RETURN path,
               [rel in relationships(path) | type(rel)] AS relationship_types,
               length(path) AS path_length
        ORDER BY path_length ASC
        LIMIT 10
        """
        
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(
                    query,
                    start=start_entity,
                    target=target_entity,
                    max_hops=max_hops
                )
                
                paths = []
                for record in result:
                    paths.append({
                        "path_length": record["path_length"],
                        "relationship_types": record["relationship_types"],
                        "path": record["path"]
                    })
                
                logger.info(f"Multi-hop query found {len(paths)} paths")
                return paths
        
        except Neo4jError as e:
            logger.error(f"Multi-hop query failed: {e}")
            raise KnowledgeGraphError(f"Multi-hop query failed: {e}")
    
    def find_violations(self, contract_id: str) -> List[Dict[str, Any]]:
        """
        Find all violations for a given contract
        
        Args:
            contract_id: Contract identifier
        
        Returns:
            List of violations with evidence
        """
        query = """
        MATCH (contract:LegalEntity {name: $contract_id})-[v:VIOLATES]->(law:LegalEntity)
        RETURN law.name AS violated_law,
               v.source_document AS evidence_source,
               v.confidence AS confidence,
               v.metadata AS details
        ORDER BY v.confidence DESC
        """
        
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(query, contract_id=contract_id)
                
                violations = []
                for record in result:
                    violations.append({
                        "violated_law": record["violated_law"],
                        "evidence_source": record["evidence_source"],
                        "confidence": record["confidence"],
                        "details": record["details"]
                    })
                
                logger.info(f"Found {len(violations)} violations for {contract_id}")
                return violations
        
        except Neo4jError as e:
            logger.error(f"Failed to find violations: {e}")
            raise KnowledgeGraphError(f"Failed to find violations: {e}")
    
    def get_compliance_path(
        self,
        entity: str,
        law: str
    ) -> Optional[str]:
        """
        Get the Cypher query path for compliance audit trail
        
        Args:
            entity: Entity to check
            law: Law to check against
        
        Returns:
            Cypher query string for audit trail
        """
        return f"""
        MATCH path = (e:LegalEntity {{name: '{entity}'}})-[*1..5]-(l:LegalEntity {{name: '{law}'}})
        RETURN path,
               [rel in relationships(path) | type(rel)] AS relationships,
               [rel in relationships(path) | rel.source_document] AS evidence
        """
