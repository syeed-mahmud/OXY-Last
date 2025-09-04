"""
Test script for the enhanced 4-model architecture
"""
import asyncio
import json
from typing import Dict, Any

from core.llm import LLMManager
from core.tool_manager import ToolManager
from utils.logger import log


def test_4model_architecture():
    """Test the enhanced 4-model architecture with specialized models."""
    
    print("🚀 Testing Enhanced 4-Model Architecture")
    print("=" * 50)
    
    # Initialize managers
    llm_manager = LLMManager()
    tool_manager = ToolManager()
    
    # Show model configuration
    model_info = llm_manager.get_model_info()
    print("\n📊 Model Configuration:")
    for model_name, info in model_info.items():
        if model_name not in ["api_key_configured", "base_url", "architecture"]:
            print(f"  {model_name.upper()}: {info['name']}")
            print(f"    Purpose: {info['purpose']}")
            print(f"    Temperature: {info['temperature']}")
    
    print(f"\n🏗️ Architecture: {model_info.get('architecture', 'Enhanced System')}")
    
    # Test queries
    test_queries = [
        {
            "query": "What are the latest maritime safety regulations for oil tankers?",
            "description": "Mixed query requiring both vector DB and web search"
        },
        {
            "query": "Tell me about MARPOL Convention environmental compliance",
            "description": "Document-focused query for vector DB"
        },
        {
            "query": "Recent oil spill incidents and response measures in 2024",
            "description": "Current events query for web search"
        },
        {
            "query": "Offshore drilling safety protocols and environmental impact",
            "description": "Complex query requiring comprehensive search"
        }
    ]
    
    available_tools = tool_manager.get_available_tools()
    
    for i, test_case in enumerate(test_queries, 1):
        print(f"\n🧪 Test Case {i}: {test_case['description']}")
        print(f"Query: \"{test_case['query']}\"")
        print("-" * 40)
        
        try:
            # Step 1: Analyze and coordinate
            tool_calls = llm_manager.analyze_user_prompt(
                test_case['query'], 
                available_tools
            )
            
            print(f"📋 Generated {len(tool_calls)} tool calls:")
            
            # Group by tool type for better display
            vector_calls = [call for call in tool_calls if call['tool_name'] == 'vector_retrieval']
            web_calls = [call for call in tool_calls if call['tool_name'] == 'web_search']
            
            if vector_calls:
                print("  🔍 Vector Database Queries (T1):")
                for j, call in enumerate(vector_calls, 1):
                    query = call['parameters']['query']
                    top_k = call['parameters']['top_k']
                    print(f"    {j}. \"{query}\" (top_k={top_k})")
            
            if web_calls:
                print("  🌐 Web Search Queries (T2):")
                for j, call in enumerate(web_calls, 1):
                    query = call['parameters']['query']
                    max_results = call['parameters']['max_results']
                    print(f"    {j}. \"{query}\" (max_results={max_results})")
            
            # Step 2: Execute tools (simulation)
            print("\n  ⚡ Tool Execution (Simulated):")
            tool_results = []
            
            for call in tool_calls:
                tool_name = call['tool_name']
                parameters = call['parameters']
                
                # Simulate tool execution
                if tool_name == 'vector_retrieval':
                    tool_results.append({
                        "tool": tool_name,
                        "query": parameters['query'],
                        "results": [
                            {
                                "document": f"Sample document content for query: {parameters['query']}",
                                "metadata": {"source": "Sample_Document.pdf", "score": 0.85}
                            }
                        ] * min(parameters['top_k'], 3)  # Simulate results
                    })
                elif tool_name == 'web_search':
                    tool_results.append({
                        "tool": tool_name,
                        "query": parameters['query'],
                        "results": [
                            {
                                "title": f"Sample web result for: {parameters['query']}",
                                "content": f"Current information about {parameters['query']}",
                                "url": "https://example.com"
                            }
                        ] * min(parameters['max_results'], 2)  # Simulate results
                    })
            
            print(f"    ✅ Executed {len(tool_results)} tool calls successfully")
            
            # Step 3: Generate final response
            print("\n  🎯 Response Generation (Model 2):")
            final_response = llm_manager.generate_final_response(
                test_case['query'],
                tool_results
            )
            
            print(f"    📝 Response length: {len(final_response.get('response', ''))} characters")
            print(f"    📚 Sources found: {len(final_response.get('sources', []))}")
            print(f"    🛠️ Tools used: {final_response.get('tools_used', [])}")
            
            # Show first 200 characters of response
            response_preview = final_response.get('response', '')[:200]
            if len(final_response.get('response', '')) > 200:
                response_preview += "..."
            print(f"    💬 Response preview: \"{response_preview}\"")
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            log.error(f"Test case {i} failed: {e}")
    
    print(f"\n✅ 4-Model Architecture Test Complete!")
    print("\n🔍 Architecture Benefits:")
    print("  • Model 1: Intelligent task coordination")
    print("  • Model T1: Domain-specific vector query optimization")
    print("  • Model T2: Current web search query optimization")
    print("  • Model 2: Enhanced response synthesis")
    print("  • Parallel processing of T1 and T2")
    print("  • Specialized domain knowledge integration")


if __name__ == "__main__":
    test_4model_architecture()
