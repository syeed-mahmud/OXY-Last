"""
Test script to verify the T1 query parsing fix
"""
import json
import re


def _extract_queries_from_response(response_str: str) -> list:
    """
    Test the query extraction method with the problematic T1 response.
    """
    try:
        queries = []
        
        # Look for content between square brackets
        if '[' in response_str and ']' in response_str:
            start = response_str.find('[')
            end = response_str.rfind(']') + 1
            array_content = response_str[start+1:end-1]
            
            # Split by quotes and commas to extract individual queries
            # Find all strings within quotes
            pattern = r'"([^"]*)"'
            matches = re.findall(pattern, array_content)
            
            if matches:
                # Clean up the queries and remove any remaining escape characters
                for match in matches:
                    cleaned_query = match.replace('\\"', '"').replace('\\\\', '\\').strip()
                    if cleaned_query and len(cleaned_query) > 5:  # Basic validation
                        queries.append(cleaned_query)
            
            # If regex didn't work, try manual splitting
            if not queries:
                # Split by comma and clean up
                parts = array_content.split('",')
                for part in parts:
                    cleaned = part.strip().strip('"').strip("'")
                    if cleaned and len(cleaned) > 5:
                        queries.append(cleaned)
        
        print(f"Extracted {len(queries)} queries: {queries}")
        return queries[:3]  # Limit to 3 queries
        
    except Exception as e:
        print(f"Error extracting queries manually: {e}")
        return []


def test_t1_parsing():
    """Test the T1 response parsing with the actual problematic response."""
    
    print("🧪 Testing T1 Query Parsing Fix")
    print("=" * 50)
    
    # The actual problematic response from the error log
    problematic_response = '''["(Oil Pollution Act of 1990) facility preparation regulations" AND ("Clean Water Act" OR "Marine Protection Research Act") AND ("pollution prevention" OR "response plan")", "(IMO MARPOL Annex I) oil spill response" AND ("USCG regulations" OR "Coast Guard protocols") AND ("facility design" OR "emergency preparedness")", "(OSHA regulations) workplace safety" AND ("Environmental Protection Agency" OR "EPA guidelines") AND ("operational procedures" OR "response planning")"]'''
    
    print("Original problematic response:")
    print(problematic_response)
    print()
    
    # Test 1: Try standard JSON parsing (this should fail)
    print("Test 1: Standard JSON parsing")
    try:
        queries = json.loads(problematic_response)
        print(f"✅ Standard JSON parsing worked: {len(queries)} queries")
        for i, query in enumerate(queries, 1):
            print(f"  {i}. {query}")
    except json.JSONDecodeError as e:
        print(f"❌ Standard JSON parsing failed: {e}")
    
    print()
    
    # Test 2: Use our manual extraction method
    print("Test 2: Manual extraction method")
    extracted_queries = _extract_queries_from_response(problematic_response)
    
    if extracted_queries:
        print(f"✅ Manual extraction worked: {len(extracted_queries)} queries")
        for i, query in enumerate(extracted_queries, 1):
            print(f"  {i}. {query}")
    else:
        print("❌ Manual extraction failed")
    
    print()
    
    # Test 3: Test with a simple valid JSON array
    print("Test 3: Valid JSON array")
    valid_response = '["maritime safety regulations IMO SOLAS", "oil pollution response environmental compliance", "offshore drilling safety protocols"]'
    
    try:
        queries = json.loads(valid_response)
        print(f"✅ Valid JSON parsing worked: {len(queries)} queries")
        for i, query in enumerate(queries, 1):
            print(f"  {i}. {query}")
    except json.JSONDecodeError as e:
        print(f"❌ Valid JSON parsing failed: {e}")
    
    print("\n🎯 Summary:")
    print("The issue was that T1 model was generating complex boolean-style queries")
    print("with special characters that weren't properly escaped for JSON.")
    print("The fix includes:")
    print("1. Robust JSON parsing with fallback to manual extraction")
    print("2. Updated T1 template to encourage simpler query formats")
    print("3. Better error handling and logging")


if __name__ == "__main__":
    test_t1_parsing()
