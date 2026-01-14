# llama.cpp 성능 테스트 완전 가이드

## 📌 요약

이 가이드는 **2코어 CPU, 16GB RAM, Windows, Intel CPU** 환경에서 llama.cpp를 사용한 성능 테스트를 위한 완전한 가이드입니다.

## 1. 수동 작업 체크리스트

### ✅ 필수 작업 (3가지)

#### 1.1 llama-cpp-python 설치

```powershell
pip install llama-cpp-python
```

**설치 확인:**
```powershell
python -c "from llama_cpp import Llama; print('OK')"
```

**문제 발생 시:**
- Visual Studio Build Tools 설치 필요할 수 있음
- 빌드 시간: 10-30분 소요 가능

#### 1.2 GGUF 모델 다운로드

**방법 1: Python 스크립트 사용 (권장)**

```powershell
# huggingface_hub 설치
pip install huggingface_hub

# 모델 다운로드
python download_model.py
```

**방법 2: 수동 다운로드**

1. 브라우저에서 방문: https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
2. `kanana-nano-2.1b-instruct-Q4_K_M.gguf` 파일 다운로드
3. `models/` 디렉토리에 저장

**모델 파일 위치:**
```
RMANARM/
└── models/
    └── kanana-nano-2.1b-instruct-Q4_K_M.gguf
```

#### 1.3 설정 파일 수정

`config/config.json` 파일을 열고 다음 내용 추가/수정:

```json
{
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
  
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2",
  "max_search_results": 3
}
```

### 📝 선택 작업 (성능 최적화)

- 백그라운드 프로그램 종료
- 전원 설정을 고성능 모드로 변경
- 메모리 정리

## 2. 최적화 설정 (2코어 CPU, 16GB RAM)

### 2.1 권장 설정

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 1024,    // ⭐ 2048보다 빠름
      "max_tokens": 128,          // ⭐ 256보다 빠름
      "n_threads": 2,             // ⭐ CPU 코어 수와 동일
      "n_gpu_layers": 0           // ⭐ CPU만 사용
    }
  }
}
```

### 2.2 최적화 이유

| 설정 | 값 | 이유 |
|------|-----|------|
| **context_length** | 1024 | 2코어 CPU에서 2048보다 빠름, 메모리 절약 |
| **max_tokens** | 128 | 생성 시간 단축 (256 대비 50% 빠름) |
| **n_threads** | 2 | CPU 코어 수와 동일 (과도한 스레드는 성능 저하) |
| **모델** | Q4_K_M | 메모리 1GB, 품질 95% 수준, 빠름 |

### 2.3 성능 비교

| 설정 | context_length | max_tokens | 예상 시간 |
|------|---------------|------------|----------|
| **최적화** | 1024 | 128 | 105-145초 |
| **기본** | 2048 | 256 | 150-200초 |
| **개선** | - | - | **30-48% 빠름** |

## 3. 테스트 실행 방법

### 3.1 방법 1: 테스트 스크립트 사용 (권장)

```powershell
python test_llamacpp_benchmark.py
```

**출력 예시:**
```
============================================================
llama.cpp 성능 테스트
============================================================
LLM 모드: llamacpp
질문 수: 5
질문 복잡도: simple
============================================================

벤치마크 시작...

[1/5] 질문 (simple): 웹북 시스템의 핵심 원칙은 무엇인가?...
  완료: 총 112.34초 (TTFT: 95.23초, 생성: 17.11초)

...

============================================================
테스트 완료
============================================================
결과 파일: data/benchmark_results/benchmark_20260112_123456.json

성능 요약:
  평균 전체 시간: 118.45초
  최소: 98.23초
  최대: 145.67초
  평균 TTFT: 95.12초
  평균 생성 시간: 18.33초
============================================================
```

### 3.2 방법 2: CLI 명령어 사용

```powershell
python -m src.cli benchmark --questions simple
```

### 3.3 방법 3: Python 스크립트 직접 작성

```python
from src.performance.performance_benchmark import PerformanceBenchmark
from src.performance.config_manager import ConfigManager
from src.performance.question_sets import QuestionSets

