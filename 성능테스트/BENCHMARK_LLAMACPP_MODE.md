# 벤치마크 시스템에 llama.cpp 직접 사용 모드 추가

## 문제점

### 현재 상황
- **개발 환경**: Ollama 사용
- **배포 환경**: llama.cpp 직접 사용
- **벤치마크**: Ollama만 사용 ❌

### 문제
1. **성능 차이**: Ollama 테스트 결과 ≠ 배포 환경 성능
   - HTTP/IPC 오버헤드 차이
   - 실제 배포 성능 예측 불가능
2. **설정 차이**: Ollama 설정 vs llama.cpp 설정
3. **모델 형식**: Ollama 모델 vs GGUF 파일

### 예상 성능 차이
- **Ollama**: 227초 (현재 측정값)
- **llama.cpp 직접**: 158-195초 (예상, 15-30% 빠름)
- **차이**: 32-67초 (배포 환경이 더 빠름)

## 해결 방안

### 1. 벤치마크 시스템 리팩토링

#### 1.1 BaseLLMClient 인터페이스 사용

현재 벤치마크는 `OllamaClient`를 직접 사용하고 있습니다. 이를 `BaseLLMClient` 인터페이스를 사용하도록 변경합니다.

**현재 코드:**
```python
# src/performance/performance_benchmark.py
from ..llm.ollama_client import OllamaClient

class PerformanceBenchmark:
    def __init__(self, config_manager: ConfigManager):
        self.ollama_client = OllamaClient(...)  # 직접 사용
        self.rag_pipeline = RAGPipeline(
            ollama_client=self.ollama_client,  # OllamaClient 전달
            ...
        )
```

**변경 후:**
```python
# src/performance/performance_benchmark.py
from ..llm.base_llm_client import BaseLLMClient
from ..llm.llm_factory import LLMClientFactory

class PerformanceBenchmark:
    def __init__(self, config_manager: ConfigManager, llm_client: Optional[BaseLLMClient] = None):
        # LLM 클라이언트 생성 (팩토리 사용)
        if llm_client is None:
            self.llm_client = LLMClientFactory.create_client_from_config(self.config)
        else:
            self.llm_client = llm_client
        
        self.rag_pipeline = RAGPipeline(
            llm_client=self.llm_client,  # BaseLLMClient 인터페이스 사용
            ...
        )
```

#### 1.2 설정 기반 모드 선택

벤치마크 설정에서 테스트 모드를 선택할 수 있도록 합니다.

**벤치마크 설정 파일:**
```json
{
  "benchmark_mode": "llamacpp",  // "ollama" 또는 "llamacpp"
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256,
      "n_threads": null,
      "n_gpu_layers": 0
    }
  },
  "rag": {
    "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
    "max_search_results": 3,
    ...
  }
}
```

### 2. 구현 계획

#### 2.1 LLMClientFactory 확장

```python
# src/llm/llm_factory.py
class LLMClientFactory:
    """LLM 클라이언트 팩토리"""
    
    @staticmethod
    def create_client_from_config(config: Dict) -> BaseLLMClient:
        """
        설정 파일에서 LLM 클라이언트 생성
        
        Args:
            config: 설정 딕셔너리
            
        Returns:
            BaseLLMClient 인스턴스
        """
        llm_config = config.get("llm", {})
        mode = llm_config.get("mode", "ollama")
        
        if mode == "ollama":
            ollama_config = llm_config.get("ollama", {})
            return OllamaClient(
                model_name=ollama_config.get("model_name", "qwen2.5:1.5b"),
                base_url=ollama_config.get("base_url", "http://localhost:11434"),
                context_length=ollama_config.get("context_length", 2048),
                check_server=ollama_config.get("check_server", True)
            )
        elif mode == "llamacpp":
            llamacpp_config = llm_config.get("llamacpp", {})
            model_path = llamacpp_config.get("model_path")
            if model_path is None:
                raise ValueError("model_path is required for llama.cpp mode")
            
            return LlamaCppClient(
                model_path=model_path,
                context_length=llamacpp_config.get("context_length", 2048),
                n_threads=llamacpp_config.get("n_threads"),
                n_gpu_layers=llamacpp_config.get("n_gpu_layers", 0)
            )
        else:
            raise ValueError(f"Unknown LLM mode: {mode}")
```

#### 2.2 PerformanceBenchmark 수정

