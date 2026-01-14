"""
Embedding generation using sentence-transformers
"""

from typing import List, Optional
from sentence_transformers import SentenceTransformer
import numpy as np


class EmbeddingGenerator:
    """Generate embeddings for text chunks using sentence-transformers"""
    
    def __init__(self, model_name: str = "dragonkue/multilingual-e5-small-ko-v2"):
        """
        Initialize embedding generator
        
        Args:
            model_name: Name of the sentence-transformers model
                       Options:
                       - "dragonkue/multilingual-e5-small-ko-v2" (450MB, Korean optimized, multilingual) [현재 기본값]
                       - "dragonkue/KoEn-E5-Tiny" (~100MB, Korean-English only, ultra-lightweight)
                       - "BM-K/KoSimCSE-roberta-base" (420MB, Korean only, 768-dim)
                       - "BAAI/bge-m3-korean" (2.27GB, Korean optimized, highest performance)
                       - "all-MiniLM-L6-v2" (22MB, English only, minimal size)
        """
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self._load_model()
    
    def _load_model(self):
        """Load the sentence-transformers model"""
        try:
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            raise Exception(f"Error loading embedding model {self.model_name}: {str(e)}")
    
    def generate(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            batch_size: Batch size for processing
            
        Returns:
            NumPy array of embeddings (shape: [num_texts, embedding_dim])
        """
        if not texts:
            return np.array([])
        
        if self.model is None:
            raise RuntimeError("Model not loaded")
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=len(texts) > 10,
                convert_to_numpy=True
            )
            return embeddings
        except Exception as e:
            raise Exception(f"Error generating embeddings: {str(e)}")
    
    def generate_single(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text
        
        Args:
            text: Text string to embed
            
        Returns:
            NumPy array of embedding (shape: [embedding_dim])
        """
        return self.generate([text])[0]
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings produced by this model"""
        if self.model is None:
            raise RuntimeError("Model not loaded")
        # Generate a dummy embedding to get dimension
        dummy_embedding = self.generate_single("test")
        return len(dummy_embedding)