config_manager = ConfigManager(config_path="config/config.json")
benchmark = PerformanceBenchmark(config_manager)
questions = QuestionSets.get_questions_by_complexity("simple")
results = benchmark.run_benchmark(questions, warmup=True)
```

## 4. 테스트 내용

### 4.1 테스트 질문 (5개)

다음 5개의 간단한 질문이 자동으로 사용됩니다:

1. "웹북 시스템의 핵심 원칙은 무엇인가?"
2. "로컬 전용 데이터 저장이란 무엇인가?"
3. "PDF 공유 기능은 어떻게 작동하는가?"
4. "웹북 생성 기능에는 무엇이 포함되는가?"
5. "프라이버시 및 보안 기능의 주요 특징은?"

### 4.2 사용 모델

- **임베딩 모델**: `dragonkue/multilingual-e5-small-ko-v2` (기존과 동일)
- **LLM 모델**: `kanana-nano-2.1b-instruct-Q4_K_M.gguf` (GGUF 형식)

### 4.3 측정 지표

- **T1**: 임베딩 생성 시간
- **T2**: 벡터 검색 시간
- **T3**: 하이브리드 검색 시간
- **T4**: 프롬프트 구성 시간
- **T5**: TTFT (Time To First Token)
- **T6**: 생성 시간
- **T7**: 전체 응답 시간
- **T8**: 모델 로딩 시간

## 5. 예상 성능 (2코어 CPU, 16GB RAM)

### 5.1 예상 시간

| 항목 | 예상 시간 | 범위 |
|------|----------|------|
| **TTFT** | 90-120초 | 첫 토큰까지 |
| **생성 시간** | 15-25초 | 128 토큰 생성 |
| **전체 시간** | 105-145초 | 질문당 |

### 5.2 Ollama 대비 개선

| 항목 | Ollama | llama.cpp | 개선율 |
|------|--------|-----------|--------|
| **TTFT** | 187초 | 90-120초 | **36-52% 빠름** |
| **생성 시간** | 40초 | 15-25초 | **37-62% 빠름** |
| **전체 시간** | 227초 | 105-145초 | **36-54% 빠름** |

### 5.3 성능 개선 요인

1. **HTTP 오버헤드 제거**: 2-10ms 절감
2. **IPC 오버헤드 제거**: 1-5ms 절감
3. **직접 메모리 접근**: 프로세스 간 복사 제거
4. **최적화된 설정**: 컨텍스트 1024, 토큰 128

## 6. 문제 해결

### 6.1 ImportError: No module named 'llama_cpp'

**원인**: llama-cpp-python 미설치

**해결:**
```powershell
pip install llama-cpp-python
```

**빌드 오류 발생 시:**
- Visual Studio Build Tools 설치
- 또는 사전 빌드된 wheel 사용 시도

### 6.2 ValueError: model_path is required

**원인**: 모델 파일이 없거나 경로가 잘못됨

**해결:**
1. 모델 파일 다운로드 확인
   ```powershell
   dir models\kanana-nano-2.1b-instruct-Q4_K_M.gguf
   ```
2. `config.json`에서 경로 확인
   - 상대 경로: `./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf`
   - 절대 경로: `C:\Users\김용희\Documents\RMANARM\models\kanana-nano-2.1b-instruct-Q4_K_M.gguf`

### 6.3 메모리 부족

**원인**: 메모리 부족

**해결:**
1. 컨텍스트 길이를 1024로 감소
2. 더 작은 양자화 모델 사용 (Q3_K_M)
3. 다른 프로그램 종료
4. 가상 메모리 증가

### 6.4 느린 성능

**원인**: 최적화되지 않은 설정

**해결:**
1. `n_threads` 확인 (2로 설정)
2. `context_length` 확인 (1024 권장)
3. `max_tokens` 확인 (128 권장)
4. 양자화 모델 확인 (Q4_K_M 권장)
5. 백그라운드 프로세스 종료
6. 전원 설정을 고성능 모드로 변경

## 7. 단계별 실행 가이드

### 1단계: 환경 준비

```powershell
# llama-cpp-python 설치
pip install llama-cpp-python

