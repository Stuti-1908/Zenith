"""Configuration management for Sovereign Neural Fabric"""

from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Sovereign Neural Fabric Configuration
    
    Loads configuration from environment variables and .env file.
    All settings are aligned with UAE 2026 AI Decree and D33 Agenda.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # ==================
    # Application
    # ==================
    app_env: str = Field(default="development", description="Application environment")
    log_level: str = Field(default="INFO", description="Logging level")
    audit_trail_enabled: bool = Field(default=True, description="Enable audit trail")
    
    # ==================
    # OpenAI / LLM
    # ==================
    openai_api_key: str = Field(..., description="OpenAI API key")
    openai_model: str = Field(
        default="gpt-4-turbo-preview",
        description="OpenAI model for legal reasoning"
    )
    openai_embedding_model: str = Field(
        default="text-embedding-3-large",
        description="Embedding model for vector search"
    )
    
    # ==================
    # Neo4j Graph Database
    # ==================
    neo4j_uri: str = Field(default="bolt://localhost:7687", description="Neo4j connection URI")
    neo4j_user: str = Field(default="neo4j", description="Neo4j username")
    neo4j_password: str = Field(..., description="Neo4j password")
    neo4j_database: str = Field(default="uae_legal_graph", description="Neo4j database name")
    
    # ==================
    # Pinecone Vector Store
    # ==================
    pinecone_api_key: str = Field(..., description="Pinecone API key")
    pinecone_environment: str = Field(
        default="us-west1-gcp",
        description="Pinecone environment"
    )
    pinecone_index_name: str = Field(
        default="uae-legal-vectors",
        description="Pinecone index name"
    )
    
    # ==================
    # Azure Cloud (UAE North)
    # ==================
    azure_tenant_id: Optional[str] = Field(default=None, description="Azure tenant ID")
    azure_client_id: Optional[str] = Field(default=None, description="Azure client ID")
    azure_client_secret: Optional[str] = Field(default=None, description="Azure client secret")
    azure_subscription_id: Optional[str] = Field(default=None, description="Azure subscription ID")
    azure_resource_group: str = Field(
        default="snf-uae-north",
        description="Azure resource group"
    )
    azure_keyvault_name: Optional[str] = Field(
        default=None,
        description="Azure Key Vault name"
    )
    
    # ==================
    # UAE Gazette Scraping
    # ==================
    uae_gazette_base_url: str = Field(
        default="https://uaelegislation.gov.ae",
        description="UAE Official Gazette base URL"
    )
    uae_gazette_scrape_interval: int = Field(
        default=86400,
        description="Scrape interval in seconds (default: 24 hours)"
    )
    
    # ==================
    # Legal Compliance
    # ==================
    legal_confidence_threshold: float = Field(
        default=0.95,
        ge=0.0,
        le=1.0,
        description="Minimum confidence score for automated legal decisions"
    )
    human_escalation_enabled: bool = Field(
        default=True,
        description="Enable human escalation for low-confidence decisions"
    )
    
    # ==================
    # Streamlit UI
    # ==================
    streamlit_server_port: int = Field(default=8501, description="Streamlit server port")
    streamlit_server_address: str = Field(
        default="0.0.0.0",
        description="Streamlit server address"
    )
    streamlit_theme: str = Field(default="dark", description="Streamlit theme")
    
    # ==================
    # Kill Switch
    # ==================
    sovereign_kill_switch_enabled: bool = Field(
        default=True,
        description="Enable sovereign kill switch"
    )
    kill_switch_admin_password: str = Field(
        default="",
        description="Kill switch admin password"
    )
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.app_env.lower() == "production"
    
    @property
    def project_root(self) -> Path:
        """Get project root directory"""
        return Path(__file__).parent.parent.parent.parent
    
    @property
    def data_dir(self) -> Path:
        """Get data directory"""
        return self.project_root / "data"
    
    @property
    def logs_dir(self) -> Path:
        """Get logs directory"""
        return self.project_root / "logs"
    
    def __repr__(self) -> str:
        """Safe representation without exposing secrets"""
        return (
            f"Settings(app_env={self.app_env}, "
            f"neo4j_database={self.neo4j_database}, "
            f"legal_confidence_threshold={self.legal_confidence_threshold})"
        )


# Global settings instance
settings = Settings()
