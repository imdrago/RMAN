"""
Hybrid search combining vector search and BM25 keyword search
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
from rank_bm25 import BM25Okapi
import re


class HybridSearch:
    """Hybrid search combining vector similarity and BM25 keyword matching"""
    
    def __init__(self, vector_search_weight: float = 0.7, bm25_weight: float = 0.3):
        """
        Initialize hybrid search
        
        Args:
            vector_search_weight: Weight for vector search results (0-1)
            bm25_weight: Weight for BM25 search results (0-1)
                          Should sum to 1.0 with vector_search_weight
        """
        assert abs(vector_search_weight + bm25_weight - 1.0) < 0.01, \
            "Weights must sum to 1.0"
        
        self.vector_weight = vector_search_weight
        self.bm25_weight = bm25_weight
        self.bm25_index: Optional[BM25Okapi] = None
        self.documents: List[str] = []
        self.metadatas: List[Dict] = []
    
    def build_bm25_index(self, documents: List[str]):
        """
        Build BM25 index from documents
        
        Args:
            documents: List of document texts
        """
        self.documents = documents
        # Tokenize documents for BM25
        tokenized_docs = [self._tokenize(doc) for doc in documents]
        self.bm25_index = BM25Okapi(tokenized_docs)
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text for BM25"""
        # Simple tokenization (can be improved with proper tokenizers)
        text = text.lower()
        # Split on whitespace and punctuation
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def search(
        self,
        query: str,
        vector_results: Dict,
        n_results: int = 5
    ) -> List[Dict]:
        """
        Perform hybrid search combining vector and BM25 results
        
        Args:
            query: Search query text
            vector_results: Results from vector search (dict with 'ids', 'distances', 'documents', 'metadatas')
            n_results: Number of results to return
            
        Returns:
            List of result dictionaries with combined scores
        """
        if self.bm25_index is None or not self.documents:
            # Fallback to vector search only
            return self._format_vector_results(vector_results, n_results)
        
        # Get BM25 scores
        tokenized_query = self._tokenize(query)
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        
        # Normalize BM25 scores to 0-1 range
        if bm25_scores.max() > 0:
            bm25_scores = bm25_scores / bm25_scores.max()
        else:
            bm25_scores = np.zeros_like(bm25_scores)
        
        # Create a mapping from document index to BM25 score
        doc_to_bm25 = {i: float(bm25_scores[i]) for i in range(len(self.documents))}
        
        # Combine vector and BM25 results
        combined_results = []
        
        # Process vector search results
        vector_ids = vector_results.get('ids', [])
        vector_distances = vector_results.get('distances', [])
        vector_documents = vector_results.get('documents', [])
        vector_metadatas = vector_results.get('metadatas', [])
        
        # Create mapping from ID to vector result index
        id_to_vector_idx = {}
        for idx, doc_id in enumerate(vector_ids):
            id_to_vector_idx[doc_id] = idx
        
        # Score all documents
        doc_scores = {}
        for i, doc_id in enumerate(vector_ids):
            # Convert distance to similarity (1 - normalized distance)
            # ChromaDB cosine distance is 0-2, normalize to 0-1
            vector_sim = 1.0 - (vector_distances[i] / 2.0)
            
            # Get BM25 score for this document
            doc_idx = self._get_document_index(doc_id)
            bm25_score = doc_to_bm25.get(doc_idx, 0.0)
            
            # Combine scores
            combined_score = (self.vector_weight * vector_sim) + (self.bm25_weight * bm25_score)
            
            doc_scores[doc_id] = {
                'score': combined_score,
                'vector_score': vector_sim,
                'bm25_score': bm25_score,
                'document': vector_documents[i],
                'metadata': vector_metadatas[i] if i < len(vector_metadatas) else {},
                'distance': vector_distances[i]
            }
        
        # Sort by combined score
        sorted_results = sorted(
            doc_scores.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        )
        
        # Return top n results
        results = []
        for doc_id, result_data in sorted_results[:n_results]:
            results.append({
                'id': doc_id,
                'score': result_data['score'],
                'vector_score': result_data['vector_score'],
                'bm25_score': result_data['bm25_score'],
                'document': result_data['document'],
                'metadata': result_data['metadata'],
                'distance': result_data['distance']
            })
        
        return results
    
    def _get_document_index(self, doc_id: str) -> int:
        """Get document index from ID (assumes ID format or maintains mapping)"""
        # Simple implementation - in production, maintain a proper ID to index mapping
        try:
            # Try to extract index from ID if it follows a pattern
            # This is a simplified approach
            for i, doc in enumerate(self.documents):
                if hash(doc) == hash(doc_id.split('_')[-1] if '_' in doc_id else doc_id):
                    return i
        except:
            pass
        return 0
    
    def _format_vector_results(self, vector_results: Dict, n_results: int) -> List[Dict]:
        """Format vector-only results"""
        results = []
        ids = vector_results.get('ids', [])[:n_results]
        distances = vector_results.get('distances', [])[:n_results]
        documents = vector_results.get('documents', [])[:n_results]
        metadatas = vector_results.get('metadatas', [])[:n_results]
        
        for i, doc_id in enumerate(ids):
            results.append({
                'id': doc_id,
                'score': 1.0 - (distances[i] / 2.0),  # Convert distance to similarity
                'vector_score': 1.0 - (distances[i] / 2.0),
                'bm25_score': 0.0,
                'document': documents[i],
                'metadata': metadatas[i] if i < len(metadatas) else {},
                'distance': distances[i]
            })
        
        return results