```python
# src/performance/performance_benchmark.py
from ..llm.base_llm_client import BaseLLMClient
from ..llm.llm_factory import LLMClientFactory
from typing import Optional

class PerformanceBenchmark:
    """Performance benchmarking for RAG system"""
    
    def __init__(
        self, 
        config_manager: ConfigManager,
        llm_client: Optional[BaseLLMClient] = None
    ):
        """
        Initialize performance benchmark
        
        Args:
            config_manager: Configuration manager instance
            llm_client: Optional LLM client (None이면 설정에서 생성)
        """
        self.config_manager = config_manager
        self.config = config_manager.load_config()
        
        # Initialize components
        self.embedding_gen = EmbeddingGenerator(
            model_name=self.config.get("embedding_model", "dragonkue/multilingual-e5-small-ko-v2")
        )
        self.chroma_manager = ChromaManager(persist_directory="data/chroma_db")
        self.hybrid_search = HybridSearch(
            vector_search_weight=self.config.get("vector_search_weight", 0.7),
            bm25_weight=self.config.get("bm25_weight", 0.3)
        )
        
        # LLM 클라이언트 생성
        if llm_client is None:
            self.llm_client = LLMClientFactory.create_client_from_config(self.config)
        else:
            self.llm_client = llm_client
        
        self.rag_pipeline = RAGPipeline(
            chroma_manager=self.chroma_manager,
            embedding_generator=self.embedding_gen,
            llm_client=self.llm_client,  # BaseLLMClient 인터페이스 사용
            hybrid_search=self.hybrid_search,
            max_tokens=self.config.get("ollama_max_tokens") or self.config.get("llm", {}).get("llamacpp", {}).get("max_tokens", 256)
        )
        
        # Build BM25 index if needed
        self._build_bm25_index()
        
        # Track model loading
        self._model_loaded = False
        self._embedding_model_loaded = False
    
    def measure_query_performance(self, query_text: str) -> Dict:
        """Measure performance for a single query"""
        timings = {}
        metadata = {}
        
        # T1: 질의 임베딩 생성 시간
        # ... (기존 코드와 동일)
        
        # T4: 프롬프트 구성 시간
        start_t4 = time.perf_counter()
        context_docs = [result['document'] for result in search_results]
        system_prompt = self.rag_pipeline._build_system_prompt()
        # BaseLLMClient 인터페이스에 _build_prompt 메서드 추가 필요
        full_prompt = self.llm_client._build_prompt(query_text, context_docs, system_prompt)
        t4 = time.perf_counter() - start_t4
        timings['t4_prompt_construction'] = round(t4, 3)
        
        # T5, T6: LLM 생성 시간
        start_t5 = time.perf_counter()
        try:
            llm_result = self.llm_client.generate_with_timing(
                prompt=query_text,
                context=context_docs,
                system_prompt=system_prompt,
                max_tokens=self.config.get("ollama_max_tokens") or self.config.get("llm", {}).get("llamacpp", {}).get("max_tokens", 256),
                timeout=self.config.get("ollama_timeout", 600.0),
                **self._get_llm_kwargs()
            )
            
            # Check if this is first LLM call (model loading)
            if not self._model_loaded:
                timings['t8_llm_model_loading'] = max(0, round(llm_result['ttft'] - 2.0, 2))
                self._model_loaded = True
            else:
                timings['t8_llm_model_loading'] = 0.0
            
            timings['t5_ttft'] = round(llm_result['ttft'], 2)
            timings['t6_generation'] = round(llm_result['generation_time'], 2)
            answer = llm_result['response']
            
        except Exception as e:
            # Fallback
            answer = self.llm_client.generate(
                prompt=query_text,
                context=context_docs,
                system_prompt=system_prompt,
                max_tokens=self.config.get("ollama_max_tokens") or self.config.get("llm", {}).get("llamacpp", {}).get("max_tokens", 256)
            )
            t5_end = time.perf_counter()
            timings['t5_ttft'] = round((t5_end - start_t5) * 0.1, 2)
            timings['t6_generation'] = round((t5_end - start_t5) * 0.9, 2)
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
    
    def _get_llm_kwargs(self) -> Dict:
        """LLM 모드에 따른 추가 파라미터 반환"""
        llm_config = self.config.get("llm", {})
        mode = llm_config.get("mode", "ollama")
        
        if mode == "ollama":
            return {
                "keep_alive": self.config.get("keep_alive", "-1"),
                "num_batch": self.config.get("num_batch")
            }
        elif mode == "llamacpp":
            return {}  # llama.cpp는 추가 파라미터 없음
        else:
            return {}
```

#### 2.3 BaseLLMClient에 _build_prompt 메서드 추가

