"""Constants for Sovereign Neural Fabric System"""

from enum import Enum

# ============================================
# SOVEREIGN NEURAL FABRIC CONSTANTS
# ============================================

# Dubai Aesthetics
DUBAI_GOLD = "#D4AF37"
DUBAI_BLACK = "#0A0A0A"
DUBAI_ACCENT_BLUE = "#1E3A8A"
DUBAI_WHITE = "#FFFFFF"

# Legal Compliance
LEGAL_CONFIDENCE_THRESHOLD = 0.95
MIN_EVIDENCE_SOURCES = 3
MAX_REASONING_HOPS = 5

# UAE Legislation
UAE_2026_AI_DECREE = "Federal Decree-Law No. 47 of 2026 on AI Governance"
UAE_D33_AGENDA = "Dubai Economic Agenda D33"
UAE_LEGAL_DOMAINS = [
    "commercial_law",
    "civil_law",
    "labor_law",
    "ai_governance",
    "data_protection",
    "financial_regulation",
]

# Knowledge Graph
KNOWLEDGE_GRAPH_DATABASE = "uae_legal_graph"
VECTOR_INDEX_DIMENSION = 1536  # OpenAI text-embedding-3-large
GRAPH_RELATIONSHIP_TYPES = [
    "REFERENCES",
    "AMENDS",
    "SUPERSEDES",
    "IMPLEMENTS",
    "VIOLATES",
    "COMPLIES_WITH",
    "REQUIRES",
]

# Agent Roles
class AgentRole(Enum):
    """Board of Directors Agent Roles"""
    LEGAL_ENFORCER = "legal_enforcer"
    WEALTH_OPTIMIZER = "wealth_optimizer"
    RISK_SENTINEL = "risk_sentinel"
    COMPLIANCE_AUDITOR = "compliance_auditor"
    STRATEGIC_ADVISOR = "strategic_advisor"

# Audit Trail
AUDIT_RETENTION_DAYS = 2555  # 7 years
AUDIT_LOG_LEVEL = "INFO"

# Azure Regions
AZURE_UAE_NORTH = "uaenorth"
AZURE_UAE_CENTRAL = "uaecentral"

# Kill Switch
KILL_SWITCH_ACTIVATION_THRESHOLD = 3  # Failed attempts before lockdown
KILL_SWITCH_COOLDOWN_MINUTES = 30

# Real Estate Locations (Dubai)
DUBAI_LANDMARKS = {
    "burj_khalifa": {"lat": 25.1972, "lon": 55.2744},
    "palm_jumeirah": {"lat": 25.1124, "lon": 55.1390},
    "dubai_marina": {"lat": 25.0805, "lon": 55.1410},
    "downtown_dubai": {"lat": 25.1972, "lon": 55.2744},
    "dubai_creek": {"lat": 25.2631, "lon": 55.3303},
    "business_bay": {"lat": 25.1879, "lon": 55.2630},
    "jbr": {"lat": 25.0782, "lon": 55.1341},
    "difc": {"lat": 25.2125, "lon": 55.2813},
}

# Scraping Configuration
UAE_GAZETTE_SCRAPE_DELAY = 2  # seconds between requests
MAX_CONCURRENT_SCRAPES = 3
REQUEST_TIMEOUT = 30  # seconds

# LLM Configuration
DEFAULT_LLM_TEMPERATURE = 0.1  # Low temperature for legal precision
MAX_TOKENS_LEGAL_ANALYSIS = 4096
EMBEDDING_BATCH_SIZE = 100
