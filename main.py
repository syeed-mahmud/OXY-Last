"""
Main application for the RAG-based Intelligent QA System
"""
import argparse
import sys
from pathlib import Path

from core.rag_pipeline import RAGPipeline
from config import settings, create_directories
from utils.logger import log


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="RAG-based Intelligent QA System")
    parser.add_argument("--ingest", type=str, help="Path to documents to ingest")
    parser.add_argument("--query", type=str, help="Query to search for")
    parser.add_argument("--stats", action="store_true", help="Show system statistics")
    parser.add_argument("--clear", action="store_true", help="Clear the vector store")
    parser.add_argument("--add-doc", type=str, help="Add a single document to existing index")
    
    args = parser.parse_args()
    
    # Create necessary directories
    create_directories()
    
    # Initialize RAG pipeline
    try:
        rag = RAGPipeline()
        log.info("RAG pipeline initialized successfully")
    except Exception as e:
        log.error(f"Failed to initialize RAG pipeline: {e}")
        sys.exit(1)
    
    # Load existing index if available
    if not args.clear:
        rag.load_existing_index()
    
    # Handle commands
    if args.ingest:
        try:
            log.info(f"Ingesting documents from: {args.ingest}")
            rag.ingest_documents(args.ingest)
            log.info("Document ingestion completed successfully")
        except Exception as e:
            log.error(f"Document ingestion failed: {e}")
            sys.exit(1)
    
    elif args.query:
        try:
            log.info(f"Processing query: {args.query}")
            results = rag.query(args.query)
            
            print(f"\nQuery: {args.query}")
            print(f"Found {len(results)} relevant documents:\n")
            
            for i, result in enumerate(results, 1):
                print(f"{i}. Score: {result['score']:.4f}")
                print(f"   Document: {result['document'][:200]}...")
                if result['metadata']:
                    print(f"   Metadata: {result['metadata']}")
                print()
                
        except Exception as e:
            log.error(f"Query processing failed: {e}")
            sys.exit(1)
    
    elif args.stats:
        try:
            stats = rag.get_system_stats()
            print("\n=== System Statistics ===")
            print(f"Vector Store: {stats['vector_store']}")
            print(f"Embedding Model: {stats['embedding_model']}")
            print(f"Settings: {stats['settings']}")
        except Exception as e:
            log.error(f"Failed to get system stats: {e}")
            sys.exit(1)
    
    elif args.clear:
        try:
            rag.clear_index()
            log.info("Vector store cleared successfully")
        except Exception as e:
            log.error(f"Failed to clear vector store: {e}")
            sys.exit(1)
    
    elif args.add_doc:
        try:
            log.info(f"Adding document: {args.add_doc}")
            rag.add_single_document(args.add_doc)
            log.info("Document added successfully")
        except Exception as e:
            log.error(f"Failed to add document: {e}")
            sys.exit(1)
    
    else:
        # Interactive mode
        print("=== RAG-based Intelligent QA System ===")
        print("Available commands:")
        print("  stats - Show system statistics")
        print("  clear - Clear vector store")
        print("  quit - Exit")
        print()
        
        while True:
            try:
                query = input("Enter your query (or command): ").strip()
                
                if query.lower() == "quit":
                    break
                elif query.lower() == "stats":
                    stats = rag.get_system_stats()
                    print(f"\nSystem Statistics: {stats}")
                elif query.lower() == "clear":
                    rag.clear_index()
                    print("Vector store cleared")
                elif query:
                    results = rag.query(query)
                    print(f"\nFound {len(results)} relevant documents:\n")
                    
                    for i, result in enumerate(results, 1):
                        print(f"{i}. Score: {result['score']:.4f}")
                        print(f"   Document: {result['document'][:200]}...")
                        if result['metadata']:
                            print(f"   Metadata: {result['metadata']}")
                        print()
                else:
                    print("Please enter a query or command")
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                log.error(f"Error processing query: {e}")
                print(f"Error: {e}")


if __name__ == "__main__":
    main() 