```python
# src/llm/base_llm_client.py
class BaseLLMClient(ABC):
    """LLM 클라이언트 공통 인터페이스"""
    
    def _build_prompt(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        프롬프트 구성 (공통 구현)
        
        Args:
            prompt: 사용자 프롬프트
            context: 컨텍스트 문서 리스트
            system_prompt: 시스템 프롬프트
            
        Returns:
            구성된 전체 프롬프트
        """
        parts = []
        
        if system_prompt:
            parts.append(f"System: {system_prompt}\n\n")
        
        if context:
            parts.append("Context:\n")
            for i, ctx in enumerate(context, 1):
                parts.append(f"[{i}] {ctx}\n")
            parts.append("\n")
        
        parts.append(f"User: {prompt}\n\nAssistant:")
        
        return "".join(parts)
    
    # ... 기존 메서드들
```

#### 2.4 MultiModelBenchmark 수정

```python
# src/performance/multi_model_benchmark.py
class MultiModelBenchmark:
    """Run performance benchmarks across multiple models"""
    
    def __init__(
        self,
        models: Optional[List[str]] = None,
        output_dir: str = "data/benchmark_results",
        base_url: str = "http://localhost:11434",
        benchmark_mode: str = "ollama"  # 추가: "ollama" 또는 "llamacpp"
    ):
        """
        Initialize multi-model benchmark
        
        Args:
            models: List of model names to test
            output_dir: Directory to save results
            base_url: Ollama server base URL (ollama 모드일 때만 사용)
            benchmark_mode: "ollama" or "llamacpp"
        """
        self.models = models or self.DEFAULT_MODELS
        self.output_dir = output_dir
        self.base_url = base_url
        self.benchmark_mode = benchmark_mode
        self.results_manager = ResultsManager(output_dir=output_dir)
        
        # Create config directory for model-specific configs
        self.config_dir = Path("config/benchmark_configs")
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def create_model_config(
        self,
        model_name: str,
        model_path: Optional[str] = None,  # llama.cpp 모드일 때 필요
        context_length: int = 2048,
        max_tokens: int = 256,
        num_batch: int = 512
    ) -> Path:
        """
        Create model-specific benchmark config
        
        Args:
            model_name: Model name (Ollama 모드) 또는 모델 식별자 (llama.cpp 모드)
            model_path: GGUF 모델 파일 경로 (llama.cpp 모드일 때 필수)
            context_length: Context length setting
            max_tokens: Max tokens setting
            num_batch: Num batch setting (Ollama 모드만)
            
        Returns:
            Path to config file
        """
        config_path = self.config_dir / f"{model_name.replace(':', '_').replace('/', '_')}.json"
        
        if self.benchmark_mode == "ollama":
            config = {
                "benchmark_mode": "ollama",
                "llm": {
                    "mode": "ollama",
                    "ollama": {
                        "model_name": model_name,
                        "base_url": self.base_url,
                        "context_length": context_length,
                        "check_server": True
                    }
                },
                "ollama_timeout": 600,
                "ollama_max_tokens": max_tokens,
                "num_batch": num_batch,
                "keep_alive": "-1",
                "max_search_results": 3,
                "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
                "chunk_size": 512,
                "chunk_overlap": 50,
                "vector_search_weight": 0.7,
                "bm25_weight": 0.3
            }
        elif self.benchmark_mode == "llamacpp":
            if model_path is None:
                raise ValueError("model_path is required for llama.cpp mode")
            
            config = {
                "benchmark_mode": "llamacpp",
                "llm": {
                    "mode": "llamacpp",
                    "llamacpp": {
                        "model_path": model_path,
                        "context_length": context_length,
                        "max_tokens": max_tokens,
                        "n_threads": None,
                        "n_gpu_layers": 0
                    }
                },
                "max_search_results": 3,
                "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
                "chunk_size": 512,
                "chunk_overlap": 50,
                "vector_search_weight": 0.7,
                "bm25_weight": 0.3
            }
        else:
            raise ValueError(f"Unknown benchmark mode: {self.benchmark_mode}")
        
        import json
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return config_path
    
    def run_benchmark_for_model(
        self,
        model_name: str,
        model_path: Optional[str] = None,  # llama.cpp 모드일 때 필요
        questions: List[Dict[str, str]] = None,
        context_length: int = 2048,
        max_tokens: int = 256,
        num_batch: int = 512,
        keep_alive: str = "-1"
    ) -> List[Dict]:
        """
        Run benchmark for a single model
        
        Args:
            model_name: Model name or identifier
            model_path: GGUF model file path (required for llama.cpp mode)
            questions: List of questions to test
            context_length: Context length setting
            max_tokens: Max tokens setting
            num_batch: Num batch setting (Ollama mode only)
            keep_alive: Keep alive setting (Ollama mode only)
            
        Returns:
            List of result dictionaries
        """
        # Create model-specific config
        config_path = self.create_model_config(
            model_name=model_name,
            model_path=model_path,
            context_length=context_length,
            max_tokens=max_tokens,
            num_batch=num_batch
        )
        
        # Initialize benchmark with model-specific config
        config_manager = ConfigManager(config_path=str(config_path))
        benchmark = PerformanceBenchmark(config_manager)
        
        # Preload model (Ollama 모드만)
        if self.benchmark_mode == "ollama":
            print(f"  모델 사전 로드 중...")
            benchmark.llm_client.preload_model(keep_alive=keep_alive)
            time.sleep(2)  # Give model time to load
        
        # Run benchmark
        print(f"  벤치마크 실행 중...")
        results = benchmark.run_benchmark(questions, warmup=False)
        
        return results
```

