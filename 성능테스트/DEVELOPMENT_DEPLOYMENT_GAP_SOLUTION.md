# 개발/배포 환경 GAP 해결 방안

## 질문 1: llama.cpp 사용 시 Mac 배포 문제

### 1.1 Mac 배포 호환성

#### ✅ llama-cpp-python의 Mac 지원
- **macOS 지원**: ✅ 완전 지원
- **아키텍처**: 
  - Apple Silicon (M1/M2/M3): `arm64` ✅
  - Intel Mac: `x86_64` ✅
- **Metal GPU 가속**: Apple Silicon에서 지원 ✅

#### 설치 방법 (Mac)
```bash
# Apple Silicon (M1/M2/M3) - Metal 가속 지원
CMAKE_ARGS="-DGGML_METAL=on" pip install llama-cpp-python --no-cache-dir

# Intel Mac
pip install llama-cpp-python
```

### 1.2 배포 시 고려사항

#### 플랫폼별 바이너리
- **Windows**: `x86_64` 바이너리 필요
- **macOS (Intel)**: `x86_64` 바이너리 필요
- **macOS (Apple Silicon)**: `arm64` 바이너리 필요
- **Linux**: `x86_64`, `aarch64` 바이너리 필요

#### 해결 방안
1. **플랫폼별 빌드**: 각 플랫폼에서 빌드된 바이너리 포함
2. **PyInstaller/컴파일**: 플랫폼별 실행 파일 생성
3. **동적 설치**: 배포 시 플랫폼 감지 후 적절한 바이너리 설치

### 1.3 결론
**✅ Mac 배포 문제 없음**
- llama-cpp-python은 Mac을 완전히 지원
- Apple Silicon에서 Metal 가속으로 성능 향상 가능
- 플랫폼별 바이너리만 포함하면 됨

---

## 질문 2: 현재 CPU 환경 설정값 정리

### 2.1 현재 설정값 (config.json 기준)

#### LLM 추론 설정
```json
{
  "ollama_model": "qwen2.5:1.5b",
  "ollama_base_url": "http://localhost:11434",
  "ollama_context_length": 8192,  // ⚠️ 벤치마크에서는 2048 사용
  "ollama_timeout": 600,
  "ollama_max_tokens": 512,  // ⚠️ 벤치마크에서는 256 사용
  "max_search_results": 3
}
```

#### 벤치마크 최적화 설정 (실제 적용값)
```json
{
  "ollama_context_length": 2048,  // 8192 → 2048 (75% 감소)
  "ollama_max_tokens": 256,       // 512 → 256 (50% 감소)
  "num_batch": 512,               // 배치 크기 증가
  "keep_alive": "-1"              // 모델 메모리 상주
}
```

#### RAG 파이프라인 설정
```json
{
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
  "chunk_size": 512,
  "chunk_overlap": 50,
  "vector_search_weight": 0.7,
  "bm25_weight": 0.3,
  "max_search_results": 3
}
```

### 2.2 설정값 상세 설명

| 설정 항목 | 현재 값 | 최적화 값 | 목적 | 성능 영향 |
|-----------|---------|----------|------|----------|
| **ollama_context_length** | 8192 | 2048 | 컨텍스트 길이 제한 | TTFT 10-20% 감소 |
| **ollama_max_tokens** | 512 | 256 | 최대 생성 토큰 수 | 생성 시간 20-30% 감소 |
| **num_batch** | 기본값 | 512 | 배치 처리 크기 | 추론 속도 향상 |
| **keep_alive** | 없음 | "-1" | 모델 메모리 상주 | 로딩 시간 제거 |
| **max_search_results** | 3 | 3 | 검색 결과 수 | 프롬프트 길이 결정 |

### 2.3 성능 최적화 설정 요약

#### 적용된 최적화
- ✅ **Context Length**: 8192 → 2048 (75% 감소)
- ✅ **Max Tokens**: 512 → 256 (50% 감소)
- ✅ **Keep Alive**: "-1" (무한 상주)
- ✅ **Num Batch**: 512 (배치 크기 증가)

#### 예상 성능 개선
- **TTFT**: 187초 → 130-160초 (15-30% 개선)
- **생성 시간**: 40초 → 28-35초 (10-25% 개선)
- **전체 시간**: 227초 → 158-195초 (15-30% 개선)

---

## 질문 3: 개발/배포 환경 GAP 극복 방안

### 3.1 문제 상황

#### 현재 구조
```
개발 환경:
  Python App → Ollama (HTTP) → llama.cpp
  - 모델 관리 자동화
  - 쉬운 모델 교체
  - 서버 기반

배포 환경:
  Python App → llama.cpp (직접)
  - 모델 파일 직접 포함
  - 통합 배포
  - 서버 불필요
```

