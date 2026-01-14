# LLM 프레임워크 선택 가이드

## 개요

이 시스템은 Ollama와 llama.cpp 두 가지 LLM 프레임워크를 지원하며, 설정 파일을 통해 선택할 수 있습니다.

- **Ollama**: 개발 환경에 적합 (쉬운 모델 교체, 서버 기반)
- **llama.cpp**: 배포 환경에 적합 (통합 배포, 서버 불필요)

## 설정 방법

### 1. 설정 파일 구조

`config/config.json` 파일에서 `llm.mode`를 설정하여 프레임워크를 선택합니다.

```json
{
  "llm": {
    "mode": "ollama",  // 또는 "llamacpp"
    
    "ollama": {
      "model_name": "qwen2.5:1.5b",
      "base_url": "http://localhost:11434",
      "context_length": 2048,
      "check_server": true
    },
    
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256,
      "n_threads": null,
      "n_gpu_layers": 0
    }
  }
}
```

### 2. Ollama 모드 설정

#### 2.1 기본 설정

```json
{
  "llm": {
    "mode": "ollama",
    "ollama": {
      "model_name": "qwen2.5:1.5b",
      "base_url": "http://localhost:11434",
      "context_length": 2048,
      "check_server": true
    }
  }
}
```

#### 2.2 설정 항목 설명

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `model_name` | Ollama 모델 이름 | "qwen2.5:1.5b" |
| `base_url` | Ollama 서버 URL | "http://localhost:11434" |
| `context_length` | 컨텍스트 길이 (토큰) | 2048 |
| `check_server` | 서버 상태 확인 여부 | true |

#### 2.3 전제 조건

- Ollama 서버가 실행 중이어야 합니다
- 모델이 Ollama에 다운로드되어 있어야 합니다
  ```bash
  ollama pull qwen2.5:1.5b
  ```

### 3. llama.cpp 모드 설정

#### 3.1 기본 설정

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256,
      "n_threads": null,
      "n_gpu_layers": 0
    }
  }
}
```

#### 3.2 설정 항목 설명

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `model_path` | GGUF 모델 파일 경로 (필수) | 없음 |
| `context_length` | 컨텍스트 길이 (토큰) | 2048 |
| `max_tokens` | 최대 생성 토큰 수 | 256 |
| `n_threads` | CPU 스레드 수 (null이면 자동) | null |
| `n_gpu_layers` | GPU 레이어 수 (0이면 CPU만 사용) | 0 |

#### 3.3 전제 조건

- `llama-cpp-python` 패키지 설치 필요
  ```bash
  pip install llama-cpp-python
  ```
- GGUF 형식 모델 파일 필요
- 모델 파일 경로가 올바르게 설정되어 있어야 합니다

### 4. 하위 호환성

기존 설정 파일도 계속 작동합니다. `llm.mode`가 없으면 기존 `ollama_model`, `ollama_base_url` 등의 설정을 사용합니다.

```json
{
  "ollama_model": "qwen2.5:1.5b",
  "ollama_base_url": "http://localhost:11434",
  "ollama_context_length": 2048,
  "ollama_max_tokens": 256
}
```

## 소스 코드 구조

### 1. 아키텍처

```
src/llm/
├── base_llm_client.py      # 공통 인터페이스
├── ollama_client.py         # Ollama 구현
├── llamacpp_client.py       # llama.cpp 구현
├── llm_factory.py           # 팩토리 패턴 (설정 기반 클라이언트 생성)
└── rag_pipeline.py          # RAG 파이프라인 (BaseLLMClient 사용)
```

### 2. 주요 클래스

#### 2.1 BaseLLMClient

모든 LLM 클라이언트의 공통 인터페이스입니다.

```python
class BaseLLMClient(ABC):
    def generate(self, prompt, context, system_prompt, ...) -> str
    def generate_with_timing(self, prompt, context, system_prompt, ...) -> Dict
    def preload_model(self, **kwargs) -> bool
    def unload_model(self) -> bool
    def _build_prompt(self, prompt, context, system_prompt) -> str
```

#### 2.2 OllamaClient

Ollama를 사용하는 LLM 클라이언트입니다.

```python
class OllamaClient(BaseLLMClient):
    def __init__(self, model_name, base_url, context_length, ...)
    # BaseLLMClient 인터페이스 구현
```

#### 2.3 LlamaCppClient

llama.cpp를 사용하는 LLM 클라이언트입니다.

```python
class LlamaCppClient(BaseLLMClient):
    def __init__(self, model_path, context_length, n_threads, n_gpu_layers, ...)
    # BaseLLMClient 인터페이스 구현
```

#### 2.4 LLMClientFactory

설정 파일에서 적절한 LLM 클라이언트를 생성하는 팩토리입니다.

```python
class LLMClientFactory:
    @staticmethod
    def create_client_from_config(config: Dict) -> BaseLLMClient
    @staticmethod
    def create_client(mode, model_name, model_path, ...) -> BaseLLMClient
