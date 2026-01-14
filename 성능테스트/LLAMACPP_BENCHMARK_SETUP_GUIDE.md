# llama.cpp 성능 테스트 환경 구축 가이드

## 1. 환경 구축 (수동 작업 필요)

### 1.1 Python 라이브러리 설치

#### llama-cpp-python 설치

**Windows (Intel CPU, 2코어) 최적화 빌드:**

```powershell
# 방법 1: 사전 빌드된 wheel 사용 (권장, 빠름)
pip install llama-cpp-python

# 방법 2: 소스에서 빌드 (최적화 가능, 시간 소요)
# Visual Studio Build Tools 필요
pip install llama-cpp-python --no-binary llama-cpp-python
```

**주의사항:**
- Windows에서는 Visual Studio Build Tools 또는 Visual Studio가 필요할 수 있습니다
- 빌드 시간이 오래 걸릴 수 있습니다 (10-30분)
- 사전 빌드된 wheel이 없으면 자동으로 소스에서 빌드합니다

**설치 확인:**
```python
python -c "from llama_cpp import Llama; print('OK')"
```

### 1.2 GGUF 모델 다운로드 (수동 작업)

#### 모델 선택

**권장 모델 (2코어 CPU 환경):**
- `kanana-nano-2.1b-instruct-Q4_K_M.gguf` (약 1.39GB, 양자화된 모델, 빠름)
- `kanana-nano-2.1b-instruct-Q5_K_M.gguf` (약 1.58GB, 더 나은 품질)

#### 다운로드 방법

**방법 1: Hugging Face에서 직접 다운로드**

1. Hugging Face 모델 페이지 방문:
   - https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
   - 또는 https://huggingface.co/models?search=kanana-nano-2.1b-gguf

2. `kanana-nano-2.1b-instruct-Q4_K_M.gguf` 파일 다운로드

3. `models/` 디렉토리에 저장:
   ```
   models/
   └── kanana-nano-2.1b-instruct-Q4_K_M.gguf
   ```

**방법 2: Python 스크립트로 다운로드**

```python
# download_model.py
from huggingface_hub import hf_hub_download
import os

os.makedirs("models", exist_ok=True)

model_path = hf_hub_download(
    repo_id="DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF",
    filename="kanana-nano-2.1b-instruct-Q4_K_M.gguf",
    local_dir="models",
    local_dir_use_symlinks=False
)

print(f"모델 다운로드 완료: {model_path}")
```

**실행:**
```bash
pip install huggingface_hub
python download_model.py
```

**참고**: Kanana Nano 2.1B 모델은 한국어에 최적화된 모델입니다.

**방법 3: Ollama에서 변환 (고급)**

Ollama 모델을 GGUF로 변환하는 방법도 있지만, 직접 다운로드가 더 간단합니다.

### 1.3 디렉토리 구조 확인

```
RMANARM/
├── models/
│   └── kanana-nano-2.1b-instruct-Q4_K_M.gguf  # 수동 다운로드 필요
├── config/
│   └── config.json
└── data/
    └── chroma_db/  # 기존 인덱스
```

## 2. 설정 파일 구성

### 2.1 config.json 수정

`config/config.json` 파일을 다음과 같이 수정:

```json
{
  "dedicated_folder": "",
  
  // LLM 모드를 llama.cpp로 설정
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 2048,
      "max_tokens": 256,
      "n_threads": 2,
      "n_gpu_layers": 0
    }
  },
  
  // 하위 호환성을 위한 기존 설정 (참고용)
  "ollama_model": "qwen2.5:1.5b",
  "ollama_context_length": 2048,
  "ollama_max_tokens": 256,
  
  // RAG 파이프라인 설정
  "max_search_results": 3,
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
  "chunk_size": 512,
  "chunk_overlap": 50,
  "vector_search_weight": 0.7,
  "bm25_weight": 0.3
}
```

### 2.2 2코어 CPU 최적화 설정

