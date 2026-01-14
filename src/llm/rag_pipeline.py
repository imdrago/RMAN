"""
RAG pipeline combining retrieval and generation
"""

from typing import List, Dict, Optional
import numpy as np

from ..vector_db.chroma_manager import ChromaManager
from ..embedding.embedding_generator import EmbeddingGenerator
from ..search.hybrid_search import HybridSearch
from .base_llm_client import BaseLLMClient


class RAGPipeline:
    """Complete RAG pipeline: retrieval + generation"""
    
    def __init__(
        self,
        chroma_manager: ChromaManager,
        embedding_generator: EmbeddingGenerator,
        llm_client: BaseLLMClient,
        hybrid_search: Optional[HybridSearch] = None,
        max_tokens: int = 1024
    ):
        """
        Initialize RAG pipeline
        
        Args:
            chroma_manager: ChromaDB manager instance
            embedding_generator: Embedding generator instance
            llm_client: LLM client instance (BaseLLMClient interface)
            hybrid_search: Optional hybrid search instance
            max_tokens: Maximum tokens to generate (default: 1024, 재조정 가능)
        """
        self.chroma_manager = chroma_manager
        self.embedding_generator = embedding_generator
        self.llm_client = llm_client
        self.hybrid_search = hybrid_search
        self.max_tokens = max_tokens
    
    def query(
        self,
        query_text: str,
        n_results: int = 5,
        include_citations: bool = True
    ) -> Dict:
        """
        Query the RAG system
        
        Args:
            query_text: User query
            n_results: Number of documents to retrieve
            include_citations: Whether to include source citations
            
        Returns:
            Dictionary containing:
                - answer: Generated answer
                - sources: List of source documents with metadata
                - citations: List of citations (if include_citations=True)
        """
        # Generate query embedding
        query_embedding = self.embedding_generator.generate_single(query_text)
        
        # Retrieve relevant documents
        vector_results = self.chroma_manager.search(
            query_embedding=query_embedding,
            n_results=n_results
        )
        
        # Use hybrid search if available
        if self.hybrid_search:
            search_results = self.hybrid_search.search(
                query=query_text,
                vector_results=vector_results,
                n_results=n_results
            )
        else:
            # Format vector results
            search_results = []
            for i, doc_id in enumerate(vector_results.get('ids', [])):
                search_results.append({
                    'id': doc_id,
                    'score': 1.0 - (vector_results['distances'][i] / 2.0),
                    'document': vector_results['documents'][i],
                    'metadata': vector_results['metadatas'][i] if i < len(vector_results['metadatas']) else {}
                })
        
        # Extract context from retrieved documents
        context_docs = [result['document'] for result in search_results]
        
        # Build system prompt for RAG
        system_prompt = self._build_system_prompt()
        
        # Generate answer using LLM
        # max_tokens 설정: 응답 길이 제한으로 타임아웃 방지 및 생성 시간 예측 가능
        # 1024 토큰 = 약 400-500 단어 (한글 기준), 일반적인 질의응답에 충분
        answer = self.llm_client.generate(
            prompt=query_text,
            context=context_docs,
            system_prompt=system_prompt,
            max_tokens=self.max_tokens  # 생성 토큰 수 제한 (타임아웃 방지)
        )
        
        # Build response
        response = {
            'answer': answer,
            'sources': search_results
        }
        
        if include_citations:
            response['citations'] = self._generate_citations(search_results)
        
        return response
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for RAG"""
        return """You are a helpful assistant that answers questions based on the provided context documents.
Use the context to provide accurate and detailed answers. If the context doesn't contain enough information,
say so. Always cite which document you're referencing when possible."""
    
    def _generate_citations(self, sources: List[Dict]) -> List[Dict]:
        """Generate citations from source documents"""
        citations = []
        for i, source in enumerate(sources, 1):
            citation = {
                'citation_number': i,
                'document': source['document'][:200] + '...' if len(source['document']) > 200 else source['document'],
                'metadata': source.get('metadata', {}),
                'score': source.get('score', 0.0)
            }
            citations.append(citation)
        return citations
