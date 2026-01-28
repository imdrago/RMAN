"""
Main CLI interface for the RAG system
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional

from ..parsers.document_parser import DocumentParser
from ..embedding.embedding_generator import EmbeddingGenerator
from ..embedding.chunking import DocumentTypeChunker
from ..vector_db.chroma_manager import ChromaManager
from ..search.hybrid_search import HybridSearch
from ..search.query_expander import QueryExpander
from ..llm.llm_factory import LLMClientFactory
from ..llm.rag_pipeline import RAGPipeline
from ..llm.citation_generator import CitationGenerator
from ..monitor.folder_monitor import FolderMonitor
from ..monitor.parsing_queue import ParsingQueue


class RAGCLI:
    """Command-line interface for RAG system"""
    
    def __init__(self, config_dir: str = "config", data_dir: str = "data"):
        """
        Initialize CLI
        
        Args:
            config_dir: Configuration directory
            data_dir: Data directory
        """
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Load configuration
        config_file = self.config_dir / "config.json"
        config = {}
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Remove comments (lines starting with // or #)
                    lines = []
                    for line in content.split('\n'):
                        # Remove inline comments
                        if '//' in line:
                            line = line[:line.index('//')]
                        if '#' in line and not line.strip().startswith('"'):
                            line = line[:line.index('#')]
                        lines.append(line)
                    content_cleaned = '\n'.join(lines)
                    config = json.loads(content_cleaned)
            except Exception as e:
                print(f"Warning: Could not load config.json: {e}")
        
        # Get settings from config (with defaults)
        embedding_model = config.get("embedding_model", "dragonkue/multilingual-e5-small-ko-v2")
        embedding_model_path = config.get("embedding_model_path")  # Optional local path
        # Convert relative path to absolute if needed
        if embedding_model_path:
            embedding_model_path = embedding_model_path.strip()
            if embedding_model_path:  # Not empty after strip
                # Resolve relative paths relative to config_dir parent (project root)
                model_path_obj = Path(embedding_model_path)
                if not model_path_obj.is_absolute():
                    # Resolve relative to project root (config_dir's parent)
                    embedding_model_path = str((self.config_dir.parent / model_path_obj).resolve())
        
        # Get chunking config
        chunking_config = config.get("chunking", {})
        
        # Get hybrid search weights
        vector_search_weight = config.get("vector_search_weight", 0.7)
        bm25_weight = config.get("bm25_weight", 0.3)
        
        # Get reranking config
        reranking_config = config.get("reranking", {})
        keyword_match_weight = reranking_config.get("keyword_match_weight", 0.1)
        position_weight = reranking_config.get("position_weight", 0.05)
        
        # Get query expansion config
        query_expansion_config = config.get("query_expansion", {})
        use_dict_expansion = query_expansion_config.get("use_dict", True) if query_expansion_config else True
        use_llm_expansion = query_expansion_config.get("use_llm", False) if query_expansion_config else False
        
        # Get max_tokens from config
        llm_config = config.get("llm", {})
        llamacpp_config = llm_config.get("llamacpp", {}) if llm_config else {}
        max_tokens = llamacpp_config.get("max_tokens", 512)
        
        # Initialize components
        self.parser = DocumentParser()
        self.embedding_gen = EmbeddingGenerator(
            model_name=embedding_model,
            model_path=embedding_model_path
        )
        self.chunker = DocumentTypeChunker(chunking_config=chunking_config)
        
        # Get embedding dimension for ChromaDB validation
        embedding_dim = self.embedding_gen.get_embedding_dimension()
        self.chroma_manager = ChromaManager(
            persist_directory=str(self.data_dir / "chroma_db"),
            expected_embedding_dim=embedding_dim
        )
        self.hybrid_search = HybridSearch(
            vector_search_weight=vector_search_weight,
            bm25_weight=bm25_weight,
            keyword_match_weight=keyword_match_weight,
            position_weight=position_weight
        )
        
        # Initialize query expander if enabled
        query_expander = None
        if query_expansion_config.get("enabled", True):
            query_expander = QueryExpander(
                use_dict=use_dict_expansion,
                use_llm=use_llm_expansion
            )
        
        # Create LLM client from config (llama.cpp only)
        self.llm_client = LLMClientFactory.create_client_from_config(config)
        
        self.rag_pipeline = RAGPipeline(
            chroma_manager=self.chroma_manager,
            embedding_generator=self.embedding_gen,
            llm_client=self.llm_client,
            hybrid_search=self.hybrid_search,
            query_expander=query_expander,
            max_tokens=max_tokens  # 생성 토큰 수 제한 (타임아웃 방지)
        )
        self.citation_gen = CitationGenerator()
        self.parsing_queue = ParsingQueue(queue_file=str(self.data_dir / "parsing_queue.json"))
    
    def index_document(self, file_path: str) -> bool:
        """
        Index a document
        
        Args:
            file_path: Path to document file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"Parsing document: {file_path}")
            parsed = self.parser.parse(file_path)
            
            # Extract text and metadata
            text = parsed.get('text', '')
            metadata = parsed.get('metadata', {})
            doc_type = metadata.get('file_type', 'txt')
            
            if not text:
                print(f"Warning: No text extracted from {file_path}")
                return False
            
            # Chunk the document
            print("Chunking document...")
            chunks = self.chunker.chunk(text, doc_type, metadata)
            
            if not chunks:
                print(f"Warning: No chunks created from {file_path}")
                return False
            
            # Generate embeddings
            print(f"Generating embeddings for {len(chunks)} chunks...")
            chunk_texts = [chunk['text'] for chunk in chunks]
            embeddings = self.embedding_gen.generate(chunk_texts)
            
            # Prepare metadata for each chunk
            chunk_metadatas = []
            chunk_ids = []
            for i, chunk in enumerate(chunks):
                chunk_metadata = chunk.get('metadata', {}).copy()
                chunk_metadata['chunk_index'] = chunk['chunk_index']
                chunk_metadata['file_path'] = file_path
                chunk_metadatas.append(chunk_metadata)
                chunk_ids.append(f"{Path(file_path).stem}_{i}_{hash(chunk['text'])}")
            
            # Add to ChromaDB
            print("Adding to vector database...")
            self.chroma_manager.add_documents(
                texts=chunk_texts,
                embeddings=embeddings,
                metadatas=chunk_metadatas,
                ids=chunk_ids
            )
            
            # Update BM25 index for hybrid search
            collection_data = self.chroma_manager.collection.get()
            all_docs = collection_data.get('documents', [])
            all_ids = collection_data.get('ids', [])
            if all_docs:
                self.hybrid_search.build_bm25_index(all_docs, doc_ids=all_ids)
            
            print(f"Successfully indexed {file_path} ({len(chunks)} chunks)")
            return True
            
        except Exception as e:
            print(f"Error indexing document {file_path}: {str(e)}")
            return False
    
    def query(self, query_text: str, n_results: int = 5) -> None:
        """
        Query the RAG system
        
        Args:
            query_text: Query text
            n_results: Number of results to retrieve
        """
        try:
            print(f"\nQuery: {query_text}\n")
            print("Searching...")
            
            response = self.rag_pipeline.query(
                query_text=query_text,
                n_results=n_results,
                include_citations=True
            )
            
            # Display answer
            print("\n" + "="*60)
            print("Answer:")
            print("="*60)
            print(response['answer'])
            
            # Display sources
            print("\n" + "="*60)
            print("Sources:")
            print("="*60)
            sources_text = self.citation_gen.format_sources(response['sources'])
            print(sources_text)
            
        except Exception as e:
            print(f"Error querying: {str(e)}")
    
    def monitor_folder(self, folder_path: str) -> None:
        """
        Start monitoring a folder for new documents
        
        Args:
            folder_path: Path to folder to monitor
        """
        def on_document_detected(file_path: str):
            """Callback when a new document is detected"""
            print(f"\n[!] New document detected: {file_path}")
            
            # Ask user for approval
            response = input("Parse this document? (y/n/q to quit): ").strip().lower()
            
            if response == 'q':
                monitor.stop()
                sys.exit(0)
            elif response == 'y':
                if self.index_document(file_path):
                    self.parsing_queue.approve(file_path)
                    print("Document indexed successfully.")
                else:
                    print("Failed to index document.")
            else:
                self.parsing_queue.add(file_path)
                print("Document added to parsing queue.")
        
        monitor = FolderMonitor(folder_path)
        
        # Check existing files
        existing_files = monitor.get_existing_files()
        if existing_files:
            print(f"Found {len(existing_files)} existing files in folder.")
            for file_path in existing_files:
                on_document_detected(file_path)
        
        # Start monitoring
        print(f"\nMonitoring folder: {folder_path}")
        print("Press Ctrl+C to stop...\n")
        monitor.start(on_document_detected)
        
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping monitor...")
            monitor.stop()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="RAG Personal Knowledge Management System")
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Index command
    index_parser = subparsers.add_parser('index', help='Index a document')
    index_parser.add_argument('file', help='Path to document file')
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query the system')
    query_parser.add_argument('query', help='Query text')
    query_parser.add_argument('-n', '--num-results', type=int, default=5, help='Number of results')
    
    # Monitor command
    monitor_parser = subparsers.add_parser('monitor', help='Monitor a folder for new documents')
    monitor_parser.add_argument('folder', help='Path to folder to monitor')
    
    # Benchmark command
    benchmark_parser = subparsers.add_parser('benchmark', help='Run performance benchmark tests')
    benchmark_parser.add_argument(
        '--config',
        type=str,
        default='config/benchmark_config.json',
        help='Path to benchmark config file (default: config/benchmark_config.json)'
    )
    benchmark_parser.add_argument(
        '--questions',
        type=str,
        choices=['simple', 'medium', 'complex', 'all'],
        default='all',
        help='Question complexity to test (default: all)'
    )
    benchmark_parser.add_argument(
        '--output-dir',
        type=str,
        default='data/benchmark_results',
        help='Output directory for results (default: data/benchmark_results)'
    )
    benchmark_parser.add_argument(
        '--warmup',
        action='store_true',
        help='Run warmup query before benchmark'
    )
    benchmark_parser.add_argument(
        '--iterations',
        type=int,
        default=1,
        help='Number of iterations to run (default: 1)'
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = RAGCLI()
    
    if args.command == 'index':
        success = cli.index_document(args.file)
        sys.exit(0 if success else 1)
    elif args.command == 'query':
        cli.query(args.query, args.num_results)
    elif args.command == 'monitor':
        cli.monitor_folder(args.folder)
    elif args.command == 'benchmark':
        from ..performance.performance_benchmark import PerformanceBenchmark
        from ..performance.config_manager import ConfigManager
        from ..performance.results_manager import ResultsManager
        from ..performance.question_sets import QuestionSets
        
        # Load configuration
        config_manager = ConfigManager(config_path=args.config)
        
        # Get questions
        if args.questions == 'all':
            questions = QuestionSets.get_all_questions()
        else:
            questions = QuestionSets.get_questions_by_complexity(args.questions)
        
        print(f"\n{'='*60}")
        print(f"성능 벤치마크 테스트 시작")
        print(f"{'='*60}")
        print(f"질문 수: {len(questions)}")
        print(f"복잡도: {args.questions}")
        print(f"반복 횟수: {args.iterations}")
        print(f"워밍업: {'예' if args.warmup else '아니오'}")
        print(f"{'='*60}\n")
        
        # Initialize benchmark
        benchmark = PerformanceBenchmark(config_manager)
        results_manager = ResultsManager(output_dir=args.output_dir)
        
        # Run iterations
        all_results = []
        for iteration in range(args.iterations):
            if args.iterations > 1:
                print(f"\n반복 {iteration + 1}/{args.iterations}")
                print("-" * 60)
            
            # Run benchmark
            results = benchmark.run_benchmark(questions, warmup=(args.warmup and iteration == 0))
            
            # Save results
            test_id = results_manager.generate_test_id()
            if args.iterations > 1:
                test_id = f"{test_id}_iter{iteration + 1}"
            
            filepath = results_manager.save_results(
                test_id=test_id,
                config=config_manager.config,
                results=results,
                environment=results_manager.collect_environment_info()
            )
            
            all_results.extend(results)
            
            print(f"\n결과 저장: {filepath}")
            print(f"평균 응답 시간: {results_manager.load_results(test_id)['summary']['avg_total_time']:.2f}초")
        
        # Final summary
        if args.iterations > 1:
            print(f"\n{'='*60}")
            print(f"전체 요약 ({args.iterations}회 반복)")
            print(f"{'='*60}")
            total_questions = len(questions) * args.iterations
            avg_time = sum(r.get('timings', {}).get('t7_total', 0) for r in all_results) / total_questions if all_results else 0
            print(f"총 질문 수: {total_questions}")
            print(f"평균 응답 시간: {avg_time:.2f}초")
        
        print(f"\n벤치마크 완료!")


if __name__ == '__main__':
    main()