**최적화된 설정 (2코어 CPU, 16GB RAM):**

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/qwen2.5-1.5b-instruct-q4_K_M.gguf",
      "context_length": 1024,        // 2048 → 1024 (메모리 절약)
      "max_tokens": 128,              // 256 → 128 (생성 시간 단축)
      "n_threads": 2,                 // CPU 코어 수와 동일
      "n_gpu_layers": 0               // CPU만 사용
    }
  }
}
```

**추가 최적화 옵션 (llama.cpp 고급 설정):**

더 세밀한 제어가 필요하면 `LlamaCppClient`에 다음 파라미터 추가 가능:
- `n_batch`: 배치 크기 (기본값: 512, 2코어에서는 256 권장)
- `use_mmap`: 메모리 매핑 사용 (기본값: True, 권장)
- `use_mlock`: 메모리 잠금 (기본값: False, 16GB RAM에서는 True 권장)

## 3. 성능 최적화 방안 (2코어 CPU, 16GB RAM)

### 3.1 모델 선택

**권장: Q4_K_M 양자화 모델**
- **이유**: 
  - 메모리 사용량: 약 1GB (16GB RAM에서 여유)
  - 추론 속도: Q8보다 빠름
  - 품질: Q8 대비 95% 수준 (충분함)

**비권장:**
- Q8 (무양자화): 메모리 3GB, 느림
- Q2 (극단적 양자화): 품질 저하

### 3.2 컨텍스트 길이 최적화

| 컨텍스트 길이 | 메모리 사용 | TTFT | 권장도 |
|--------------|------------|------|--------|
| 1024 | 낮음 | 빠름 | ⭐⭐⭐⭐⭐ (2코어 권장) |
| 2048 | 중간 | 보통 | ⭐⭐⭐⭐ |
| 4096 | 높음 | 느림 | ⭐⭐ |

**2코어 CPU에서는 1024 권장**

### 3.3 스레드 수 최적화

```json
"n_threads": 2  // CPU 코어 수와 동일
```

**이유:**
- 하이퍼스레딩이 없으면 코어 수와 동일하게 설정
- 더 많은 스레드는 오히려 성능 저하 가능

### 3.4 메모리 최적화

**16GB RAM 환경 설정:**

```json
{
  "llamacpp": {
    "model_path": "./models/qwen2.5-1.5b-instruct-q4_K_M.gguf",
    "context_length": 1024,      // 메모리 절약
    "max_tokens": 128,            // 생성 시간 단축
    "n_threads": 2,
    "n_gpu_layers": 0,
    // 추가 최적화 (코드 수정 필요)
    "use_mmap": true,             // 메모리 매핑 사용
    "use_mlock": true             // 메모리 잠금 (스왑 방지)
  }
}
```

### 3.5 시스템 최적화

**Windows 환경 최적화:**

1. **백그라운드 프로세스 종료**
   - 불필요한 프로그램 종료
   - Windows 업데이트 일시 중지

2. **전원 설정**
   - 고성능 모드로 변경
   - CPU 최대 성능 활성화

3. **가상 메모리 설정**
   - 스왑 파일 크기 증가 (필요시)
   - SSD에 스왑 파일 배치

4. **메모리 정리**
   - 테스트 전 메모리 정리
   - 다른 애플리케이션 종료

## 4. 벤치마크 시스템 수정

### 4.1 PerformanceBenchmark 수정 완료 ✅

`PerformanceBenchmark`가 `BaseLLMClient` 인터페이스를 사용하도록 수정되었습니다.
설정 파일에서 `llm.mode`를 `"llamacpp"`로 설정하면 자동으로 llama.cpp를 사용합니다.

## 5. 테스트 방법

### 5.1 준비 작업

1. **모델 다운로드 확인**
   ```bash
   # models 디렉토리 확인
   dir models\qwen2.5-1.5b-instruct-q4_K_M.gguf
   ```

2. **설정 파일 확인**
   ```bash
   # config.json에서 llm.mode가 "llamacpp"인지 확인
   type config\config.json
   ```

3. **라이브러리 설치 확인**
   ```bash
   python -c "from llama_cpp import Llama; print('OK')"
   ```

### 5.2 벤치마크 실행

**방법 1: 기존 benchmark 명령어 사용 (수정 필요)**

```bash
python -m src.cli benchmark --questions simple
```

**방법 2: 직접 Python 스크립트 실행**

```python
# benchmark_llamacpp.py
from src.performance.performance_benchmark import PerformanceBenchmark
from src.performance.config_manager import ConfigManager
from src.performance.question_sets import QuestionSets

