#!/usr/bin/env python3
"""
Test script to verify all component connections in the OxyChat RAG System
"""
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import settings, create_directories
from core.llm_manager import LLMManager
from core.tool_manager import ToolManager
from core.rag_pipeline import RAGPipeline
from core.embedding_manager import EmbeddingManager
from core.document_loader import DocumentLoader
from utils.web_search import GoogleSearch
from utils.logger import log


def test_llm_manager():
    """Test LLM manager initialization and basic functionality."""
    print("\n=== Testing LLM Manager ===")
    try:
        llm_manager = LLMManager()
        print("✓ LLM Manager initialized successfully")
        
        # Test model info
        model_info = llm_manager.get_model_info()
        print(f"✓ Model info retrieved: {len(model_info)} models configured")
        
        # Test basic prompt analysis
        test_message = "What is the latest news about AI?"
        available_tools = [
            {"name": "vector_retrieval", "description": "Search documents"},
            {"name": "web_search", "description": "Search the web"}
        ]
        tool_calls = llm_manager.analyze_user_prompt(test_message, available_tools)
        print(f"✓ Tool analysis completed: {len(tool_calls)} tools selected")
        
        return True
    except Exception as e:
        print(f"✗ LLM Manager test failed: {e}")
        return False


def test_embedding_manager():
    """Test embedding manager initialization and basic functionality."""
    print("\n=== Testing Embedding Manager ===")
    try:
        embedding_manager = EmbeddingManager()
        print("✓ Embedding Manager initialized successfully")
        
        # Test model info
        model_info = embedding_manager.get_model_info()
        print(f"✓ Model info: {model_info['model_name']}, dimension: {model_info['embedding_dimension']}")
        
        # Test basic encoding
        test_texts = ["Hello world", "Test document"]
        embeddings = embedding_manager.encode_texts(test_texts)
        print(f"✓ Text encoding completed: {embeddings.shape}")
        
        return True
    except Exception as e:
        print(f"✗ Embedding Manager test failed: {e}")
        return False


def test_document_loader():
    """Test document loader initialization."""
    print("\n=== Testing Document Loader ===")
    try:
        document_loader = DocumentLoader()
        print("✓ Document Loader initialized successfully")
        
        # Test supported formats
        print(f"✓ Supported formats: {settings.SUPPORTED_FORMATS}")
        
        return True
    except Exception as e:
        print(f"✗ Document Loader test failed: {e}")
        return False


def test_rag_pipeline():
    """Test RAG pipeline initialization."""
    print("\n=== Testing RAG Pipeline ===")
    try:
        rag_pipeline = RAGPipeline()
        print("✓ RAG Pipeline initialized successfully")
        
        # Test system stats
        stats = rag_pipeline.get_system_stats()
        print(f"✓ System stats retrieved: {len(stats)} components")
        
        return True
    except Exception as e:
        print(f"✗ RAG Pipeline test failed: {e}")
        return False


def test_tool_manager():
    """Test tool manager initialization and basic functionality."""
    print("\n=== Testing Tool Manager ===")
    try:
        tool_manager = ToolManager()
        print("✓ Tool Manager initialized successfully")
        
        # Test available tools
        tools = tool_manager.get_available_tools()
        print(f"✓ Available tools: {len(tools)} tools")
        
        # Test tool status
        status = tool_manager.get_tool_status()
        print(f"✓ Tool status: {status}")
        
        return True
    except Exception as e:
        print(f"✗ Tool Manager test failed: {e}")
        return False


def test_web_search():
    """Test web search initialization and configuration."""
    print("\n=== Testing Web Search ===")
    try:
        web_search = GoogleSearch()
        print("✓ Web Search initialized successfully")
        
        # Test configuration
        config_status = web_search.get_config_status()
        print(f"✓ Configuration status: {config_status}")
        
        if web_search.is_configured():
            print("✓ Web search is properly configured")
        else:
            print("⚠ Web search not configured (this is expected if no API keys are set)")
        
        return True
    except Exception as e:
        print(f"✗ Web Search test failed: {e}")
        return False


def test_server_components():
    """Test server component integration."""
    print("\n=== Testing Server Components ===")
    try:
        # Test that all components can be imported and initialized
        from server import app, tool_manager, llm_manager
        
        print("✓ Server components imported successfully")
        
        # Note: We can't fully test the FastAPI app without running it
        # but we can verify the imports work
        print("✓ FastAPI app structure verified")
        
        return True
    except Exception as e:
        print(f"✗ Server components test failed: {e}")
        return False


def main():
    """Run all connection tests."""
    print("OxyChat RAG System - Component Connection Test")
    print("=" * 50)
    
    # Create necessary directories
    create_directories()
    
    # Run all tests
    tests = [
        test_llm_manager,
        test_embedding_manager,
        test_document_loader,
        test_rag_pipeline,
        test_tool_manager,
        test_web_search,
        test_server_components
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total} tests")
    
    if passed == total:
        print("✓ All components are properly connected!")
        print("✓ The system is ready to run.")
    else:
        print("⚠ Some components have issues. Check the logs above.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 