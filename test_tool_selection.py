#!/usr/bin/env python3
"""
Test script to verify tool selection logic works correctly
"""
import json
from core.llm import LLMManager
from config import settings

def test_tool_selection():
    """Test the tool selection logic with different scenarios"""
    
    # Mock available tools
    available_tools = [
        {
            "name": "vector_retrieval",
            "description": "Search and retrieve relevant documents from the vector database"
        },
        {
            "name": "web_search", 
            "description": "Search the web for current information using Google Custom Search"
        }
    ]
    
    # Test scenarios with expected optimized queries
    test_cases = [
        {
            "message": "What are the maritime safety regulations for oil drilling?",
            "expected_tools": ["vector_retrieval"],
            "expected_queries": ["maritime safety", "oil drilling", "regulations"],
            "description": "Complex query - should generate multiple optimized vector searches"
        },
        {
            "message": "What's the latest news on oil prices and market trends?",
            "expected_tools": ["web_search"],
            "expected_queries": ["latest", "oil prices", "2024 2025"],
            "description": "Current information - should generate optimized web searches with dates"
        },
        {
            "message": "Environmental compliance requirements for offshore operations",
            "expected_tools": ["vector_retrieval"],
            "expected_queries": ["environmental compliance", "offshore operations"],
            "description": "Document query - should generate domain-specific searches"
        },
        {
            "message": "How do current safety standards compare with international regulations?",
            "expected_tools": ["vector_retrieval", "web_search"],
            "expected_queries": ["safety standards", "international regulations", "current"],
            "description": "Hybrid query - should use both tools with optimized queries"
        }
    ]
    
    try:
        llm_manager = LLMManager()
        
        print("🧪 Testing Tool Selection Logic\n")
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"Test {i}: {test_case['description']}")
            print(f"Query: '{test_case['message']}'")
            
            # Test with both tools available
            result = llm_manager.analyze_user_prompt(
                test_case["message"], 
                available_tools, 
                []
            )
            
            print(f"Result: {json.dumps(result, indent=2)}")
            
            # Check if expected tools are called
            called_tools = [call["tool_name"] for call in result]
            called_queries = [call["parameters"]["query"] for call in result]
            
            print(f"Expected tools: {test_case['expected_tools']}")
            print(f"Got tools: {called_tools}")
            print(f"Generated queries: {called_queries}")
            
            # Check for expected query optimization keywords
            query_text = " ".join(called_queries).lower()
            found_keywords = [kw for kw in test_case["expected_queries"] if kw.lower() in query_text]
            
            if (set(called_tools).intersection(set(test_case["expected_tools"])) and 
                len(found_keywords) >= len(test_case["expected_queries"]) // 2):
                print("✅ PASS - Expected tools and query optimization detected")
            else:
                print("❌ FAIL - Expected tools or query optimization missing")
                print(f"  Expected keywords: {test_case['expected_queries']}")
                print(f"  Found keywords: {found_keywords}")
            
            print("-" * 50)
        
        # Test with limited tools
        print("\n🔒 Testing with Web Search Disabled")
        vector_only_tools = [t for t in available_tools if t["name"] == "vector_retrieval"]
        
        result = llm_manager.analyze_user_prompt(
            "What's the latest news on oil prices?",  # This would normally trigger web search
            vector_only_tools,
            []
        )
        
        called_tools = [call["tool_name"] for call in result]
        print(f"Available tools: ['vector_retrieval']")
        print(f"Called tools: {called_tools}")
        
        if "web_search" not in called_tools:
            print("✅ PASS - Web search not called when disabled")
        else:
            print("❌ FAIL - Web search called despite being disabled")
            
        # Test query generation methods directly
        print("\n🔍 Testing Query Generation Methods")
        print("-" * 50)
        
        test_queries = [
            "Maritime safety regulations for oil drilling operations",
            "Latest environmental compliance requirements",
            "Current oil market trends and prices"
        ]
        
        for query in test_queries:
            print(f"\nOriginal query: '{query}'")
            
            vector_queries = llm_manager._generate_vector_queries(query)
            web_queries = llm_manager._generate_web_queries(query)
            
            print(f"Vector queries: {vector_queries}")
            print(f"Web queries: {web_queries}")
            
            # Validate that queries are optimized (not just original)
            if len(vector_queries) > 1 or any(len(q.split()) > len(query.split()) for q in vector_queries):
                print("✅ Vector queries optimized")
            else:
                print("❌ Vector queries not optimized")
                
            if any("2024" in q or "2025" in q or "latest" in q.lower() for q in web_queries):
                print("✅ Web queries optimized with current terms")
            else:
                print("❌ Web queries not optimized")
            
    except Exception as e:
        print(f"❌ Error during testing: {e}")

if __name__ == "__main__":
    test_tool_selection()
