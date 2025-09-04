"""
Embedding management for the RAG system
"""
import os
from typing import List, Dict, Any, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import torch

from config import settings
from utils.logger import log


class EmbeddingManager:
    """Manages document embeddings using SentenceTransformers."""
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize the embedding manager.
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        log.info(f"Initializing embedding model: {self.model_name}")
        log.info(f"Using device: {self.device}")
        
        self._load_model()
    
    def _load_model(self):
        """Load the sentence transformer model."""
        try:
            self.model = SentenceTransformer(self.model_name, device=self.device)
            log.info(f"Successfully loaded embedding model: {self.model_name}")
        except Exception as e:
            log.error(f"Error loading embedding model: {e}")
            raise
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings."""
        if self.model is None:
            raise RuntimeError("Model not loaded")
        return self.model.get_sentence_embedding_dimension()
    
    def encode_texts(self, texts: List[str]) -> np.ndarray:
        """
        Encode a list of texts to embeddings.
        
        Args:
            texts: List of text strings to encode
            
        Returns:
            numpy array of embeddings
        """
        try:
            log.info(f"Encoding {len(texts)} texts to embeddings")
            embeddings = self.model.encode(texts, show_progress_bar=True)
            log.info(f"Successfully encoded {len(texts)} texts")
            return embeddings
        except Exception as e:
            log.error(f"Error encoding texts: {e}")
            raise
    
    def encode_single_text(self, text: str) -> np.ndarray:
        """
        Encode a single text to embedding.
        
        Args:
            text: Text string to encode
            
        Returns:
            numpy array of embedding
        """
        try:
            embedding = self.model.encode([text])
            return embedding[0]
        except Exception as e:
            log.error(f"Error encoding single text: {e}")
            raise
    
    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding
            embedding2: Second embedding
            
        Returns:
            Similarity score between 0 and 1
        """
        try:
            # Normalize embeddings
            embedding1_norm = embedding1 / np.linalg.norm(embedding1)
            embedding2_norm = embedding2 / np.linalg.norm(embedding2)
            
            # Compute cosine similarity
            similarity = np.dot(embedding1_norm, embedding2_norm)
            return float(similarity)
        except Exception as e:
            log.error(f"Error computing similarity: {e}")
            raise
    
    def batch_encode_with_metadata(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Encode documents with their metadata.
        
        Args:
            documents: List of documents with 'text' and 'metadata' keys
            
        Returns:
            List of documents with embeddings added
        """
        try:
            texts = [doc['text'] for doc in documents]
            embeddings = self.encode_texts(texts)
            
            # Add embeddings to documents
            for i, doc in enumerate(documents):
                doc['embedding'] = embeddings[i]
            
            log.info(f"Successfully encoded {len(documents)} documents with metadata")
            return documents
        except Exception as e:
            log.error(f"Error encoding documents with metadata: {e}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current embedding model."""
        return {
            'model_name': self.model_name,
            'embedding_dimension': self.get_embedding_dimension(),
            'device': self.device,
            'max_sequence_length': self.model.max_seq_length if hasattr(self.model, 'max_seq_length') else None
        } 