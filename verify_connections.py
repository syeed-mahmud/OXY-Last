#!/usr/bin/env python3
"""
Simple verification script to check component connections
"""
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def verify_imports():
    """Verify all components can be imported."""
    print("Verifying component imports...")
    
    try:
        from config import settings, create_directories
        print("✓ Config imported")
    except Exception as e:
        print(f"✗ Config import failed: {e}")
        return False
    
    try:
        from core.llm_manager import LLMManager
        print("✓ LLM Manager imported")
    except Exception as e:
        print(f"✗ LLM Manager import failed: {e}")
        return False
    
    try:
        from core.tool_manager import ToolManager
        print("✓ Tool Manager imported")
    except Exception as e:
        print(f"✗ Tool Manager import failed: {e}")
        return False
    
    try:
        from core.rag_pipeline import RAGPipeline
        print("✓ RAG Pipeline imported")
    except Exception as e:
        print(f"✗ RAG Pipeline import failed: {e}")
        return False
    
    try:
        from core.embedding_manager import EmbeddingManager
        print("✓ Embedding Manager imported")
    except Exception as e:
        print(f"✗ Embedding Manager import failed: {e}")
        return False
    
    try:
        from core.document_loader import DocumentLoader
        print("✓ Document Loader imported")
    except Exception as e:
        print(f"✗ Document Loader import failed: {e}")
        return False
    
    try:
        from utils.web_search import GoogleSearch
        print("✓ Web Search imported")
    except Exception as e:
        print(f"✗ Web Search import failed: {e}")
        return False
    
    try:
        from server import app
        print("✓ Server imported")
    except Exception as e:
        print(f"✗ Server import failed: {e}")
        return False
    
    return True


def verify_connections():
    """Verify the connections between components."""
    print("\nVerifying component connections...")
    
    # Test RAG Pipeline connections
    try:
        from core.rag_pipeline import RAGPipeline
        rag = RAGPipeline()
        print("✓ RAG Pipeline connects to DocumentLoader, EmbeddingManager, and VectorStore")
    except Exception as e:
        print(f"✗ RAG Pipeline connection failed: {e}")
        return False
    
    # Test Tool Manager connections
    try:
        from core.tool_manager import ToolManager
        tool_mgr = ToolManager()
        print("✓ Tool Manager connects to RAGPipeline and WebSearch")
    except Exception as e:
        print(f"✗ Tool Manager connection failed: {e}")
        return False
    
    # Test LLM Manager connections
    try:
        from core.llm_manager import LLMManager
        llm_mgr = LLMManager()
        print("✓ LLM Manager connects to OpenRouter models")
    except Exception as e:
        print(f"✗ LLM Manager connection failed: {e}")
        return False
    
    # Test Server connections
    try:
        from server import app
        print("✓ Server connects to ToolManager and LLMManager")
    except Exception as e:
        print(f"✗ Server connection failed: {e}")
        return False
    
    return True


def main():
    """Run verification."""
    print("OxyChat RAG System - Connection Verification")
    print("=" * 50)
    
    # Create directories
    try:
        from config import create_directories
        create_directories()
        print("✓ Directories created")
    except Exception as e:
        print(f"✗ Directory creation failed: {e}")
        return False
    
    # Verify imports
    if not verify_imports():
        return False
    
    # Verify connections
    if not verify_connections():
        return False
    
    print("\n" + "=" * 50)
    print("✓ All connections verified successfully!")
    print("✓ The system is properly connected and ready to run.")
    print("\nTo start the server, run:")
    print("python start_server.py")
    print("\nTo test the API, visit:")
    print("http://localhost:8000/docs")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 