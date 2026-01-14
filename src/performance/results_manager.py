"""
Results manager for benchmark tests
"""

import csv
import json
import platform
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class ResultsManager:
    """Manage benchmark test results"""
    
    def __init__(self, output_dir: str = "data/benchmark_results"):
        """
        Initialize results manager
        
        Args:
            output_dir: Directory to save results
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def collect_environment_info(self) -> Dict:
        """
        Collect system environment information
        
        Returns:
            Dictionary with environment information
        """
        env_info = {
            "cpu": platform.processor(),
            "os": f"{platform.system()} {platform.release()} {platform.version()}",
            "python_version": sys.version.split()[0],
            "platform": platform.platform()
        }
        
        # Try to get RAM info
        if PSUTIL_AVAILABLE:
            try:
                ram = psutil.virtual_memory()
                env_info["ram_gb"] = round(ram.total / (1024**3), 2)
                env_info["ram_available_gb"] = round(ram.available / (1024**3), 2)
            except:
                pass
        
        # LLM client info will be added separately if available
        
        return env_info
    
    def generate_test_id(self) -> str:
        """Generate unique test ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"benchmark_{timestamp}"
    
    def save_results(
        self,
        test_id: str,
        config: Dict,
        results: List[Dict],
        environment: Optional[Dict] = None
    ) -> Path:
        """
        Save benchmark results to JSON file
        
        Args:
            test_id: Unique test identifier
            config: Configuration used for test
            results: List of test results
            environment: Environment information (auto-collected if None)
            
        Returns:
            Path to saved file
        """
        if environment is None:
            environment = self.collect_environment_info()
        
        # Calculate summary statistics
        if results:
            total_times = [r['timings'].get('t7_total', 0) for r in results if 'timings' in r]
            ttft_times = [r['timings'].get('t5_ttft', 0) for r in results if 'timings' in r]
            generation_times = [r['timings'].get('t6_generation', 0) for r in results if 'timings' in r]
            
            summary = {
                "total_questions": len(results),
                "avg_total_time": round(sum(total_times) / len(total_times), 2) if total_times else 0,
                "min_total_time": round(min(total_times), 2) if total_times else 0,
                "max_total_time": round(max(total_times), 2) if total_times else 0,
                "avg_ttft": round(sum(ttft_times) / len(ttft_times), 2) if ttft_times else 0,
                "avg_generation_time": round(sum(generation_times) / len(generation_times), 2) if generation_times else 0
            }
        else:
            summary = {
                "total_questions": 0,
                "avg_total_time": 0,
                "min_total_time": 0,
                "max_total_time": 0,
                "avg_ttft": 0,
                "avg_generation_time": 0
            }
        
        # Create result document
        result_doc = {
            "test_id": test_id,
            "timestamp": datetime.now().isoformat(),
            "environment": environment,
            "config": config,
            "results": results,
            "summary": summary
        }
        
        # Save to file
        filename = f"{test_id}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result_doc, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def save_results_to_json(
        self,
        results: List[Dict],
        test_id: str,
        environment_info: Optional[Dict] = None,
        config: Optional[Dict] = None,
        llm_client_info: Optional[Dict] = None,
        test_start_time: Optional[str] = None,
        test_end_time: Optional[str] = None,
        test_duration_seconds: Optional[float] = None
    ) -> Path:
        """
        Save benchmark results to JSON file
        
        Args:
            results: List of test results
            test_id: Unique test identifier
            environment_info: Environment information (auto-collected if None)
            config: Configuration used for test
            llm_client_info: LLM client configuration details (model info, etc.)
            test_start_time: Test start time in ISO format
            test_end_time: Test end time in ISO format
            test_duration_seconds: Test duration in seconds
            
        Returns:
            Path to saved JSON file
        """
        if environment_info is None:
            environment_info = self.collect_environment_info()
        
        if config is None:
            config = {}
        
        # Add LLM client and model information to environment
        if llm_client_info:
            environment_info["llm_client"] = llm_client_info
        
        # Extract and add model configuration details
        model_config = {}
        llm_config = config.get("llm", {})
        if llm_config:
            model_config["mode"] = llm_config.get("mode", "unknown")
            if model_config["mode"] == "llamacpp":
                llamacpp_config = llm_config.get("llamacpp", {})
                model_config["model_path"] = llamacpp_config.get("model_path", "unknown")
                model_config["context_length"] = llamacpp_config.get("context_length", 4096)
                model_config["max_tokens"] = llamacpp_config.get("max_tokens", 512)
                model_config["n_gpu_layers"] = llamacpp_config.get("n_gpu_layers", -1)
                model_config["n_threads"] = llamacpp_config.get("n_threads", "auto")
                model_config["kv_cache_minimized"] = llamacpp_config.get("kv_cache_minimized", False)
        
        # Add RAG pipeline configuration (모든 설정 변경사항 포함)
        rag_config = {
            "max_search_results": config.get("max_search_results", "unknown"),
            "embedding_model": config.get("embedding_model", "unknown"),
            "chunk_size": config.get("chunk_size", "unknown"),
            "chunk_overlap": config.get("chunk_overlap", "unknown"),
            "vector_search_weight": config.get("vector_search_weight", "unknown"),
            "bm25_weight": config.get("bm25_weight", "unknown")
        }
        
        environment_info["model_configuration"] = model_config
        environment_info["rag_configuration"] = rag_config
        
        # Add test timing information
        test_timing = {}
        if test_start_time:
            test_timing["start_time"] = test_start_time
        if test_end_time:
            test_timing["end_time"] = test_end_time
        if test_duration_seconds is not None:
            test_timing["duration_seconds"] = round(test_duration_seconds, 2)
        
        if test_timing:
            environment_info["test_timing"] = test_timing
        
        # Calculate summary statistics
        if results:
            total_times = [r['timings'].get('t7_total', 0) for r in results if 'timings' in r]
            ttft_times = [r['timings'].get('t5_ttft', 0) for r in results if 'timings' in r]
            generation_times = [r['timings'].get('t6_generation', 0) for r in results if 'timings' in r]
            
            summary = {
                "total_questions": len(results),
                "avg_total_time": round(sum(total_times) / len(total_times), 2) if total_times else 0,
                "min_total_time": round(min(total_times), 2) if total_times else 0,
                "max_total_time": round(max(total_times), 2) if total_times else 0,
                "avg_ttft": round(sum(ttft_times) / len(ttft_times), 2) if ttft_times else 0,
                "avg_generation_time": round(sum(generation_times) / len(generation_times), 2) if generation_times else 0
            }
        else:
            summary = {
                "total_questions": 0,
                "avg_total_time": 0,
                "min_total_time": 0,
                "max_total_time": 0,
                "avg_ttft": 0,
                "avg_generation_time": 0
            }
        
        # Create result document
        result_doc = {
            "test_id": test_id,
            "timestamp": datetime.now().isoformat(),
            "environment": environment_info,
            "config": config,
            "results": results,
            "summary": summary
        }
        
        # Ensure all timing values in results are in seconds (already are, but ensure consistency)
        # Convert any timing values to seconds if needed
        for result in results:
            if 'timings' in result:
                timings = result['timings']
                # All timings are already in seconds from time.perf_counter()
                # Just ensure they're rounded to 3 decimal places
                for key, value in timings.items():
                    if isinstance(value, (int, float)):
                        timings[key] = round(value, 3)
        
        # Save to file
        filename = f"{test_id}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(result_doc, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def load_results(self, test_id: str) -> Optional[Dict]:
        """
        Load results from file
        
        Args:
            test_id: Test ID to load
            
        Returns:
            Result dictionary or None if not found
        """
        filename = f"{test_id}.json"
        filepath = self.output_dir / filename
        
        if not filepath.exists():
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def list_results(self) -> List[str]:
        """
        List all result files
        
        Returns:
            List of test IDs
        """
        result_files = list(self.output_dir.glob("benchmark_*.json"))
        return [f.stem for f in sorted(result_files, reverse=True)]
    
    def save_results_to_csv(
        self,
        all_results: List[Dict],
        filename_prefix: str = "multi_model_benchmark"
    ) -> tuple:
        """
        Save multi-model benchmark results to CSV files
        
        Args:
            all_results: List of result dictionaries, each containing:
                - 'model_name': Model name
                - 'results': List of question results
            filename_prefix: Prefix for output files
            
        Returns:
            Tuple of (detailed_csv_path, summary_csv_path)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        detailed_filename = f"{filename_prefix}_{timestamp}.csv"
        summary_filename = f"{filename_prefix}_summary_{timestamp}.csv"
        
        detailed_path = self.output_dir / detailed_filename
        summary_path = self.output_dir / summary_filename
        
        # Write detailed results CSV
        with open(detailed_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'model_name', 'question_num', 'question', 'complexity',
                't8_embedding_model_loading', 't1_embedding', 't2_vector_search',
                't3_hybrid_search', 't4_prompt_construction',
                't8_llm_model_loading', 't5_ttft', 't6_generation', 't7_total',
                'num_search_results', 'answer_length', 'query_length', 'answer'
            ])
            
            # Data rows
            for model_result in all_results:
                model_name = model_result.get('model_name', 'unknown')
                results = model_result.get('results', [])
                
                for result in results:
                    timings = result.get('timings', {})
                    metadata = result.get('metadata', {})
                    
                    # Escape answer text for CSV (handle quotes and newlines)
                    answer = result.get('answer', '')
                    answer_escaped = answer.replace('"', '""')  # Escape quotes
                    
                    writer.writerow([
                        model_name,
                        result.get('question_num', ''),
                        result.get('question', ''),
                        result.get('complexity', ''),
                        timings.get('t8_embedding_model_loading', 0),
                        timings.get('t1_embedding', 0),
                        timings.get('t2_vector_search', 0),
                        timings.get('t3_hybrid_search', 0),
                        timings.get('t4_prompt_construction', 0),
                        timings.get('t8_llm_model_loading', 0),
                        timings.get('t5_ttft', 0),
                        timings.get('t6_generation', 0),
                        timings.get('t7_total', 0),
                        metadata.get('num_search_results', 0),
                        metadata.get('answer_length', 0),
                        metadata.get('query_length', 0),
                        f'"{answer_escaped}"'  # Wrap in quotes for CSV
                    ])
        
        # Write summary CSV
        with open(summary_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                'model_name', 'total_questions', 'avg_total_time', 'min_total_time',
                'max_total_time', 'avg_ttft', 'avg_generation_time',
                'avg_embedding_time', 'avg_vector_search_time', 'avg_llm_model_loading_time'
            ])
            
            # Summary rows
            for model_result in all_results:
                model_name = model_result.get('model_name', 'unknown')
                results = model_result.get('results', [])
                
                if not results:
                    continue
                
                # Calculate statistics
                total_times = [r['timings'].get('t7_total', 0) for r in results if 'timings' in r]
                ttft_times = [r['timings'].get('t5_ttft', 0) for r in results if 'timings' in r]
                generation_times = [r['timings'].get('t6_generation', 0) for r in results if 'timings' in r]
                embedding_times = [r['timings'].get('t1_embedding', 0) for r in results if 'timings' in r]
                vector_search_times = [r['timings'].get('t2_vector_search', 0) for r in results if 'timings' in r]
                llm_loading_times = [r['timings'].get('t8_llm_model_loading', 0) for r in results if 'timings' in r]
                
                writer.writerow([
                    model_name,
                    len(results),
                    round(sum(total_times) / len(total_times), 2) if total_times else 0,
                    round(min(total_times), 2) if total_times else 0,
                    round(max(total_times), 2) if total_times else 0,
                    round(sum(ttft_times) / len(ttft_times), 2) if ttft_times else 0,
                    round(sum(generation_times) / len(generation_times), 2) if generation_times else 0,
                    round(sum(embedding_times) / len(embedding_times), 2) if embedding_times else 0,
                    round(sum(vector_search_times) / len(vector_search_times), 2) if vector_search_times else 0,
                    round(sum(llm_loading_times) / len(llm_loading_times), 2) if llm_loading_times else 0
                ])
        
        return detailed_path, summary_path