#### GAP 문제점
1. **API 차이**: Ollama API vs llama.cpp 직접 호출
2. **모델 형식**: Ollama 모델 vs GGUF 파일
3. **설정 관리**: 다른 설정 방식
4. **에러 처리**: 다른 에러 처리 방식

### 3.2 해결 방안: 추상화 레이어 패턴

#### 아키텍처 설계

```
┌─────────────────────────────────────┐
│         RAG Pipeline                │
│    (공통 인터페이스 사용)            │
└──────────────┬──────────────────────┘
               │
       ┌───────┴────────┐
       │                │
┌──────▼──────┐  ┌──────▼──────────┐
│ LLMClient   │  │ LLMClient       │
│ (Interface) │  │ (Interface)     │
└──────┬──────┘  └──────┬──────────┘
       │                │
┌──────▼──────┐  ┌──────▼──────────┐
│ OllamaClient│  │ LlamaCppClient  │
│ (개발용)    │  │ (배포용)        │
└─────────────┘  └─────────────────┘
```

### 3.3 구현 방안

#### 3.3.1 공통 인터페이스 정의

```python
# src/llm/base_llm_client.py
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class BaseLLMClient(ABC):
    """LLM 클라이언트 공통 인터페이스"""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """텍스트 생성"""
        pass
    
    @abstractmethod
    def generate_with_timing(
        self,
        prompt: str,
        context: Optional[List[str]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict:
        """타이밍 정보와 함께 텍스트 생성"""
        pass
    
    @abstractmethod
    def preload_model(self, **kwargs) -> bool:
        """모델 사전 로드"""
        pass
    
    @abstractmethod
    def unload_model(self) -> bool:
        """모델 언로드"""
        pass
```

#### 3.3.2 Ollama 구현 (개발용)

```python
# src/llm/ollama_client.py
from .base_llm_client import BaseLLMClient
from ollama import Client

class OllamaClient(BaseLLMClient):
    """Ollama 클라이언트 (개발 환경용)"""
    
    def __init__(self, model_name: str = "qwen2.5:1.5b", 
                 base_url: str = "http://localhost:11434",
                 context_length: int = 2048):
        self.model_name = model_name
        self.client = Client(host=base_url)
        self.context_length = context_length
    
    def generate(self, prompt: str, context: Optional[List[str]] = None,
                 system_prompt: Optional[str] = None,
                 temperature: float = 0.7,
                 max_tokens: Optional[int] = None,
                 keep_alive: Optional[str] = None,
                 num_batch: Optional[int] = None,
                 **kwargs) -> str:
        # 기존 Ollama 구현
        ...
    
    def generate_with_timing(self, ...) -> Dict:
        # 기존 Ollama 구현
        ...
    
    def preload_model(self, keep_alive: str = "-1", **kwargs) -> bool:
        # 기존 Ollama 구현
        ...
    
    def unload_model(self) -> bool:
        # 기존 Ollama 구현
        ...
```

#### 3.3.3 llama.cpp 구현 (배포용)

