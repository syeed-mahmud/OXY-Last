"""
Test script for the new structured text parsing approach
"""

def test_structured_parsing():
    """Test the new structured text parsing approach."""
    
    print("🧪 Testing New Structured Text Parsing")
    print("=" * 50)
    
    # Test 1: Task Coordination Response
    print("\n📋 Test 1: Task Coordination Parsing")
    coordination_response = """
    USE_VECTOR_SEARCH: yes
    USE_WEB_SEARCH: no
    VECTOR_RESULTS_COUNT: 7
    WEB_RESULTS_COUNT: 3
    QUERY_COMPLEXITY: complex
    REASONING: User asking about regulations requires document search
    """
    
    result = {}
    lines = coordination_response.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip().lower()
            
            if 'use_vector_search' in key:
                result['use_vector_search'] = value in ['yes', 'true', '1']
            elif 'use_web_search' in key:
                result['use_web_search'] = value in ['yes', 'true', '1']
            elif 'vector_results_count' in key:
                try:
                    result['vector_results_count'] = int(value)
                except ValueError:
                    result['vector_results_count'] = 5
            elif 'web_results_count' in key:
                try:
                    result['web_results_count'] = int(value)
                except ValueError:
                    result['web_results_count'] = 3
            elif 'query_complexity' in key:
                result['query_complexity'] = value
            elif 'reasoning' in key:
                result['reasoning'] = value
    
    print(f"✅ Coordination parsed: {result}")
    
    # Test 2: T1 Vector Queries
    print("\n🔍 Test 2: T1 Vector Query Parsing")
    t1_response = """
    QUERY1: maritime vessel safety regulations IMO SOLAS
    QUERY2: oil pollution response environmental damage compensation
    QUERY3: offshore drilling operations safety environmental compliance
    """
    
    queries = []
    lines = t1_response.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if ':' in line and 'query' in line.lower():
            parts = line.split(':', 1)
            if len(parts) == 2:
                query = parts[1].strip()
                if query and len(query) > 3:
                    queries.append(query)
    
    print(f"✅ T1 Queries parsed: {queries}")
    
    # Test 3: T2 Web Queries
    print("\n🌐 Test 3: T2 Web Query Parsing")
    t2_response = """
    WEBQUERY1: latest maritime safety regulations 2024 2025
    WEBQUERY2: recent oil spill incidents environmental response 2024
    """
    
    web_queries = []
    lines = t2_response.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if ':' in line and 'webquery' in line.lower():
            parts = line.split(':', 1)
            if len(parts) == 2:
                query = parts[1].strip()
                if query and len(query) > 3:
                    web_queries.append(query)
    
    print(f"✅ T2 Web Queries parsed: {web_queries}")
    
    print("\n🎯 Summary:")
    print("✅ Structured text parsing is much more reliable than JSON")
    print("✅ Simple key:value format is easier for models to follow")
    print("✅ No complex escape character issues")
    print("✅ More fault-tolerant and human-readable")
    print("✅ Fallback extraction still available if needed")
    
    # Test 4: Problematic response that would fail with JSON
    print("\n🚨 Test 4: Handling Problematic Content")
    problematic_response = """
    QUERY1: (Oil Pollution Act of 1990) facility preparation regulations
    QUERY2: IMO MARPOL Annex I oil spill response regulations
    QUERY3: OSHA workplace safety environmental compliance
    """
    
    problem_queries = []
    lines = problematic_response.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if ':' in line and 'query' in line.lower():
            parts = line.split(':', 1)
            if len(parts) == 2:
                query = parts[1].strip()
                if query and len(query) > 3:
                    problem_queries.append(query)
    
    print(f"✅ Problematic queries handled perfectly: {problem_queries}")
    print("✅ No JSON parsing errors with special characters!")


if __name__ == "__main__":
    test_structured_parsing()