### 3. CLI 명령어 확장

```python
# src/cli/main.py
benchmark_multi_parser.add_argument(
    '--mode',
    type=str,
    choices=['ollama', 'llamacpp'],
    default='ollama',
    help='Benchmark mode: ollama (development) or llamacpp (deployment) (default: ollama)'
)
benchmark_multi_parser.add_argument(
    '--model-path',
    type=str,
    default=None,
    help='GGUF model file path (required for llamacpp mode, can use {model_name} placeholder)'
)

# 실행 시
elif args.command == 'benchmark-multi':
    from ..performance.multi_model_benchmark import MultiModelBenchmark
    
    multi_benchmark = MultiModelBenchmark(
        models=models,
        output_dir=args.output_dir,
        benchmark_mode=args.mode  # 추가
    )
    
    # llama.cpp 모드일 때 모델 경로 매핑
    model_path_map = {}
    if args.mode == 'llamacpp':
        if args.model_path:
            # {model_name} 플레이스홀더 지원
            for model in models:
                model_path_map[model] = args.model_path.replace('{model_name}', model)
        else:
            raise ValueError("--model-path is required for llamacpp mode")
    
    # ... 벤치마크 실행
```

### 4. 사용 예시

#### 4.1 Ollama 모드 (개발 환경)

```bash
# Ollama 모드로 벤치마크 실행
python -m src.cli benchmark-multi \
    --models qwen2.5:1.5b \
    --questions simple \
    --mode ollama
```

#### 4.2 llama.cpp 모드 (배포 환경)

```bash
# llama.cpp 모드로 벤치마크 실행
python -m src.cli benchmark-multi \
    --models qwen2.5:1.5b \
    --questions simple \
    --mode llamacpp \
    --model-path ./models/{model_name}.gguf
```

#### 4.3 두 모드 비교 테스트

```bash
# Ollama 모드 테스트
python -m src.cli benchmark-multi --mode ollama --output-dir results/ollama

# llama.cpp 모드 테스트
python -m src.cli benchmark-multi --mode llamacpp --model-path ./models/{model_name}.gguf --output-dir results/llamacpp
```

### 5. 예상 결과 비교

#### 성능 차이 분석

| 항목 | Ollama 모드 | llama.cpp 모드 | 차이 |
|------|------------|----------------|------|
| **TTFT** | 187초 | 130-160초 | 15-30% 빠름 |
| **생성 시간** | 40초 | 28-35초 | 10-25% 빠름 |
| **전체 시간** | 227초 | 158-195초 | 15-30% 빠름 |
| **HTTP 오버헤드** | 있음 | 없음 | 제거 |
| **IPC 오버헤드** | 있음 | 없음 | 제거 |

### 6. 구현 우선순위

1. **1단계**: BaseLLMClient 인터페이스에 _build_prompt 추가
2. **2단계**: LLMClientFactory.create_client_from_config 구현
3. **3단계**: PerformanceBenchmark 리팩토링 (BaseLLMClient 사용)
4. **4단계**: MultiModelBenchmark에 benchmark_mode 추가
5. **5단계**: CLI에 --mode 옵션 추가
6. **6단계**: 테스트 및 검증

### 7. 예상 개발 시간

- BaseLLMClient 확장: 1시간
- LLMClientFactory 확장: 2시간
- PerformanceBenchmark 리팩토링: 4-6시간
- MultiModelBenchmark 수정: 3-4시간
- CLI 확장: 1-2시간
- 테스트 및 검증: 4-6시간
- **총 예상 시간: 15-21시간**

### 8. 결론

**✅ 배포 환경 성능 정확히 예측 가능**
- llama.cpp 직접 사용 모드로 배포 환경과 동일한 조건에서 테스트
- Ollama 모드와 비교하여 오버헤드 정확히 측정
- 실제 배포 성능 예측 가능

**권장:**
- **개발 중**: Ollama 모드 사용 (쉬운 모델 교체)
- **배포 전**: llama.cpp 모드로 최종 성능 테스트
- **비교 분석**: 두 모드 모두 테스트하여 성능 차이 확인