```python
# src/llm/llamacpp_client.py
from .base_llm_client import BaseLLMClient
from llama_cpp import Llama
from typing import List, Dict, Optional
import time

class LlamaCppClient(BaseLLMClient):
    """llama.cpp 클라이언트 (배포 환경용)"""
    
    def __init__(self, model_path: str, context_length: int = 2048,
                 n_threads: Optional[int] = None,
                 n_gpu_layers: int = 0):
        """
        Args:
            model_path: GGUF 모델 파일 경로
            context_length: 컨텍스트 길이
            n_threads: CPU 스레드 수 (None이면 자동)
            n_gpu_layers: GPU 레이어 수 (0이면 CPU만 사용)
        """
        self.model_path = model_path
        self.context_length = context_length
        self.llm = Llama(
            model_path=model_path,
            n_ctx=context_length,
            n_threads=n_threads,
            n_gpu_layers=n_gpu_layers,
            verbose=False
        )
        self._model_loaded = True
    
    def _build_prompt(self, prompt: str, context: Optional[List[str]] = None,
                     system_prompt: Optional[str] = None) -> str:
        """프롬프트 구성 (Ollama와 동일한 형식)"""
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
    
    def generate(self, prompt: str, context: Optional[List[str]] = None,
                 system_prompt: Optional[str] = None,
                 temperature: float = 0.7,
                 max_tokens: Optional[int] = None,
                 **kwargs) -> str:
        """텍스트 생성"""
        full_prompt = self._build_prompt(prompt, context, system_prompt)
        
        response = self.llm(
            full_prompt,
            max_tokens=max_tokens or 256,
            temperature=temperature,
            stop=["User:", "System:"],
            echo=False
        )
        
        return response['choices'][0]['text'].strip()
    
    def generate_with_timing(self, prompt: str, 
                            context: Optional[List[str]] = None,
                            system_prompt: Optional[str] = None,
                            temperature: float = 0.7,
                            max_tokens: Optional[int] = None,
                            **kwargs) -> Dict:
        """타이밍 정보와 함께 텍스트 생성"""
        full_prompt = self._build_prompt(prompt, context, system_prompt)
        
        start_total = time.perf_counter()
        first_token_time = None
        last_token_time = None
        response_text = ""
        
        # 스트리밍 생성
        stream = self.llm(
            full_prompt,
            max_tokens=max_tokens or 256,
            temperature=temperature,
            stop=["User:", "System:"],
            echo=False,
            stream=True
        )
        
        for chunk in stream:
            if first_token_time is None:
                first_token_time = time.perf_counter()
            
            if 'choices' in chunk and len(chunk['choices']) > 0:
                delta = chunk['choices'][0].get('delta', {})
                if 'content' in delta:
                    response_text += delta['content']
            
            last_token_time = time.perf_counter()
        
        if first_token_time is None:
            first_token_time = start_total
            last_token_time = start_total
        
        ttft = first_token_time - start_total
        generation_time = last_token_time - first_token_time
        total_time = last_token_time - start_total
        
        return {
            'response': response_text.strip(),
            'ttft': round(ttft, 3),
            'generation_time': round(generation_time, 3),
            'total_time': round(total_time, 3)
        }
    
    def preload_model(self, **kwargs) -> bool:
        """모델 사전 로드 (이미 로드됨)"""
        return self._model_loaded
    
    def unload_model(self) -> bool:
        """모델 언로드 (llama.cpp는 자동 관리)"""
        # llama.cpp는 자동으로 메모리 관리
        return True
```

#### 3.3.4 팩토리 패턴으로 클라이언트 생성

```python
# src/llm/llm_factory.py
from typing import Optional
from .base_llm_client import BaseLLMClient
from .ollama_client import OllamaClient
from .llamacpp_client import LlamaCppClient
import os

class LLMClientFactory:
    """LLM 클라이언트 팩토리"""
    
    @staticmethod
    def create_client(
        mode: Optional[str] = None,
        model_name: Optional[str] = None,
        model_path: Optional[str] = None,
        context_length: int = 2048,
        **kwargs
    ) -> BaseLLMClient:
        """
        LLM 클라이언트 생성
        
        Args:
            mode: "ollama" 또는 "llamacpp" (None이면 환경 변수 확인)
            model_name: Ollama 모델 이름 (Ollama 모드)
            model_path: GGUF 모델 파일 경로 (llama.cpp 모드)
            context_length: 컨텍스트 길이
            **kwargs: 추가 옵션
        """
        # 환경 변수로 모드 결정
        if mode is None:
            mode = os.getenv("LLM_MODE", "ollama")  # 기본값: ollama
        
        if mode == "ollama":
            return OllamaClient(
                model_name=model_name or "qwen2.5:1.5b",
                context_length=context_length,
                **kwargs
            )
        elif mode == "llamacpp":
            if model_path is None:
                raise ValueError("model_path is required for llama.cpp mode")
            return LlamaCppClient(
                model_path=model_path,
                context_length=context_length,
                **kwargs
            )
        else:
            raise ValueError(f"Unknown mode: {mode}")
```

#### 3.3.5 RAG Pipeline 수정

```python
# src/llm/rag_pipeline.py
from .llm_factory import LLMClientFactory
from .base_llm_client import BaseLLMClient

class RAGPipeline:
    """Complete RAG pipeline: retrieval + generation"""
    
    def __init__(
        self,
        chroma_manager: ChromaManager,
        embedding_generator: EmbeddingGenerator,
        llm_client: Optional[BaseLLMClient] = None,  # 변경: OllamaClient → BaseLLMClient
        hybrid_search: Optional[HybridSearch] = None,
        max_tokens: int = 256
    ):
        """
        Initialize RAG pipeline
        
        Args:
            llm_client: LLM 클라이언트 (None이면 팩토리로 생성)
        """
        self.chroma_manager = chroma_manager
        self.embedding_generator = embedding_generator
        self.hybrid_search = hybrid_search
        self.max_tokens = max_tokens
        
        # LLM 클라이언트 생성 (없으면 팩토리로)
        if llm_client is None:
            self.llm_client = LLMClientFactory.create_client()
        else:
            self.llm_client = llm_client
    
    def query(self, query_text: str, n_results: int = 3, 
              include_citations: bool = True) -> Dict:
        # 기존 구현과 동일 (llm_client만 사용)
        ...
        
        # LLM 호출 (인터페이스 동일)
        answer = self.llm_client.generate(
            prompt=query_text,
            context=context_docs,
            system_prompt=system_prompt,
            max_tokens=self.max_tokens
        )
        ...
```

