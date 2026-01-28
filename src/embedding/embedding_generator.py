"""
Embedding generation using sentence-transformers
"""

from typing import List, Optional
from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np


class EmbeddingGenerator:
    """Generate embeddings for text chunks using sentence-transformers"""
    
    def __init__(
        self, 
        model_name: str = "BAAI/bge-m3-korean",
        model_path: Optional[str] = None
    ):
        """
        Initialize embedding generator
        
        Args:
            model_name: Name of the sentence-transformers model (used if model_path is None)
                       Options:
                       - "BAAI/bge-m3-korean" (2.27GB, Korean optimized, 1024-dim, highest performance) [현재 기본값]
                       - "dragonkue/multilingual-e5-small-ko-v2" (450MB, Korean optimized, multilingual, 384-dim)
                       - "dragonkue/KoEn-E5-Tiny" (~100MB, Korean-English only, ultra-lightweight)
                       - "BM-K/KoSimCSE-roberta-base" (420MB, Korean only, 768-dim)
                       - "all-MiniLM-L6-v2" (22MB, English only, minimal size)
            model_path: Optional local path to the model folder (takes precedence over model_name)
                       If provided, the model will be loaded from this local path instead of downloading
        """
        self.model_name = model_name
        self.model_path = model_path
        self.model: Optional[SentenceTransformer] = None
        self._load_model()
    
    def _load_model(self):
        """Load the sentence-transformers model"""
        try:
            # If model_path is provided and not empty, use it; otherwise use model_name
            if self.model_path and self.model_path.strip():
                model_path_obj = Path(self.model_path)
                # Resolve relative paths
                if not model_path_obj.is_absolute():
                    model_path_obj = model_path_obj.resolve()
                
                if not model_path_obj.exists():
                    raise FileNotFoundError(
                        f"Embedding model path does not exist: {self.model_path} "
                        f"(resolved to: {model_path_obj})"
                    )
                # Use local path
                self.model = SentenceTransformer(str(model_path_obj))
            else:
                # Use model name (will download if not cached)
                self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            raise Exception(f"Error loading embedding model: {str(e)}")
    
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
