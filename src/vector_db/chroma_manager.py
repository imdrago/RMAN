"""
ChromaDB integration for vector storage and retrieval
"""

from typing import List, Dict, Optional, Tuple
import chromadb
from chromadb.config import Settings
import numpy as np
from pathlib import Path


class ChromaManager:
    """Manage ChromaDB collection for document embeddings"""
    
    def __init__(
        self, 
        persist_directory: str = "data/chroma_db", 
        collection_name: str = "documents",
        expected_embedding_dim: Optional[int] = None
    ):
        """
        Initialize ChromaDB manager
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            collection_name: Name of the collection
            expected_embedding_dim: Expected embedding dimension (for validation)
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.expected_embedding_dim = expected_embedding_dim
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )
        
        # Check if collection exists and has documents with different dimension
        if expected_embedding_dim is not None:
            self._validate_embedding_dimension(expected_embedding_dim)
    
    def _validate_embedding_dimension(self, expected_dim: int):
        """
        Validate that the collection's embedding dimension matches expected dimension.
        If collection has documents with different dimension, recreate it.
        
        Args:
            expected_dim: Expected embedding dimension
        """
        try:
            # Try to get a sample from the collection to check dimension
            count = self.collection.count()
            if count > 0:
                # Get one sample to check dimension
                sample = self.collection.get(limit=1, include=["embeddings"])
                if sample['embeddings'] and len(sample['embeddings']) > 0:
                    existing_dim = len(sample['embeddings'][0])
                    if existing_dim != expected_dim:
                        # Dimension mismatch - need to recreate collection
                        print(
                            f"Warning: Collection has embeddings with dimension {existing_dim}, "
                            f"but expected {expected_dim}. Recreating collection..."
                        )
                        self.clear_collection()
        except Exception:
            # Collection might be empty or error occurred, continue
            pass
    
    def add_documents(
        self,
        texts: List[str],
        embeddings: np.ndarray,
        metadatas: List[Dict],
        ids: Optional[List[str]] = None
    ):
        """
        Add documents to the collection
        
        Args:
            texts: List of text chunks
            embeddings: NumPy array of embeddings (shape: [num_texts, embedding_dim])
            metadatas: List of metadata dictionaries for each chunk
            ids: Optional list of IDs (auto-generated if not provided)
        """
        if ids is None:
            ids = [f"doc_{i}_{hash(text)}" for i, text in enumerate(texts)]
        
        # Validate embedding dimension before adding
        if embeddings.size > 0:
            embedding_dim = embeddings.shape[1] if len(embeddings.shape) > 1 else len(embeddings)
            self._validate_embedding_dimension(embedding_dim)
        
        # Convert numpy array to list of lists
        embeddings_list = embeddings.tolist()
        
        # Ensure all lists have same length
        assert len(texts) == len(embeddings_list) == len(metadatas) == len(ids), \
            "All input lists must have the same length"
        
        try:
            self.collection.add(
                embeddings=embeddings_list,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
        except Exception as e:
            error_msg = str(e)
            # Check if it's a dimension mismatch error
            if "dimension" in error_msg.lower() or "expecting" in error_msg.lower():
                # Try to extract existing dimension from error message
                import re
                dim_match = re.search(r'dimension of (\d+)', error_msg)
                got_match = re.search(r'got (\d+)', error_msg)
                
                if dim_match and got_match:
                    existing_dim = dim_match.group(1)
                    got_dim = got_match.group(1)
                    raise Exception(
                        f"Embedding dimension mismatch: Collection expects {existing_dim} dimensions, "
                        f"but got {got_dim}. Please clear the collection first or use a model with "
                        f"{existing_dim} dimensions. You can clear the collection using the API or "
                        f"delete the folder: {self.persist_directory}"
                    )
            raise Exception(f"Error adding documents to ChromaDB: {str(e)}")
    
    def search(
        self,
        query_embedding: np.ndarray,
        n_results: int = 5,
        where: Optional[Dict] = None
    ) -> Dict:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dictionary containing:
                - ids: List of result IDs
                - distances: List of distances (lower is more similar)
                - documents: List of document texts
                - metadatas: List of metadata dictionaries
        """
        query_embedding_list = query_embedding.tolist()
        
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding_list],
                n_results=n_results,
                where=where
            )
            
            # ChromaDB returns results in a nested format
            return {
                'ids': results['ids'][0] if results['ids'] else [],
                'distances': results['distances'][0] if results['distances'] else [],
                'documents': results['documents'][0] if results['documents'] else [],
                'metadatas': results['metadatas'][0] if results['metadatas'] else []
            }
        except Exception as e:
            raise Exception(f"Error searching ChromaDB: {str(e)}")
    
    def delete(self, ids: List[str]):
        """
        Delete documents by IDs
        
        Args:
            ids: List of document IDs to delete
        """
        try:
            self.collection.delete(ids=ids)
        except Exception as e:
            raise Exception(f"Error deleting documents from ChromaDB: {str(e)}")
    
    def delete_by_file_path(self, file_path: str) -> int:
        """
        Delete all chunks associated with a specific file path
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Number of deleted chunks
        """
        try:
            # Get all documents with matching file_path metadata
            results = self.collection.get(
                where={"file_path": file_path},
                include=["metadatas"]
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                return len(results['ids'])
            return 0
        except Exception as e:
            raise Exception(f"Error deleting documents by file path from ChromaDB: {str(e)}")
    
    def get_collection_info(self) -> Dict:
        """Get information about the collection"""
        count = self.collection.count()
        return {
            'name': self.collection_name,
            'count': count,
            'persist_directory': str(self.persist_directory)
        }
    
    def clear_collection(self):
        """Clear all documents from the collection"""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            raise Exception(f"Error clearing collection: {str(e)}")
