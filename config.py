"""
Configuration settings for the RAG-based Intelligent QA System
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Project paths
    PROJECT_ROOT: Path = Path(__file__).parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    MODELS_DIR: Path = PROJECT_ROOT / "models"
    VECTOR_DB_DIR: Path = PROJECT_ROOT / "vector_db"
    
    # Document processing
    SUPPORTED_FORMATS: list = [".pdf", ".docx", ".csv", ".txt"]
    MAX_FILE_SIZE_MB: int = 50
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Embedding model
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Vector database
    VECTOR_DB_TYPE: str = "faiss"  # Options: faiss, weaviate, qdrant
    SIMILARITY_TOP_K: int = 10
    
    # Query optimization settings
    MAX_VECTOR_QUERIES: int = 3  # Maximum number of vector queries to generate
    MAX_WEB_QUERIES: int = 2     # Maximum number of web queries to generate
    ENABLE_QUERY_OPTIMIZATION: bool = True  # Enable/disable query optimization
    
    # LLM settings
    LLM_MODEL: Optional[str] = None  # Will be set based on available models
    MAX_TOKENS: int = 2048
    TEMPERATURE: float = 0.1
    
    # OpenRouter settings
    OPENROUTER_API_KEY: str
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL_1: str  # For analyzing prompts and task coordination
    OPENROUTER_MODEL_T1: str  # Specialized for vector database search tasks
    OPENROUTER_MODEL_T2: str  # Specialized for web search tasks
    OPENROUTER_MODEL_2: str  # For final response synthesis
    OPENROUTER_SITE_URL: str
    OPENROUTER_SITE_NAME: str
    
    # Web search settings
    GOOGLE_API_KEY: str
    GOOGLE_CX: str
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Path = PROJECT_ROOT / "logs" / "rag_system.log"
    
    # Safety and compliance
    ENABLE_HUMAN_REVIEW: bool = True
    SAFETY_THRESHOLD: float = 0.8
    
    # Server settings
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Create necessary directories
def create_directories():
    """Create necessary directories for the application."""
    directories = [
        settings.DATA_DIR,
        settings.MODELS_DIR,
        settings.VECTOR_DB_DIR,
        settings.LOG_FILE.parent
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    create_directories() 