### 3.4 설정 관리 통합

#### 3.4.1 통합 설정 파일

```json
// config/config.json
{
  "llm": {
    "mode": "ollama",  // "ollama" 또는 "llamacpp"
    "ollama": {
      "model_name": "qwen2.5:1.5b",
      "base_url": "http://localhost:11434",
      "context_length": 2048,
      "max_tokens": 256,
      "keep_alive": "-1",
      "num_batch": 512
    },
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256,
      "n_threads": null,  // null이면 자동
      "n_gpu_layers": 0   // 0이면 CPU만 사용
    }
  },
  "rag": {
    "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
    "chunk_size": 512,
    "chunk_overlap": 50,
    "vector_search_weight": 0.7,
    "bm25_weight": 0.3,
    "max_search_results": 3
  }
}
```

#### 3.4.2 설정 로더

```python
# src/config/config_loader.py
import json
from pathlib import Path
from typing import Dict, Optional

class ConfigLoader:
    """통합 설정 로더"""
    
    @staticmethod
    def load_config(config_path: str = "config/config.json") -> Dict:
        """설정 파일 로드"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def get_llm_config(config: Dict) -> Dict:
        """LLM 설정 추출"""
        llm_config = config.get("llm", {})
        mode = llm_config.get("mode", "ollama")
        
        if mode == "ollama":
            return llm_config.get("ollama", {})
        elif mode == "llamacpp":
            return llm_config.get("llamacpp", {})
        else:
            raise ValueError(f"Unknown LLM mode: {mode}")
```

### 3.5 배포 시나리오

#### 3.5.1 개발 환경
```bash
# 환경 변수 설정
export LLM_MODE=ollama

# 또는 config.json에서
{
  "llm": {
    "mode": "ollama",
    ...
  }
}

# 실행
python -m src.cli query "질문"
```

#### 3.5.2 배포 환경
```bash
# 환경 변수 설정
export LLM_MODE=llamacpp

# 또는 config.json에서
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      ...
    }
  }
}

# 실행 (Ollama 서버 불필요)
python -m src.cli query "질문"
```

### 3.6 모델 파일 관리

#### 3.6.1 개발 환경
- Ollama 모델 자동 관리
- `ollama pull` 명령으로 다운로드
- 모델 이름으로 참조

#### 3.6.2 배포 환경
- GGUF 모델 파일 직접 포함
- 배포 패키지에 모델 파일 포함
- 상대 경로로 참조

#### 배포 패키지 구조
```
dist/
├── app/
│   ├── src/
│   ├── models/
│   │   └── qwen2.5-1.5b.gguf
│   └── config/
│       └── config.json
└── requirements.txt
```

### 3.7 마이그레이션 가이드

#### 단계별 전환
1. **1단계**: BaseLLMClient 인터페이스 정의
2. **2단계**: OllamaClient를 BaseLLMClient 상속으로 변경
3. **3단계**: LlamaCppClient 구현
4. **4단계**: LLMClientFactory 구현
5. **5단계**: RAGPipeline 수정 (팩토리 사용)
6. **6단계**: 설정 파일 통합
7. **7단계**: 테스트 (개발/배포 환경 모두)

### 3.8 장점

#### ✅ 개발/배포 환경 분리
- 개발: Ollama 사용 (쉬운 모델 교체)
- 배포: llama.cpp 직접 사용 (통합 배포)

#### ✅ 코드 재사용
- RAG Pipeline 코드 변경 없음
- 공통 인터페이스로 추상화

#### ✅ 테스트 용이성
- Mock 객체로 단위 테스트 가능
- 개발/배포 환경 모두 테스트 가능

#### ✅ 유지보수 용이성
- 인터페이스만 유지하면 구현 변경 가능
- 새로운 LLM 백엔드 추가 용이

### 3.9 결론

**✅ GAP 완전 해결 가능**
- 추상화 레이어로 개발/배포 환경 통합
- 코드 변경 최소화
- 설정으로 환경 전환 가능

**구현 우선순위:**
1. BaseLLMClient 인터페이스 정의
2. OllamaClient 리팩토링
3. LlamaCppClient 구현
4. 팩토리 패턴 적용
5. 설정 통합

**예상 개발 시간:**
- 인터페이스 정의: 2시간
- LlamaCppClient 구현: 8-12시간
- 통합 및 테스트: 6-8시간
- **총 예상 시간: 16-22시간**
