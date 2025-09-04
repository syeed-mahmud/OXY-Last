#!/usr/bin/env python3
"""
Example demonstrating the enhanced query optimization feature
"""

def demo_query_optimization():
    """Demonstrate how the system optimizes queries for better results"""
    
    print("🚀 OxyChat Enhanced Query Optimization Demo")
    print("=" * 60)
    
    examples = [
        {
            "user_query": "What are the safety requirements for offshore drilling?",
            "vector_queries": [
                "offshore drilling safety requirements",
                "maritime safety offshore operations", 
                "drilling safety regulations compliance"
            ],
            "web_queries": [
                "offshore drilling safety requirements 2024 2025",
                "latest offshore drilling safety"
            ]
        },
        {
            "user_query": "Tell me about environmental impact of oil spills",
            "vector_queries": [
                "environmental impact oil spills",
                "oil pollution environmental damage",
                "marine environment oil contamination"
            ],
            "web_queries": [
                "environmental impact oil spills 2024 2025",
                "latest oil spill environmental studies"
            ]
        },
        {
            "user_query": "Current regulations on ship emissions",
            "vector_queries": [
                "ship emissions regulations",
                "maritime emission standards",
                "vessel pollution control requirements"
            ],
            "web_queries": [
                "current regulations ship emissions 2024 2025",
                "latest ship emission standards"
            ]
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"\n📝 Example {i}: User Query")
        print(f"User asks: '{example['user_query']}'")
        
        print(f"\n📚 Optimized Vector DB Queries ({len(example['vector_queries'])} queries):")
        for j, query in enumerate(example['vector_queries'], 1):
            print(f"  {j}. {query}")
        
        print(f"\n🌐 Optimized Web Search Queries ({len(example['web_queries'])} queries):")
        for j, query in enumerate(example['web_queries'], 1):
            print(f"  {j}. {query}")
        
        print(f"\n✨ Benefits:")
        print(f"  • Multiple focused searches vs. single broad search")
        print(f"  • Domain-specific terminology for better document matching")
        print(f"  • Current date terms for relevant web results")
        print(f"  • Comprehensive coverage of the topic")
        
        print("-" * 60)

    print("\n🎯 How It Works:")
    print("""
1. USER QUERY: User asks a question
2. MODEL 1 ANALYSIS: AI analyzes the query and generates optimized searches
3. MULTI-SEARCH: System executes multiple targeted searches
4. RESULT AGGREGATION: Results are combined and deduplicated  
5. MODEL 2 SYNTHESIS: AI generates final answer from all results
6. SOURCE FILTERING: Only relevant sources are shown to user

🔥 Result: Much more comprehensive and accurate answers!
    """)

if __name__ == "__main__":
    demo_query_optimization()