# 설치 확인
python -c "from llama_cpp import Llama; print('OK')"
```

### 2단계: 모델 다운로드

```powershell
# 방법 1: Python 스크립트 (권장)
pip install huggingface_hub
python download_model.py

# 방법 2: 수동 다운로드
# https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
# 파일: kanana-nano-2.1b-instruct-Q4_K_M.gguf
# 저장: models/kanana-nano-2.1b-instruct-Q4_K_M.gguf
```

### 3단계: 설정 파일 수정

`config/config.json` 파일 수정:

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 1024,
      "max_tokens": 128,
      "n_threads": 2,
      "n_gpu_layers": 0
    }
  }
}
```

### 4단계: 테스트 실행

```powershell
# 방법 1: 테스트 스크립트 (권장)
python test_llamacpp_benchmark.py

# 방법 2: CLI 명령어
python -m src.cli benchmark --questions simple
```

### 5단계: 결과 확인

```powershell
# 결과 파일 확인
dir data\benchmark_results\benchmark_*.json
```

## 8. 결과 분석

### 8.1 결과 파일 위치

```
data/benchmark_results/benchmark_YYYYMMDD_HHMMSS.json
```

### 8.2 주요 지표

- **평균 전체 시간**: 모든 질문의 평균 응답 시간
- **평균 TTFT**: 첫 토큰까지의 평균 시간
- **평균 생성 시간**: 토큰 생성 평균 시간
- **최소/최대 시간**: 성능 변동성 확인

### 8.3 Ollama와 비교

결과를 Ollama 테스트 결과와 비교하여 성능 개선을 확인하세요.

## 9. 추가 최적화 팁

### 9.1 시스템 최적화

1. **전원 설정**: 고성능 모드
2. **백그라운드 프로그램**: 종료
3. **메모리 정리**: 테스트 전 실행
4. **가상 메모리**: SSD에 배치

### 9.2 모델 최적화

1. **양자화 레벨**: Q4_K_M (권장)
2. **컨텍스트 길이**: 1024 (2코어에 적합)
3. **최대 토큰**: 128 (생성 시간 단축)

### 9.3 코드 최적화

- 이미 적용됨: BaseLLMClient 인터페이스 사용
- 이미 적용됨: HTTP/IPC 오버헤드 제거

## 10. 참고 문서

- **빠른 시작**: `LLAMACPP_QUICK_START.md`
- **환경 구축**: `LLAMACPP_BENCHMARK_SETUP_GUIDE.md`
- **테스트 방법**: `LLAMACPP_BENCHMARK_TEST_GUIDE.md`
- **설정 가이드**: `LLM_FRAMEWORK_SELECTION_GUIDE.md`

## 11. 체크리스트

### 환경 구축 체크리스트

- [ ] `llama-cpp-python` 설치 완료
- [ ] GGUF 모델 파일 다운로드 완료
- [ ] `config.json`에서 `llm.mode`를 `"llamacpp"`로 설정
- [ ] `config.json`에서 `model_path` 올바르게 설정
- [ ] `n_threads`를 2로 설정
- [ ] `context_length`를 1024로 설정
- [ ] `max_tokens`를 128로 설정

### 테스트 전 체크리스트

- [ ] 백그라운드 프로그램 종료
- [ ] 전원 설정을 고성능 모드로 변경
- [ ] 메모리 여유 공간 확인 (최소 4GB 이상)
- [ ] 문서 인덱싱 완료 (chroma_db 존재 확인)

## 12. 요약

### 수동 작업 (3가지)

1. ✅ **llama-cpp-python 설치**: `pip install llama-cpp-python`
2. ✅ **GGUF 모델 다운로드**: `python download_model.py` 또는 수동
3. ✅ **설정 파일 수정**: `config/config.json`에서 `llm.mode`를 `"llamacpp"`로 설정

### 테스트 실행

```powershell
python test_llamacpp_benchmark.py
```

### 예상 성능

- **전체 시간**: 105-145초 (질문당)
- **Ollama 대비**: 36-54% 빠름

### 최적화 설정

- **context_length**: 1024
- **max_tokens**: 128
- **n_threads**: 2
- **모델**: Q4_K_M 양자화
