"""
Performance benchmarking module for RAG system
"""

import time
from typing import Dict, List, Optional

from ..embedding.embedding_generator import EmbeddingGenerator
from ..vector_db.chroma_manager import ChromaManager
from ..search.hybrid_search import HybridSearch
from ..llm.llm_factory import LLMClientFactory
from ..llm.rag_pipeline import RAGPipeline
from .config_manager import ConfigManager


class PerformanceBenchmark:
    """Performance benchmarking for RAG system"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize performance benchmark
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.config = config_manager.load_config()
        
        # Initialize components
        embedding_model = self.config.get("embedding_model", "dragonkue/multilingual-e5-small-ko-v2")
        embedding_model_path = self.config.get("embedding_model_path")  # Optional local path
        self.embedding_gen = EmbeddingGenerator(
            model_name=embedding_model,
            model_path=embedding_model_path
        )
        self.chroma_manager = ChromaManager(persist_directory="data/chroma_db")
        self.hybrid_search = HybridSearch(
            vector_search_weight=self.config.get("vector_search_weight", 0.7),
            bm25_weight=self.config.get("bm25_weight", 0.3)
        )
        
        # Create LLM client from config (llama.cpp only)
        self.llm_client = LLMClientFactory.create_client_from_config(self.config)
        
        # Get max_tokens from config
        llm_config = self.config.get("llm", {})
        llamacpp_config = llm_config.get("llamacpp", {}) if llm_config else {}
        max_tokens = llamacpp_config.get("max_tokens", 512)
        
        self.rag_pipeline = RAGPipeline(
            chroma_manager=self.chroma_manager,
            embedding_generator=self.embedding_gen,
            llm_client=self.llm_client,
            hybrid_search=self.hybrid_search,
            max_tokens=max_tokens
        )
        
        # Build BM25 index if needed
        self._build_bm25_index()
        
        # Track model loading
        self._model_loaded = False
        self._embedding_model_loaded = False
    
    def _build_bm25_index(self):
        """Build BM25 index from existing documents"""
        try:
            all_docs = self.chroma_manager.collection.get()['documents']
            if all_docs:
                self.hybrid_search.build_bm25_index(all_docs)
        except Exception:
            pass  # No documents indexed yet
    
    def measure_query_performance(self, query_text: str) -> Dict:
        """
        Measure performance for a single query
        
        Args:
            query_text: Query text to measure
            
        Returns:
            Dictionary with timing results and metadata
        """
        timings = {}
        metadata = {}
        
        # T1: 질의 임베딩 생성 시간
        start_t1 = time.perf_counter()
        if not self._embedding_model_loaded:
            # First time - model loading included
            query_embedding = self.embedding_gen.generate_single(query_text)
            t1 = time.perf_counter() - start_t1
            self._embedding_model_loaded = True
            timings['t8_embedding_model_loading'] = round(t1, 3)  # Approximate
        else:
            query_embedding = self.embedding_gen.generate_single(query_text)
            t1 = time.perf_counter() - start_t1
        timings['t1_embedding'] = round(t1, 3)
        
        # T2: 벡터 검색 시간
        start_t2 = time.perf_counter()
        vector_results = self.chroma_manager.search(
            query_embedding=query_embedding,
            n_results=self.config.get("max_search_results", 3)
        )
        t2 = time.perf_counter() - start_t2
        timings['t2_vector_search'] = round(t2, 3)
        
        # T3: 하이브리드 검색 시간
        start_t3 = time.perf_counter()
        search_results = self.hybrid_search.search(
            query=query_text,
            vector_results=vector_results,
            n_results=self.config.get("max_search_results", 3)
        )
        t3 = time.perf_counter() - start_t3
        timings['t3_hybrid_search'] = round(t3, 3)
        
        # T4: 프롬프트 구성 시간
        start_t4 = time.perf_counter()
        context_docs = [result['document'] for result in search_results]
        system_prompt = self.rag_pipeline._build_system_prompt()
        full_prompt = self.llm_client._build_prompt(query_text, context_docs, system_prompt)
        t4 = time.perf_counter() - start_t4
        timings['t4_prompt_construction'] = round(t4, 3)
        
        # T5, T6: LLM 생성 시간 (TTFT 및 전체 생성 시간)
        start_t5 = time.perf_counter()
        try:
            # Get max_tokens from config
            llm_config = self.config.get("llm", {})
            llamacpp_config = llm_config.get("llamacpp", {}) if llm_config else {}
            max_tokens = llamacpp_config.get("max_tokens", 512)
            
            llm_result = self.llm_client.generate_with_timing(
                prompt=query_text,
                context=context_docs,
                system_prompt=system_prompt,
                max_tokens=max_tokens
            )
            
            # Check if this is first LLM call (model loading)
            if not self._model_loaded:
                # For llama.cpp, loading happens in __init__, so estimate is 0
                timings['t8_llm_model_loading'] = 0.0
                self._model_loaded = True
            else:
                timings['t8_llm_model_loading'] = 0.0
            
            timings['t5_ttft'] = round(llm_result['ttft'], 2)
            timings['t6_generation'] = round(llm_result['generation_time'], 2)
            answer = llm_result['response']
            
        except Exception as e:
            # Fallback to regular generate if timing fails
            llm_config = self.config.get("llm", {})
            llamacpp_config = llm_config.get("llamacpp", {}) if llm_config else {}
            max_tokens = llamacpp_config.get("max_tokens", 512)
            
            answer = self.llm_client.generate(
                prompt=query_text,
                context=context_docs,
                system_prompt=system_prompt,
                max_tokens=max_tokens
            )
            t5_end = time.perf_counter()
            timings['t5_ttft'] = round((t5_end - start_t5) * 0.1, 2)  # Rough estimate
            timings['t6_generation'] = round((t5_end - start_t5) * 0.9, 2)  # Rough estimate
            timings['t8_llm_model_loading'] = 0.0
        
        # T7: 전체 응답 시간
        t7 = time.perf_counter() - start_t1
        timings['t7_total'] = round(t7, 2)
        
        # Metadata
        metadata = {
            'num_search_results': len(search_results),
            'answer_length': len(answer),
            'query_length': len(query_text)
        }
        
        return {
            'timings': timings,
            'metadata': metadata,
            'answer': answer
        }
    
    def run_benchmark(self, questions: List[Dict[str, str]], warmup: bool = False) -> List[Dict]:
        """
        Run benchmark on multiple questions
        
        Args:
            questions: List of question dictionaries with 'question' and 'complexity' keys
            warmup: Whether to run warmup query first
            
        Returns:
            List of result dictionaries
        """
        results = []
        
        # Warmup if requested
        if warmup:
            print("Running warmup query...")
            try:
                self.measure_query_performance("테스트")
            except Exception as e:
                print(f"Warmup failed: {e}")
        
        # Run benchmarks
        for i, q_dict in enumerate(questions, 1):
            question = q_dict['question']
            complexity = q_dict.get('complexity', 'unknown')
            
            print(f"\n[{i}/{len(questions)}] 질문 ({complexity}): {question[:50]}...")
            
            try:
                result = self.measure_query_performance(question)
                result['question_num'] = i
                result['question'] = question
                result['complexity'] = complexity
                results.append(result)
                
                print(f"  완료: 총 {result['timings']['t7_total']:.2f}초 "
                      f"(TTFT: {result['timings'].get('t5_ttft', 0):.2f}초, "
                      f"생성: {result['timings'].get('t6_generation', 0):.2f}초)")
                
            except Exception as e:
                print(f"  오류: {str(e)}")
                results.append({
                    'question_num': i,
                    'question': question,
                    'complexity': complexity,
                    'error': str(e),
                    'timings': {},
                    'metadata': {}
                })
        
        return results
