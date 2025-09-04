#!/usr/bin/env python3
"""
Test script to validate optimized system prompts for the 4-model architecture.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.llm import LLMManager
from config import settings

def test_model_initialization():
    """Test that all models initialize correctly."""
    print("🔄 Testing model initialization...")
    try:
        llm_manager = LLMManager()
        model_info = llm_manager.get_model_info()
        
        print("✅ Models initialized successfully:")
        for model_key, info in model_info.items():
            if isinstance(info, dict) and 'name' in info:
                print(f"   • {model_key}: {info['name']} ({info['purpose']})")
        
        return llm_manager
    except Exception as e:
        print(f"❌ Model initialization failed: {e}")
        return None

def test_task_coordination():
    """Test Model 1 task coordination with various query types."""
    print("\n🔄 Testing task coordination (Model 1)...")
    
    test_queries = [
        "What are the current maritime safety regulations for oil tankers?",
        "Recent oil spill incidents in the Gulf of Mexico",
        "SOLAS convention requirements for emergency equipment",
        "Latest offshore drilling technology developments 2024",
        "Environmental impact assessment procedures for maritime operations"
    ]
    
    available_tools = ["vector_retrieval", "web_search"]
    
    llm_manager = LLMManager()
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n   Test {i}: {query[:50]}...")
        try:
            result = llm_manager._coordinate_tasks(query, available_tools)
            print(f"   ✅ Vector: {result['use_vector_search']}, Web: {result['use_web_search']}")
            print(f"      Complexity: {result['query_complexity']}, Reasoning: {result['reasoning'][:50]}...")
        except Exception as e:
            print(f"   ❌ Failed: {e}")

def test_vector_query_generation():
    """Test Model T1 vector query generation."""
    print("\n🔄 Testing vector query generation (Model T1)...")
    
    test_cases = [
        ("ship collision regulations", {"query_complexity": "medium", "vector_results_count": 5}),
        ("oil spill response procedures", {"query_complexity": "complex", "vector_results_count": 7}),
        ("maritime safety equipment", {"query_complexity": "simple", "vector_results_count": 3})
    ]
    
    llm_manager = LLMManager()
    
    for i, (query, analysis) in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {query}")
        try:
            queries = llm_manager._generate_vector_queries_with_t1(query, analysis)
            print(f"   ✅ Generated {len(queries)} queries:")
            for j, q in enumerate(queries, 1):
                print(f"      {j}. {q[:80]}...")
        except Exception as e:
            print(f"   ❌ Failed: {e}")

def test_web_query_generation():
    """Test Model T2 web query generation."""
    print("\n🔄 Testing web query generation (Model T2)...")
    
    test_cases = [
        ("recent maritime accidents", {"query_complexity": "medium", "web_results_count": 3}),
        ("oil market trends 2024", {"query_complexity": "simple", "web_results_count": 3}),
        ("environmental regulations updates", {"query_complexity": "complex", "web_results_count": 5})
    ]
    
    llm_manager = LLMManager()
    
    for i, (query, analysis) in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {query}")
        try:
            queries = llm_manager._generate_web_queries_with_t2(query, analysis)
            print(f"   ✅ Generated {len(queries)} queries:")
            for j, q in enumerate(queries, 1):
                print(f"      {j}. {q[:80]}...")
        except Exception as e:
            print(f"   ❌ Failed: {e}")

def test_structured_parsing():
    """Test structured text parsing functions."""
    print("\n🔄 Testing structured text parsing...")
    
    # Test coordination response parsing
    coordination_response = """USE_VECTOR_SEARCH: yes
USE_WEB_SEARCH: no
VECTOR_RESULTS_COUNT: 5
WEB_RESULTS_COUNT: 3
QUERY_COMPLEXITY: medium
REASONING: Query focuses on stored regulations and documents"""
    
    llm_manager = LLMManager()
    
    print("   Testing coordination parsing...")
    try:
        result = llm_manager._parse_structured_coordination_response(coordination_response)
        print(f"   ✅ Parsed coordination: {result}")
    except Exception as e:
        print(f"   ❌ Coordination parsing failed: {e}")
    
    # Test query response parsing
    query_response = """QUERY1: maritime vessel safety regulations IMO SOLAS
QUERY2: ship collision prevention international rules
QUERY3: vessel traffic management systems coastal waters"""
    
    print("   Testing query parsing...")
    try:
        queries = llm_manager._parse_structured_queries_response(query_response, "QUERY")
        print(f"   ✅ Parsed queries: {queries}")
    except Exception as e:
        print(f"   ❌ Query parsing failed: {e}")

def test_fallback_mechanisms():
    """Test fallback mechanisms when parsing fails."""
    print("\n🔄 Testing fallback mechanisms...")
    
    llm_manager = LLMManager()
    
    # Test fallback task coordination
    print("   Testing fallback task coordination...")
    try:
        result = llm_manager._fallback_task_coordination("oil spill regulations", ["vector_retrieval", "web_search"])
        print(f"   ✅ Fallback coordination: {result}")
    except Exception as e:
        print(f"   ❌ Fallback coordination failed: {e}")
    
    # Test fallback query generation
    print("   Testing fallback query generation...")
    try:
        vector_queries = llm_manager._generate_vector_queries("maritime safety")
        web_queries = llm_manager._generate_web_queries("oil prices")
        print(f"   ✅ Fallback vector queries: {vector_queries}")
        print(f"   ✅ Fallback web queries: {web_queries}")
    except Exception as e:
        print(f"   ❌ Fallback query generation failed: {e}")

def main():
    """Run all tests."""
    print("🚀 Testing Optimized 4-Model Architecture")
    print("=" * 50)
    
    # Test 1: Model initialization
    llm_manager = test_model_initialization()
    if not llm_manager:
        print("❌ Cannot proceed with tests - model initialization failed")
        return
    
    # Test 2: Task coordination
    test_task_coordination()
    
    # Test 3: Vector query generation
    test_vector_query_generation()
    
    # Test 4: Web query generation
    test_web_query_generation()
    
    # Test 5: Structured parsing
    test_structured_parsing()
    
    # Test 6: Fallback mechanisms
    test_fallback_mechanisms()
    
    print("\n" + "=" * 50)
    print("🎉 Testing completed! Check results above for any issues.")
    print("\nOptimized Prompt Features:")
    print("✅ Enhanced Model 1: Better decision framework and clearer format requirements")
    print("✅ Enhanced Model T1: Domain-specific terminology and regulatory focus")
    print("✅ Enhanced Model T2: Current information targeting and SEO optimization")
    print("✅ Enhanced Model 2: Professional synthesis with structured framework")
    print("✅ Robust parsing: Structured text format with comprehensive fallbacks")

if __name__ == "__main__":
    main()
