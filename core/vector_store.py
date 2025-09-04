"""
Vector store management for the RAG system using FAISS
"""
import os
import pickle
from typing import List, Dict, Any, Optional
import numpy as np
import faiss
from pathlib import Path

from config import settings
from utils.logger import log


class VectorStore:
    """Manages vector storage and similarity search using FAISS."""
    
    def __init__(self):
        """Initialize the vector store."""
        self.index = None
        self.documents = []
        self.metadata = []
        self.index_path = settings.VECTOR_DB_DIR / "faiss_index"
        self.metadata_path = settings.VECTOR_DB_DIR / "metadata.pkl"
        
        log.info("Initialized vector store")
    
    def add_documents(self, embedded_docs: List[Dict[str, Any]]) -> None:
        """
        Add embedded documents to the vector store.
        
        Args:
            embedded_docs: List of documents with embeddings and metadata
        """
        try:
            if not embedded_docs:
                log.warning("No documents to add")
                return
            
            # Extract embeddings and metadata
            embeddings = []
            metadata_list = []
            
            for doc in embedded_docs:
                embeddings.append(doc['embedding'])
                metadata_list.append(doc['metadata'])
            
            embeddings = np.array(embeddings, dtype=np.float32)
            
            # Initialize or update index
            if self.index is None:
                dimension = embeddings.shape[1]
                self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
                log.info(f"Created new FAISS index with dimension {dimension}")
            
            # Add to index
            self.index.add(embeddings)
            
            # Store documents and metadata
            self.documents.extend([doc['text'] for doc in embedded_docs])
            self.metadata.extend(metadata_list)
            
            log.info(f"Added {len(embedded_docs)} documents to vector store")
            
        except Exception as e:
            log.error(f"Error adding documents to vector store: {e}")
            raise
    
    def search(self, query_embedding: np.ndarray, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding
            top_k: Number of top results to return
            
        Returns:
            List of relevant documents with scores
        """
        try:
            if self.index is None or self.index.ntotal == 0:
                log.warning("Vector store is empty")
                return []
            
            top_k = top_k or settings.SIMILARITY_TOP_K
            
            # Reshape query embedding for FAISS
            query_embedding = query_embedding.reshape(1, -1).astype(np.float32)
            
            # Search
            scores, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
            
            # Prepare results
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.documents):
                    results.append({
                        'score': float(score),
                        'document': self.documents[idx],
                        'metadata': self.metadata[idx] if idx < len(self.metadata) else {}
                    })
            
            log.info(f"Search completed, found {len(results)} results")
            return results
            
        except Exception as e:
            log.error(f"Error during vector search: {e}")
            raise
    
    def save(self) -> None:
        """Save the vector store to disk."""
        try:
            if self.index is not None:
                faiss.write_index(self.index, str(self.index_path))
                
                # Save metadata
                metadata_data = {
                    'documents': self.documents,
                    'metadata': self.metadata
                }
                with open(self.metadata_path, 'wb') as f:
                    pickle.dump(metadata_data, f)
                
                log.info("Vector store saved successfully")
            
        except Exception as e:
            log.error(f"Error saving vector store: {e}")
            raise
    
    def load(self) -> None:
        """Load the vector store from disk."""
        try:
            if self.index_path.exists() and self.metadata_path.exists():
                # Load index
                self.index = faiss.read_index(str(self.index_path))
                
                # Load metadata
                with open(self.metadata_path, 'rb') as f:
                    metadata_data = pickle.load(f)
                
                self.documents = metadata_data['documents']
                self.metadata = metadata_data['metadata']
                
                log.info(f"Loaded vector store with {len(self.documents)} documents")
            else:
                log.warning("No existing vector store found")
                
        except Exception as e:
            log.error(f"Error loading vector store: {e}")
            raise
    
    def clear(self) -> None:
        """Clear the vector store."""
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Remove saved files
        if self.index_path.exists():
            self.index_path.unlink()
        if self.metadata_path.exists():
            self.metadata_path.unlink()
        
        log.info("Vector store cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        if self.index is None:
            return {
                'status': 'not_initialized',
                'total_documents': 0,
                'index_type': None
            }
        
        return {
            'status': 'initialized',
            'total_documents': len(self.documents),
            'index_type': type(self.index).__name__,
            'index_size': self.index.ntotal
        } 