# 설정 로드
config_manager = ConfigManager(config_path="config/config.json")
benchmark = PerformanceBenchmark(config_manager)

# 간단한 질문 5개 가져오기
questions = QuestionSets.get_questions_by_complexity("simple")

# 벤치마크 실행
results = benchmark.run_benchmark(questions, warmup=True)

# 결과 출력
for result in results:
    print(f"질문 {result['question_num']}: {result['question']}")
    print(f"  총 시간: {result['timings']['t7_total']:.2f}초")
    print(f"  TTFT: {result['timings'].get('t5_ttft', 0):.2f}초")
    print(f"  생성: {result['timings'].get('t6_generation', 0):.2f}초")
    print()
```

**실행:**
```bash
python benchmark_llamacpp.py
```

### 5.3 결과 확인

벤치마크 결과는 다음 위치에 저장됩니다:
- `data/benchmark_results/benchmark_YYYYMMDD_HHMMSS.json`
- 또는 CSV 형식 (설정에 따라)

## 6. 예상 성능 (2코어 CPU)

### 6.1 예상 시간

| 항목 | 예상 시간 | 비고 |
|------|----------|------|
| **TTFT** | 80-120초 | 컨텍스트 1024 기준 |
| **생성 시간** | 15-25초 | 128 토큰 기준 |
| **전체 시간** | 95-145초 | 질문당 |

### 6.2 Ollama 대비 개선

| 항목 | Ollama | llama.cpp | 개선율 |
|------|--------|-----------|--------|
| **TTFT** | 187초 | 80-120초 | 35-57% 빠름 |
| **생성 시간** | 40초 | 15-25초 | 37-62% 빠름 |
| **전체 시간** | 227초 | 95-145초 | 36-58% 빠름 |

## 7. 문제 해결

### 7.1 ImportError: llama-cpp-python

**문제**: `ImportError: No module named 'llama_cpp'`

**해결**:
```bash
pip install llama-cpp-python
```

### 7.2 모델 파일 없음

**문제**: `ValueError: model_path is required`

**해결**:
1. 모델 파일 다운로드 확인
2. `config.json`에서 `model_path` 확인
3. 경로가 올바른지 확인 (상대 경로 또는 절대 경로)

### 7.3 메모리 부족

**문제**: 메모리 부족 오류

**해결**:
1. 컨텍스트 길이 감소 (2048 → 1024)
2. 더 작은 양자화 모델 사용 (Q4_K_M → Q3_K_M)
3. 다른 프로그램 종료

### 7.4 느린 성능

**문제**: 예상보다 느림

**해결**:
1. `n_threads` 확인 (2로 설정)
2. 컨텍스트 길이 확인 (1024 권장)
3. 양자화 모델 확인 (Q4_K_M 권장)
4. 백그라운드 프로세스 종료

## 8. 체크리스트

### 환경 구축 체크리스트

- [ ] `llama-cpp-python` 설치 완료
- [ ] GGUF 모델 파일 다운로드 완료 (`models/` 디렉토리)
- [ ] `config.json`에서 `llm.mode`를 `"llamacpp"`로 설정
- [ ] `config.json`에서 `model_path` 올바르게 설정
- [ ] `n_threads`를 2로 설정 (2코어 CPU)
- [ ] `context_length`를 1024로 설정 (최적화)
- [ ] `max_tokens`를 128로 설정 (최적화)
- [ ] `PerformanceBenchmark` 수정 완료 (BaseLLMClient 사용)

### 테스트 전 체크리스트

- [ ] 백그라운드 프로그램 종료
- [ ] 전원 설정을 고성능 모드로 변경
- [ ] 메모리 여유 공간 확인 (최소 4GB 이상)
- [ ] 문서 인덱싱 완료 (chroma_db 존재 확인)

## 9. 다음 단계

1. **PerformanceBenchmark 수정**: BaseLLMClient 사용하도록 수정
2. **테스트 실행**: 5개 간단한 질문으로 테스트
3. **결과 분석**: Ollama와 비교 분석
4. **최적화**: 필요시 추가 최적화 적용
