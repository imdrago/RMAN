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
    
    def __init__(self, persist_directory: str = "data/chroma_db", collection_name: str = "documents"):
        """
        Initialize ChromaDB manager
        
        Args:
            persist_directory: Directory to persist ChromaDB data
            collection_name: Name of the collection
        """
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        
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
