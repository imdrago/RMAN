# Ollama 제거 및 llama.cpp 전용 전환 작업 요약

**작업 일시**: 2026-01-14  
**기준 테스트 결과**: `benchmark_20260114_150409.json`

## 작업 개요

프로젝트를 Ollama에서 llama.cpp 전용으로 전환하고, 성능 테스트 결과에 기반한 최적 설정값을 적용했습니다.

## 주요 변경 사항

### 1. 설정 파일 업데이트

**파일**: `config/config.json`

**변경 내용**:
- Ollama 관련 설정 제거 (`ollama_model`, `ollama_base_url`, `ollama_context_length`, `ollama_timeout`, `ollama_max_tokens`)
- 테스트 결과 기반 설정값 적용:
  - `max_search_results`: 1
  - `chunk_size`: 256
  - `chunk_overlap`: 25
  - `llm.mode`: `llamacpp`
  - `llm.llamacpp.context_length`: 4096
  - `llm.llamacpp.max_tokens`: 512
  - `llm.llamacpp.n_gpu_layers`: -1
  - `llm.llamacpp.n_threads`: null (auto)
  - `llm.llamacpp.kv_cache_minimized`: false

### 2. 삭제된 파일

- `src/llm/ollama_client.py` - Ollama 클라이언트 전체 삭제
- `src/performance/multi_model_benchmark.py` - Ollama 전용 다중 모델 벤치마크 삭제
- `src/performance/model_downloader.py` - Ollama 모델 다운로더 삭제

### 3. 수정된 파일

#### `src/llm/llm_factory.py`
- `OllamaClient` import 제거
- `create_client_from_config()`: ollama 모드 분기 제거, 기본 모드를 `llamacpp`로 변경
- `create_client()`: ollama 모드 분기 제거
- 에러 메시지에서 ollama 참조 제거

#### `src/llm/__init__.py`
- `OllamaClient` import 및 export 제거
- 모듈 docstring 업데이트: "Ollama and llama.cpp" → "llama.cpp"

#### `src/performance/performance_benchmark.py`
- `ollama_max_tokens` 참조를 `llamacpp.max_tokens`로 통일
- ollama 관련 kwargs (`keep_alive`, `num_batch`) 제거
- `ollama_timeout` 제거
- ollama 모드 체크 로직 제거
- 주석 업데이트: "supports both Ollama and llama.cpp" → "llama.cpp only"

#### `src/cli/main.py`
- `ollama_max_tokens` 참조를 `llamacpp.max_tokens`로 통일
- `benchmark-multi` 명령어 및 관련 코드 제거
- 주석 업데이트: "supports both Ollama and llama.cpp" → "llama.cpp only"

#### `src/performance/results_manager.py`
- Ollama 버전 체크 코드 제거
- ollama 모드 분기 제거 (`save_results_to_json()`)
- ollama 관련 설정 참조 제거

#### `src/performance/config_manager.py`
- 기본 설정에서 ollama 관련 항목 제거
- llama.cpp 기본 설정 추가
- 검증 로직에서 `ollama_max_tokens` 참조를 `llamacpp.max_tokens`로 변경

#### `requirements.txt`
- `ollama>=0.1.7` 제거
- `llama-cpp-python>=0.2.0` 추가

## 적용된 성능 테스트 설정값

다음 설정값은 `benchmark_20260114_150409.json` 테스트 결과를 기반으로 적용되었습니다:

```json
{
  "max_search_results": 1,
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
  "chunk_size": 256,
  "chunk_overlap": 25,
  "vector_search_weight": 0.7,
  "bm25_weight": 0.3,
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct.Q4_K_M.gguf",
      "context_length": 4096,
      "max_tokens": 512,
      "n_gpu_layers": -1,
      "n_threads": null,
      "kv_cache_minimized": false
    }
  }
}
```

## 성능 테스트 프로세스 유지

성능 테스트 기능은 UI 개발과 독립적으로 유지되며, 다음 방법으로 실행 가능합니다:

### CLI 명령어
```bash
python -m src.cli benchmark --questions simple
```

### Python 스크립트
```bash
python test_llamacpp_benchmark.py
```

### 유지된 파일
- `src/performance/performance_benchmark.py`
- `src/performance/config_manager.py`
- `src/performance/results_manager.py`
- `src/performance/question_sets.py`
- `test_llamacpp_benchmark.py`

## 호환성 및 마이그레이션

### 제거된 기능
- Ollama 서버 연동
- Ollama 모델 다운로드 및 관리
- 다중 모델 벤치마크 (`benchmark-multi` 명령어)

### 유지된 기능
- llama.cpp 기반 LLM 추론
- 성능 벤치마크 테스트
- RAG 파이프라인
- 문서 인덱싱 및 검색

## 다음 단계

1. ✅ Ollama 관련 코드 제거 완료
2. ✅ 설정값 적용 완료
3. ✅ 성능 테스트 프로세스 유지 완료
4. ⏭️ UI 개발 시작 준비 완료

## 참고 사항

- 모든 변경사항은 `benchmark_20260114_150409.json` 테스트 결과를 기반으로 합니다.
- 성능 테스트는 `config/config.json`의 설정을 읽어 실행됩니다.
- UI 개발과 독립적으로 성능 테스트를 계속 실행할 수 있습니다.
