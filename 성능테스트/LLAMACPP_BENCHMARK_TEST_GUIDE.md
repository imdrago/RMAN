# llama.cpp 성능 테스트 실행 가이드

## 빠른 시작 가이드

### 1. 수동 작업 체크리스트

#### ✅ 필수 작업

1. **llama-cpp-python 설치**
   ```powershell
   pip install llama-cpp-python
   ```

2. **GGUF 모델 다운로드**
   - 모델: `kanana-nano-2.1b-instruct-Q4_K_M.gguf`
   - 다운로드 위치: https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
   - 저장 위치: `models/kanana-nano-2.1b-instruct-Q4_K_M.gguf`

3. **설정 파일 수정**
   - `config/config.json`에서 `llm.mode`를 `"llamacpp"`로 설정
   - `model_path`를 올바르게 설정

#### 📝 선택 작업

- 백그라운드 프로그램 종료
- 전원 설정을 고성능 모드로 변경
- 메모리 정리

### 2. 설정 파일 예시

**`config/config.json` (2코어 CPU 최적화):**

```json
{
  "dedicated_folder": "",
  
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 1024,
      "max_tokens": 128,
      "n_threads": 2,
      "n_gpu_layers": 0
    }
  },
  
  "ollama_context_length": 1024,
  "ollama_max_tokens": 128,
  "ollama_timeout": 600,
  
  "max_search_results": 3,
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
  "chunk_size": 512,
  "chunk_overlap": 50,
  "vector_search_weight": 0.7,
  "bm25_weight": 0.3
}
```

### 3. 테스트 실행 방법

#### 방법 1: CLI 명령어 사용

```powershell
# 간단한 질문 5개로 테스트
python -m src.cli benchmark --questions simple
```

#### 방법 2: Python 스크립트 직접 실행

```python
# test_llamacpp.py
from src.performance.performance_benchmark import PerformanceBenchmark
from src.performance.config_manager import ConfigManager
from src.performance.question_sets import QuestionSets
from src.performance.results_manager import ResultsManager

# 설정 로드
config_manager = ConfigManager(config_path="config/config.json")
benchmark = PerformanceBenchmark(config_manager)

# 간단한 질문 5개 가져오기
questions = QuestionSets.get_questions_by_complexity("simple")

print(f"\n{'='*60}")
print(f"llama.cpp 성능 테스트 시작")
print(f"{'='*60}")
print(f"질문 수: {len(questions)}")
print(f"모드: llama.cpp")
print(f"{'='*60}\n")

# 벤치마크 실행
results = benchmark.run_benchmark(questions, warmup=True)

# 결과 저장
results_manager = ResultsManager(output_dir="data/benchmark_results")
env_info = results_manager.collect_environment_info()
test_id = results_manager.generate_test_id()

# JSON 저장
json_path = results_manager.save_results_to_json(
    results=results,
    test_id=test_id,
    environment_info=env_info,
    config=benchmark.config
)

print(f"\n{'='*60}")
print(f"테스트 완료")
print(f"{'='*60}")
print(f"결과 파일: {json_path}")
print(f"\n요약:")
print(f"  평균 전체 시간: {sum(r['timings']['t7_total'] for r in results) / len(results):.2f}초")
print(f"  평균 TTFT: {sum(r['timings'].get('t5_ttft', 0) for r in results) / len(results):.2f}초")
print(f"  평균 생성 시간: {sum(r['timings'].get('t6_generation', 0) for r in results) / len(results):.2f}초")
```

**실행:**
```powershell
python test_llamacpp.py
```

### 4. 테스트 질문 (5개)

다음 5개의 간단한 질문이 자동으로 사용됩니다:

1. "웹북 시스템의 핵심 원칙은 무엇인가?"
2. "로컬 전용 데이터 저장이란 무엇인가?"
3. "PDF 공유 기능은 어떻게 작동하는가?"
4. "웹북 생성 기능에는 무엇이 포함되는가?"
5. "프라이버시 및 보안 기능의 주요 특징은?"

### 5. 결과 확인

#### 결과 파일 위치

```
data/benchmark_results/benchmark_YYYYMMDD_HHMMSS.json
```

#### 결과 구조

```json
{
  "test_id": "benchmark_20260112_123456",
  "timestamp": "2026-01-12T12:34:56",
  "environment": {
    "cpu": "...",
    "os": "...",
    "python_version": "..."
  },
  "config": {
    "llm": {
      "mode": "llamacpp",
      ...
    }
  },
  "results": [
    {
      "timings": {
        "t1_embedding": 0.123,
        "t2_vector_search": 0.005,
        "t3_hybrid_search": 0.0,
        "t4_prompt_construction": 0.0,
        "t5_ttft": 95.23,
        "t6_generation": 18.45,
        "t7_total": 113.68,
        "t8_llm_model_loading": 0.0
      },
      "metadata": {
        "num_search_results": 3,
        "answer_length": 234,
        "query_length": 20
      },
      "question": "웹북 시스템의 핵심 원칙은 무엇인가?",
      "complexity": "simple"
    },
    ...
  ],
  "summary": {
    "total_questions": 5,
    "avg_total_time": 115.23,
    "min_total_time": 98.45,
    "max_total_time": 135.67,
    "avg_ttft": 92.15,
    "avg_generation_time": 19.08
  }
}
```

