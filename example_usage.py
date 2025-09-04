"""
Example usage of the RAG-based Intelligent QA System
"""
import os
from pathlib import Path
import pandas as pd

from core.rag_pipeline import RAGPipeline
from config import settings, create_directories
from utils.logger import log


def create_sample_data():
    """Create sample data for demonstration."""
    data_dir = settings.DATA_DIR
    data_dir.mkdir(exist_ok=True)
    
    # Create sample CSV with equipment data
    equipment_data = {
        'equipment_name': ['Drill Rig X-2000', 'Safety Harness Pro', 'Fire Extinguisher', 'Hard Hat'],
        'category': ['Drilling', 'Safety', 'Fire Safety', 'PPE'],
        'safety_requirements': [
            'Must have emergency stop button, regular maintenance every 6 months',
            'Must meet ANSI Z359.1 standards, inspect before each use',
            'Must be ABC rated, check pressure monthly',
            'Must meet ANSI Z89.1 standards, replace if damaged'
        ],
        'legal_compliance': [
            'OSHA 29 CFR 1926.800, MSHA 30 CFR 56.15000',
            'OSHA 29 CFR 1926.104, ANSI Z359.1',
            'OSHA 29 CFR 1926.150, NFPA 10',
            'OSHA 29 CFR 1926.100, ANSI Z89.1'
        ]
    }
    
    df = pd.DataFrame(equipment_data)
    csv_path = data_dir / "equipment_safety.csv"
    df.to_csv(csv_path, index=False)
    
    # Create sample text file with legal information
    legal_text = """
    SAFETY COMPLIANCE REQUIREMENTS FOR MINING OPERATIONS
    
    1. Equipment Certification
    All drilling equipment must be certified by recognized safety organizations.
    Equipment must undergo regular inspections and maintenance.
    
    2. Personal Protective Equipment (PPE)
    Workers must wear appropriate PPE including hard hats, safety glasses, and steel-toed boots.
    Safety harnesses must be worn when working at heights above 6 feet.
    
    3. Emergency Procedures
    Emergency stop buttons must be accessible on all machinery.
    Fire extinguishers must be available and properly maintained.
    
    4. Training Requirements
    All workers must complete safety training before operating equipment.
    Refresher training is required annually.
    
    5. Incident Reporting
    All incidents must be reported within 24 hours.
    Investigation reports must be completed within 30 days.
    """
    
    legal_path = data_dir / "safety_regulations.txt"
    with open(legal_path, 'w') as f:
        f.write(legal_text)
    
    log.info(f"Created sample data in {data_dir}")
    return str(data_dir)


def demonstrate_queries(rag):
    """Demonstrate various types of queries."""
    queries = [
        "What safety requirements are needed for drilling equipment?",
        "What are the legal compliance standards for safety harnesses?",
        "What PPE is required for mining operations?",
        "What are the emergency procedures for equipment?",
        "What training requirements exist for workers?"
    ]
    
    print("\n" + "="*60)
    print("DEMONSTRATION: RAG System Queries")
    print("="*60)
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. Query: {query}")
        print("-" * 50)
        
        try:
            results = rag.query(query)
            
            if results:
                for j, result in enumerate(results, 1):
                    print(f"   Result {j}:")
                    print(f"   Score: {result['score']:.4f}")
                    print(f"   Content: {result['document'][:150]}...")
                    if result['metadata']:
                        print(f"   Source: {result['metadata']}")
                    print()
            else:
                print("   No relevant documents found.")
                
        except Exception as e:
            print(f"   Error: {e}")
    
    print("="*60)


def main():
    """Main demonstration function."""
    print("🧩 RAG-Based Intelligent QA System - Demonstration")
    print("="*60)
    
    # Create necessary directories
    create_directories()
    
    # Initialize RAG pipeline
    try:
        rag = RAGPipeline()
        print("✅ RAG pipeline initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize RAG pipeline: {e}")
        return
    
    # Create sample data
    print("\n📁 Creating sample data...")
    data_path = create_sample_data()
    
    # Ingest documents
    print(f"\n📥 Ingesting documents from: {data_path}")
    try:
        rag.ingest_documents(data_path)
        print("✅ Document ingestion completed")
    except Exception as e:
        print(f"❌ Document ingestion failed: {e}")
        return
    
    # Show system statistics
    print("\n📊 System Statistics:")
    stats = rag.get_system_stats()
    print(f"   Vector Store: {stats['vector_store']}")
    print(f"   Embedding Model: {stats['embedding_model']['model_name']}")
    print(f"   Total Documents: {stats['vector_store']['total_documents']}")
    
    # Demonstrate queries
    demonstrate_queries(rag)
    
    # Interactive mode
    print("\n🎯 Interactive Mode")
    print("Enter queries to test the system (type 'quit' to exit):")
    print("-" * 40)
    
    while True:
        try:
            query = input("\nEnter query: ").strip()
            
            if query.lower() == 'quit':
                break
            elif not query:
                continue
            
            results = rag.query(query)
            
            if results:
                print(f"\nFound {len(results)} relevant documents:")
                for i, result in enumerate(results, 1):
                    print(f"\n{i}. Score: {result['score']:.4f}")
                    print(f"   Content: {result['document'][:200]}...")
                    if result['metadata']:
                        print(f"   Source: {result['metadata']}")
            else:
                print("No relevant documents found.")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n✅ Demonstration completed!")


if __name__ == "__main__":
    main() 