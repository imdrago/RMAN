"""
RAG pipeline service wrapper
"""
from pathlib import Path
import sys

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.cli.main import RAGCLI
from src.llm.rag_pipeline import RAGPipeline
from typing import Dict, Optional


class RAGService:
    """Service wrapper for RAG pipeline"""
    
    _instance: Optional['RAGService'] = None
    
    def __init__(self, config_dir: str = "config", data_dir: str = "data"):
        """
        Initialize RAG service
        
        Args:
            config_dir: Configuration directory
            data_dir: Data directory
        """
        if RAGService._instance is None:
            self.rag_cli = RAGCLI(config_dir=config_dir, data_dir=data_dir)
            self.rag_pipeline = self.rag_cli.rag_pipeline
            RAGService._instance = self
        else:
            self.rag_cli = RAGService._instance.rag_cli
            self.rag_pipeline = RAGService._instance.rag_pipeline
    
    def query(self, query_text: str, n_results: int = 5) -> Dict:
        """
        Query the RAG system
        
        Args:
            query_text: Query text
            n_results: Number of results to retrieve
            
        Returns:
            Dictionary with answer, sources, and citations
        """
        return self.rag_pipeline.query(
            query_text=query_text,
            n_results=n_results,
            include_citations=True
        )
    
    def index_document(self, file_path: str) -> bool:
        """
        Index a document
        
        Args:
            file_path: Path to document file
            
        Returns:
            True if successful, False otherwise
        """
        return self.rag_cli.index_document(file_path)
    
    def delete_document_from_vector_db(self, file_path: str) -> int:
        """
        Delete all chunks associated with a document from vector DB
        
        Args:
            file_path: Path to document file
            
        Returns:
            Number of deleted chunks
        """
        try:
            return self.rag_cli.chroma_manager.delete_by_file_path(file_path)
        except Exception as e:
            print(f"Warning: Failed to delete from vector DB: {e}")
            return 0
    
    def clear_vector_db(self) -> Dict:
        """
        Clear all documents from vector DB (ChromaDB collection)
        
        Returns:
            Dictionary with success status and message
        """
        try:
            collection_info_before = self.rag_cli.chroma_manager.get_collection_info()
            count_before = collection_info_before['count']
            
            # Clear collection
            self.rag_cli.chroma_manager.clear_collection()
            
            collection_info_after = self.rag_cli.chroma_manager.get_collection_info()
            count_after = collection_info_after['count']
            
            # Get embedding dimension
            embedding_dim = self.rag_cli.embedding_gen.get_embedding_dimension()
            
            return {
                "success": True,
                "message": f"Vector DB cleared successfully",
                "deleted_count": count_before,
                "current_count": count_after,
                "embedding_dimension": embedding_dim,
                "embedding_model": self.rag_cli.embedding_gen.model_name
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to clear vector DB: {str(e)}",
                "error": str(e)
            }
