"""
Sovereign Neural Fabric (SNF)
==============================

Billion-Dollar Command Center for Dubai Royal Holding Company
Grounded in UAE 2033 (D33) Economic Agenda and 2026 Federal Decree on AI

Architecture:
    - Orchestrator: LangGraph (Board of Directors pattern)
    - Knowledge Store: Neo4j (Graph) + Pinecone (Vector)
    - Deployment: Azure UAE North (Sovereign Residency)

Phases:
    1. THE REASONER: ETL pipeline for UAE Official Gazette
    2. THE ENFORCER: Legal compliance agent with multi-hop reasoning
    3. THE HUD: Executive dashboard with Dubai aesthetics
"""

__version__ = "1.0.0"
__author__ = "SNF Team"

from sovereign_neural_fabric.core.config import Settings
from sovereign_neural_fabric.core.errors import SNFError, LegalComplianceError
from sovereign_neural_fabric.core.logging import get_logger

__all__ = [
    "Settings",
    "SNFError", 
    "LegalComplianceError",
    "get_logger",
]
