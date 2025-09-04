#!/usr/bin/env python3
"""
Startup script for the OxyChat RAG System FastAPI server
"""
import os
import sys
import uvicorn
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import settings, create_directories
from utils.logger import log


def main():
    """Start the FastAPI server with proper initialization."""
    try:
        # Create necessary directories
        create_directories()
        
        # Check if vector store exists
        vector_db_path = settings.VECTOR_DB_DIR / "faiss_index"
        if not vector_db_path.exists():
            log.warning("Vector store not found. Consider ingesting documents first:")
            log.warning("python main.py --ingest /path/to/your/documents")
        
        # Start the server
        log.info(f"Starting OxyChat RAG System server on {settings.SERVER_HOST}:{settings.SERVER_PORT}")
        log.info("API documentation available at: http://localhost:8000/docs")
        log.info("Health check available at: http://localhost:8000/health")
        
        uvicorn.run(
            "server:app",
            host=settings.SERVER_HOST,
            port=settings.SERVER_PORT,
            reload=True,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        log.info("Server stopped by user")
    except Exception as e:
        log.error(f"Failed to start server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 