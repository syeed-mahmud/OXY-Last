"""
Main RAG pipeline for the Intelligent QA System
"""
from typing import List, Dict, Any, Optional
from pathlib import Path

from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

from core.document_loader import DocumentLoader
from core.embedding_manager import EmbeddingManager
from core.vector_store import VectorStore
from config import settings
from utils.logger import log


class RAGPipeline:
    """Main RAG pipeline orchestrating document processing and retrieval."""
    
    def __init__(self):
        """Initialize the RAG pipeline components."""
        self.document_loader = DocumentLoader()
        self.embedding_manager = EmbeddingManager()
        self.vector_store = VectorStore()
        
        # Try to load existing vector index
        self.load_existing_index()
        
        log.info("Initialized RAG pipeline")
    
    def ingest_documents(self, data_path: str) -> None:
        """
        Ingest documents from a directory or file.
        
        Args:
            data_path: Path to directory or file containing documents
        """
        try:
            log.info(f"Starting document ingestion from: {data_path}")
            
            # Load documents
            if Path(data_path).is_file():
                documents = self.document_loader.load_document(data_path)
            else:
                documents = self.document_loader.load_directory(data_path)
            
            if not documents:
                log.warning("No documents found to ingest")
                return
            
            # Split documents into chunks
            split_documents = self.document_loader.split_documents(documents)
            
            # Prepare documents for embedding
            docs_for_embedding = []
            for doc in split_documents:
                docs_for_embedding.append({
                    'text': doc.page_content,
                    'metadata': doc.metadata
                })
            
            # Generate embeddings
            embedded_docs = self.embedding_manager.batch_encode_with_metadata(docs_for_embedding)
            
            # Add to vector store
            self.vector_store.add_documents(embedded_docs)
            
            # Save vector store
            self.vector_store.save()
            
            log.info(f"Successfully ingested {len(split_documents)} document chunks")
            
        except Exception as e:
            log.error(f"Error during document ingestion: {e}")
            raise
    
    def query(self, query_text: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Query the RAG system.
        
        Args:
            query_text: The query text
            top_k: Number of top results to return
            
        Returns:
            List of relevant documents with scores
        """
        try:
            log.info(f"Processing query: {query_text}")
            
            # Generate query embedding
            query_embedding = self.embedding_manager.encode_single_text(query_text)
            
            # Search vector store
            results = self.vector_store.search(query_embedding, top_k)
            
            log.info(f"Query completed, found {len(results)} relevant documents")
            return results
            
        except Exception as e:
            log.error(f"Error during query processing: {e}")
            raise
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        stats = {
            'vector_store': self.vector_store.get_stats(),
            'embedding_model': self.embedding_manager.get_model_info(),
            'settings': {
                'chunk_size': settings.CHUNK_SIZE,
                'chunk_overlap': settings.CHUNK_OVERLAP,
                'similarity_top_k': settings.SIMILARITY_TOP_K,
                'supported_formats': settings.SUPPORTED_FORMATS
            }
        }
        return stats
    
    def load_existing_index(self) -> bool:
        """
        Load existing vector store index.
        
        Returns:
            True if index was loaded successfully, False otherwise
        """
        try:
            self.vector_store.load()
            stats = self.vector_store.get_stats()
            
            if stats.get('status') == 'not_initialized':
                log.warning("No existing index found")
                return False
            
            log.info(f"Loaded existing index with {stats['total_documents']} documents")
            return True
            
        except Exception as e:
            log.error(f"Error loading existing index: {e}")
            return False
    
    def clear_index(self) -> None:
        """Clear the vector store index."""
        self.vector_store.clear()
        log.info("Cleared vector store index")
    
    def add_single_document(self, file_path: str) -> None:
        """
        Add a single document to the existing index.
        
        Args:
            file_path: Path to the document file
        """
        try:
            log.info(f"Adding single document: {file_path}")
            
            # Load document
            documents = self.document_loader.load_document(file_path)
            
            # Split document
            split_documents = self.document_loader.split_documents(documents)
            
            # Prepare for embedding
            docs_for_embedding = []
            for doc in split_documents:
                docs_for_embedding.append({
                    'text': doc.page_content,
                    'metadata': doc.metadata
                })
            
            # Generate embeddings
            embedded_docs = self.embedding_manager.batch_encode_with_metadata(docs_for_embedding)
            
            # Add to vector store
            self.vector_store.add_documents(embedded_docs)
            
            # Save vector store
            self.vector_store.save()
            
            log.info(f"Successfully added {len(split_documents)} chunks from {file_path}")
            
        except Exception as e:
            log.error(f"Error adding single document: {e}")
            raise 