### 6. 성능 최적화 팁 (2코어 CPU)

#### 최적화된 설정

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 1024,    // 2048보다 빠름
      "max_tokens": 128,          // 256보다 빠름
      "n_threads": 2,             // CPU 코어 수와 동일
      "n_gpu_layers": 0           // CPU만 사용
    }
  }
}
```

#### 추가 최적화

1. **양자화 모델 사용**: Q4_K_M (권장)
2. **컨텍스트 길이 감소**: 1024 (2코어에 적합)
3. **최대 토큰 감소**: 128 (생성 시간 단축)
4. **스레드 수**: 2 (코어 수와 동일)

### 7. 예상 성능 (2코어 CPU, 16GB RAM)

| 항목 | 예상 시간 | 범위 |
|------|----------|------|
| **TTFT** | 90-120초 | 첫 토큰까지 |
| **생성 시간** | 15-25초 | 128 토큰 생성 |
| **전체 시간** | 105-145초 | 질문당 |

**Ollama 대비 개선:**
- TTFT: 187초 → 90-120초 (36-52% 빠름)
- 생성 시간: 40초 → 15-25초 (37-62% 빠름)
- 전체 시간: 227초 → 105-145초 (36-54% 빠름)

### 8. 문제 해결

#### 문제 1: ImportError

```
ImportError: No module named 'llama_cpp'
```

**해결:**
```powershell
pip install llama-cpp-python
```

#### 문제 2: 모델 파일 없음

```
ValueError: model_path is required
```

**해결:**
1. 모델 파일 다운로드 확인
2. `config.json`에서 경로 확인
3. 상대 경로: `./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf`
4. 절대 경로: `C:\Users\김용희\Documents\RMANARM\models\kanana-nano-2.1b-instruct-Q4_K_M.gguf`

#### 문제 3: 메모리 부족

**증상**: 메모리 부족 오류

**해결:**
1. 컨텍스트 길이를 1024로 감소
2. 더 작은 양자화 모델 사용 (Q3_K_M)
3. 다른 프로그램 종료

#### 문제 4: 느린 성능

**증상**: 예상보다 느림

**해결:**
1. `n_threads` 확인 (2로 설정)
2. 컨텍스트 길이 확인 (1024 권장)
3. 양자화 모델 확인 (Q4_K_M 권장)
4. 백그라운드 프로세스 종료
5. 전원 설정을 고성능 모드로 변경

### 9. 단계별 실행 가이드

#### 1단계: 환경 준비

```powershell
# 1. llama-cpp-python 설치
pip install llama-cpp-python

# 2. 설치 확인
python -c "from llama_cpp import Llama; print('OK')"
```

#### 2단계: 모델 다운로드

1. 브라우저에서 https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF 방문
2. `qwen2.5-1.5b-instruct-q4_K_M.gguf` 파일 다운로드
3. `models/` 디렉토리에 저장

또는 Python 스크립트 사용:

```python
# download_model.py
from huggingface_hub import hf_hub_download
import os

os.makedirs("models", exist_ok=True)

model_path = hf_hub_download(
    repo_id="Qwen/Qwen2.5-1.5B-Instruct-GGUF",
    filename="qwen2.5-1.5b-instruct-q4_K_M.gguf",
    local_dir="models",
    local_dir_use_symlinks=False
)

print(f"모델 다운로드 완료: {model_path}")
```

```powershell
pip install huggingface_hub
python download_model.py
```

#### 3단계: 설정 파일 수정

`config/config.json` 파일을 열고 다음 내용 추가/수정:

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b-instruct-q4_K_M.gguf",
      "context_length": 1024,
      "max_tokens": 128,
      "n_threads": 2,
      "n_gpu_layers": 0
    }
  }
}
```

#### 4단계: 테스트 실행

```powershell
# 방법 1: CLI 사용
python -m src.cli benchmark --questions simple

# 방법 2: Python 스크립트 사용
python test_llamacpp.py
```

#### 5단계: 결과 확인

```powershell
# 결과 파일 확인
dir data\benchmark_results\benchmark_*.json
```

### 10. 성능 비교

#### Ollama vs llama.cpp (2코어 CPU 예상)

| 항목 | Ollama | llama.cpp | 개선율 |
|------|--------|-----------|--------|
| **TTFT** | 187초 | 90-120초 | 36-52% |
| **생성 시간** | 40초 | 15-25초 | 37-62% |
| **전체 시간** | 227초 | 105-145초 | 36-54% |
| **HTTP 오버헤드** | 있음 | 없음 | 제거 |
| **IPC 오버헤드** | 있음 | 없음 | 제거 |

### 11. 추가 리소스

- **상세 환경 구축 가이드**: `LLAMACPP_BENCHMARK_SETUP_GUIDE.md`
- **설정 가이드**: `LLM_FRAMEWORK_SELECTION_GUIDE.md`
- **구현 요약**: `IMPLEMENTATION_SUMMARY.md`
