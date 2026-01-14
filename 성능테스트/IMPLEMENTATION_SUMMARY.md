# LLM 프레임워크 선택 기능 구현 완료

## 구현 완료 사항

### 1. ✅ Ollama와 llama.cpp 선택 기능

설정 파일(`config/config.json`)에서 `llm.mode`를 설정하여 Ollama 또는 llama.cpp를 선택할 수 있습니다.

### 2. ✅ 설정 기반 자동 구동

설정에 따라 자동으로 해당 프레임워크를 사용하여 구동됩니다.

### 3. ✅ 소스 코드 정리

- 추상화 레이어 패턴 적용
- 공통 인터페이스로 통합
- 팩토리 패턴으로 클라이언트 생성

### 4. ✅ 문서 작성

- 설정 방법 가이드 (`LLM_FRAMEWORK_SELECTION_GUIDE.md`)
- 구현 요약 문서 (`IMPLEMENTATION_SUMMARY.md`)

## 생성/수정된 파일

### 새로 생성된 파일

1. **`src/llm/base_llm_client.py`**
   - LLM 클라이언트 공통 인터페이스
   - 모든 LLM 클라이언트가 상속받는 기본 클래스

2. **`src/llm/llamacpp_client.py`**
   - llama.cpp를 사용하는 LLM 클라이언트
   - 배포 환경용 구현

3. **`src/llm/llm_factory.py`**
   - 설정 파일에서 적절한 LLM 클라이언트를 생성하는 팩토리
   - `create_client_from_config()` 메서드 제공

4. **`config/config.example.json`**
   - 설정 파일 예시
   - Ollama와 llama.cpp 모드 설정 예시 포함

5. **`LLM_FRAMEWORK_SELECTION_GUIDE.md`**
   - 설정 방법 상세 가이드
   - 사용 예시 및 문제 해결 가이드

6. **`IMPLEMENTATION_SUMMARY.md`**
   - 구현 완료 요약 (이 문서)

### 수정된 파일

1. **`src/llm/ollama_client.py`**
   - `BaseLLMClient` 상속으로 변경
   - 중복된 `_build_prompt` 메서드 제거 (부모 클래스 사용)

2. **`src/llm/rag_pipeline.py`**
   - `ollama_client: OllamaClient` → `llm_client: BaseLLMClient`로 변경
   - 인터페이스 기반으로 동작

3. **`src/cli/main.py`**
   - `OllamaClient` 직접 생성 → `LLMClientFactory.create_client_from_config()` 사용
   - 설정 파일 기반으로 자동 선택

4. **`src/llm/__init__.py`**
   - 새로운 클래스들 export 추가

## 아키텍처 변경

### 변경 전

```
RAGPipeline
    ↓
OllamaClient (직접 의존)
```

### 변경 후

```
RAGPipeline
    ↓
BaseLLMClient (인터페이스)
    ↓
┌─────────────┬──────────────┐
│OllamaClient │LlamaCppClient│
└─────────────┴──────────────┘
         ↑
LLMClientFactory (설정 기반 생성)
```

## 설정 방법

### Ollama 모드 (기본값)

```json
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
```

### llama.cpp 모드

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

## 사용 방법

### 1. 설정 파일 수정

`config/config.json` 파일을 열고 `llm.mode`를 설정합니다.

### 2. 실행

설정 변경 후 바로 사용 가능합니다:

```bash
python -m src.cli query "질문"
```

### 3. 환경 변수로 오버라이드 (선택사항)

```bash
export LLM_MODE=llamacpp
python -m src.cli query "질문"
```

## 하위 호환성

기존 설정 파일도 계속 작동합니다:

```json
{
  "ollama_model": "qwen2.5:1.5b",
  "ollama_base_url": "http://localhost:11434",
  "ollama_context_length": 2048
}
```

`llm.mode`가 없으면 자동으로 Ollama 모드로 동작합니다.

## 주요 개선 사항

1. **유연성**: 설정만 변경하면 프레임워크 전환 가능
2. **확장성**: 새로운 LLM 백엔드 추가 용이
3. **테스트 용이성**: Mock 객체로 단위 테스트 가능
4. **유지보수성**: 인터페이스 기반으로 코드 변경 최소화

## 다음 단계

1. **벤치마크 시스템 업데이트**: `BENCHMARK_LLAMACPP_MODE.md` 참고
2. **성능 테스트**: 두 모드 모두 테스트하여 성능 차이 확인
3. **배포 준비**: llama.cpp 모드로 최종 배포 테스트

## 참고 문서

- **설정 가이드**: `LLM_FRAMEWORK_SELECTION_GUIDE.md`
- **벤치마크 모드**: `BENCHMARK_LLAMACPP_MODE.md`
- **개발/배포 GAP 해결**: `DEVELOPMENT_DEPLOYMENT_GAP_SOLUTION.md`