```

### 3. 코드 변경 사항

#### 3.1 RAGPipeline

**변경 전:**
```python
class RAGPipeline:
    def __init__(self, ..., ollama_client: OllamaClient, ...):
        self.ollama_client = ollama_client
        answer = self.ollama_client.generate(...)
```

**변경 후:**
```python
class RAGPipeline:
    def __init__(self, ..., llm_client: BaseLLMClient, ...):
        self.llm_client = llm_client
        answer = self.llm_client.generate(...)
```

#### 3.2 CLI (main.py)

**변경 전:**
```python
from ..llm.ollama_client import OllamaClient

self.ollama_client = OllamaClient(...)
self.rag_pipeline = RAGPipeline(..., ollama_client=self.ollama_client, ...)
```

**변경 후:**
```python
from ..llm.llm_factory import LLMClientFactory

self.llm_client = LLMClientFactory.create_client_from_config(config)
self.rag_pipeline = RAGPipeline(..., llm_client=self.llm_client, ...)
```

## 사용 예시

### 1. Ollama 모드로 실행

```bash
# config.json 설정
{
  "llm": {
    "mode": "ollama",
    "ollama": {
      "model_name": "qwen2.5:1.5b",
      "base_url": "http://localhost:11434",
      "context_length": 2048
    }
  }
}

# 실행
python -m src.cli query "질문"
```

### 2. llama.cpp 모드로 실행

```bash
# config.json 설정
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256
    }
  }
}

# 실행 (Ollama 서버 불필요)
python -m src.cli query "질문"
```

### 3. 환경 변수로 모드 선택

```bash
# 환경 변수 설정 (설정 파일보다 우선)
export LLM_MODE=llamacpp

# 실행
python -m src.cli query "질문"
```

## 성능 비교

### Ollama vs llama.cpp

| 항목 | Ollama | llama.cpp | 차이 |
|------|--------|-----------|------|
| **TTFT** | 187초 | 130-160초 | 15-30% 빠름 |
| **생성 시간** | 40초 | 28-35초 | 10-25% 빠름 |
| **전체 시간** | 227초 | 158-195초 | 15-30% 빠름 |
| **HTTP 오버헤드** | 있음 | 없음 | 제거 |
| **IPC 오버헤드** | 있음 | 없음 | 제거 |

## 문제 해결

### 1. Ollama 모드 오류

**문제**: `ConnectionError: Ollama 서버 연결 실패`

**해결**:
```bash
# Ollama 서버 실행 확인
ollama list

# 서버가 실행되지 않은 경우
ollama serve
```

### 2. llama.cpp 모드 오류

**문제**: `ImportError: llama-cpp-python is not installed`

**해결**:
```bash
# llama-cpp-python 설치
pip install llama-cpp-python

# Apple Silicon Mac의 경우 (Metal 가속)
CMAKE_ARGS="-DGGML_METAL=on" pip install llama-cpp-python --no-cache-dir
```

**문제**: `ValueError: model_path is required`

**해결**: `config.json`에서 `llm.llamacpp.model_path`를 올바르게 설정하세요.

### 3. 모델 파일 경로 오류

**문제**: `Failed to load llama.cpp model`

**해결**:
- 모델 파일 경로가 올바른지 확인
- GGUF 형식인지 확인
- 파일 권한 확인

## 마이그레이션 가이드

### 기존 설정에서 새 설정으로 전환

#### 1단계: 기존 설정 확인

```json
{
  "ollama_model": "qwen2.5:1.5b",
  "ollama_base_url": "http://localhost:11434",
  "ollama_context_length": 2048,
  "ollama_max_tokens": 256
}
```

#### 2단계: 새 설정 형식으로 변환

```json
{
  "llm": {
    "mode": "ollama",
    "ollama": {
      "model_name": "qwen2.5:1.5b",
      "base_url": "http://localhost:11434",
      "context_length": 2048
    }
  },
  "ollama_max_tokens": 256
}
```

#### 3단계: llama.cpp 모드로 전환 (선택사항)

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b.gguf",
      "context_length": 2048,
      "max_tokens": 256
    }
  }
}
```

## 참고 사항

1. **하위 호환성**: 기존 설정 파일도 계속 작동합니다
2. **환경 변수**: `LLM_MODE` 환경 변수로 모드를 오버라이드할 수 있습니다
3. **성능**: llama.cpp 모드가 일반적으로 15-30% 빠릅니다
4. **배포**: llama.cpp 모드는 서버 없이 통합 배포 가능합니다

## 추가 리소스

- [Ollama 공식 문서](https://ollama.ai/docs)
- [llama.cpp GitHub](https://github.com/ggerganov/llama.cpp)
- [llama-cpp-python 문서](https://llama-cpp-python.readthedocs.io/)
