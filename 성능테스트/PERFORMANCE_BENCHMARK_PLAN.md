---
name: 성능 테스트 자동화 시스템
overview: 성능 테스트를 자동화하는 CLI 도구를 구축하여, 설정값 조정, 단계별 시간 측정(T1~T8), 결과 누적 저장 기능을 제공합니다.
todos:
  - id: create_performance_module
    content: src/performance/ 디렉토리 및 __init__.py 생성
    status: pending
  - id: create_question_sets
    content: src/performance/question_sets.py 생성 - 표준 질문 세트 정의
    status: pending
  - id: create_config_manager
    content: src/performance/config_manager.py 생성 - 테스트 설정 파일 관리
    status: pending
  - id: create_results_manager
    content: src/performance/results_manager.py 생성 - JSON 결과 저장 및 누적
    status: pending
  - id: create_benchmark
    content: src/performance/performance_benchmark.py 생성 - 핵심 성능 측정 로직 (T1~T8)
    status: pending
  - id: modify_ollama_client
    content: src/llm/ollama_client.py 수정 - TTFT 측정을 위한 스트리밍 또는 타이밍 메서드 추가
    status: pending
  - id: create_benchmark_config
    content: config/benchmark_config.json 생성 - 테스트용 기본 설정 파일
    status: pending
  - id: add_cli_command
    content: src/cli/main.py 수정 - benchmark 서브커맨드 추가
    status: pending
---

# 성능 테스트 자동화 시스템 구축

## 개요

CLI 환경에서 성능 테스트를 자동화하고, 설정값을 조정하며, 결과를 누적 저장하는 시스템을 구축합니다.

## 구현 계획

### 1. 성능 테스트 모듈 생성

#### 1.1 `src/performance/__init__.py` 생성

- 성능 테스트 모듈 초기화 파일

#### 1.2 `src/performance/performance_benchmark.py` 생성

- 핵심 성능 측정 로직 구현
- 각 단계별 시간 측정 (T1~T8):
  - T1: 질의 임베딩 생성 시간
  - T2: 벡터 검색 시간
  - T3: 하이브리드 검색 시간
  - T4: 프롬프트 구성 시간
  - T5: 첫 토큰 생성 시간 (TTFT)
  - T6: 전체 토큰 생성 시간
  - T7: 전체 응답 시간
  - T8: 모델 로딩 시간 (첫 실행 시)
- OllamaClient의 generate 메서드를 수정하여 스트리밍 응답으로 TTFT 측정
- 또는 별도 메서드로 시간 측정 래퍼 구현

#### 1.3 `src/performance/config_manager.py` 생성

- 테스트용 설정 파일 관리 (`config/benchmark_config.json`)
- 기본 설정값 로드
- 설정값 검증 (가중치 합이 1.0인지 등)
- 설정값 업데이트 기능

#### 1.4 `src/performance/results_manager.py` 생성

- JSON 형식으로 결과 저장
- `data/benchmark_results/` 디렉토리에 누적 저장
- 파일명 형식: `benchmark_YYYYMMDD_HHMMSS.json`
- 결과 조회 및 통계 기능
- 환경 정보 (CPU, RAM, OS 등) 자동 수집 및 저장

### 2. CLI 명령 추가

#### 2.1 `src/cli/main.py` 수정

- `benchmark` 서브커맨드 추가
- 옵션:
  - `--config`: 테스트 설정 파일 경로 (기본: `config/benchmark_config.json`)
  - `--questions`: 사용할 질문 세트 선택 (기본: 전체)
  - `--output-dir`: 결과 저장 디렉토리 (기본: `data/benchmark_results/`)
  - `--warmup`: 워밍업 실행 여부 (모델 로딩)
  - `--iterations`: 반복 실행 횟수 (기본: 1)

### 3. 설정 파일 생성

#### 3.1 `config/benchmark_config.json` 생성

- 테스트용 설정값 정의
- 기본값은 `config.json`과 동일하되, 테스트용으로 조정 가능
- 주석 지원 (JSON5 형식 또는 별도 처리)

### 4. OllamaClient 개선 (선택사항)

#### 4.1 `src/llm/ollama_client.py` 수정

- `generate_with_timing()` 메서드 추가
- 스트리밍 응답을 사용하여 TTFT 정확히 측정
- 또는 기존 generate 메서드에 타이밍 정보 반환 옵션 추가

### 5. 표준 질문 세트 관리

#### 5.1 `src/performance/question_sets.py` 생성

- sample_doc.txt 내용 기반 복잡도별 질의 생성
- 질문 카테고리별 그룹화 (단순/중간/복잡)
- 각 복잡도별 최소 5개 이상의 질문 포함
- 질문 선택 기능 (복잡도별 필터링)

**sample_doc.txt 기반 질의 예시:**

**단순 질문 (Simple - 5개):**

1. "웹북 시스템의 핵심 원칙은 무엇인가?"
2. "로컬 전용 데이터 저장이란 무엇인가?"
3. "PDF 공유 기능은 어떻게 작동하는가?"
4. "웹북 생성 기능에는 무엇이 포함되는가?"
5. "프라이버시 및 보안 기능의 주요 특징은?"

**중간 복잡도 질문 (Medium - 5개):**

1. "데이터 저장 프로세스에서 외부 URL 크롤링은 어떻게 처리되는가?"
2. "PDF 공유 프로세스에서 원본 정보 제거는 왜 필요한가?"
3. "외부 서비스 사용 프로세스에서 사용자 동의는 어떻게 처리되는가?"
4. "하이브리드 검색 기능은 텍스트와 멀티미디어를 어떻게 통합하는가?"
5. "경험 기반 맥락 검색에서 시간적 맥락과 경험 메타데이터는 어떻게 결합되는가?"

**복잡한 질문 (Complex - 5개):**

1. "웹북 시스템의 전체 아키텍처를 설명하고, 로컬 환경과 외부 서비스의 관계를 설명하시오."
2. "대용량 데이터 처리 방안에서 배치 처리, 인덱싱 최적화, 스토리지 최적화가 어떻게 연계되는가?"
3. "프라이버시 중심 설계에서 로컬 전용 저장, 암호화, 네트워크 차단이 어떻게 통합되어 보안을 보장하는가?"
4. "자동 분류 시스템에서 로컬 AI와 선택적 외부 AI의 역할을 비교하고, 클러스터링과 책 제목 생성 프로세스를 설명하시오."
5. "웹북 시스템의 구현 우선순위 5단계를 설명하고, 각 단계의 핵심 기능과 의존성을 분석하시오."

## 파일 구조

```
RMANARM/
├── config/
│   ├── config.json (기존)
│   └── benchmark_config.json (신규)
├── src/
│   ├── performance/ (신규)
│   │   ├── __init__.py
│   │   ├── performance_benchmark.py
│   │   ├── config_manager.py
│   │   ├── results_manager.py
│   │   └── question_sets.py
│   └── cli/
│       └── main.py (수정)
└── data/
    └── benchmark_results/ (자동 생성)
        └── benchmark_*.json
```

## 사용 예시

```powershell
# 기본 성능 테스트 실행
python -m src.cli benchmark

# 특정 설정 파일 사용
python -m src.cli benchmark --config config/my_test_config.json

# 단순 질문만 실행
python -m src.cli benchmark --questions simple

# 3회 반복 실행
python -m src.cli benchmark --iterations 3

# 워밍업 포함 (첫 실행 시 모델 로딩)
python -m src.cli benchmark --warmup
```

## 결과 파일 형식

```json
{
  "test_id": "benchmark_20260111_143022",
  "timestamp": "2026-01-11T14:30:22",
  "environment": {
    "cpu": "11th Gen Intel(R) Core(TM) i3-1115G4 @ 3.00GHz",
    "ram_gb": 16.0,
    "os": "Windows 11 Home 25H2",
    "python_version": "3.13.5",
    "ollama_version": "..."
  },
  "config": {
    "ollama_max_tokens": 512,
    "max_search_results": 3,
    "vector_search_weight": 0.7,
    "bm25_weight": 0.3
  },
  "results": [
    {
      "question_num": 1,
      "question": "RAG 시스템이란 무엇인가?",
      "timings": {
        "t1_embedding": 0.234,
        "t2_vector_search": 0.089,
        "t3_hybrid_search": 0.012,
        "t4_prompt_construction": 0.003,
        "t5_ttft": 5.23,
        "t6_generation": 45.67,
        "t7_total": 51.22,
        "t8_model_loading": 0.0
      },
      "metadata": {
        "num_search_results": 3,
        "answer_length": 245,
        "tokens_generated": 128
      }
    }
  ],
  "summary": {
    "total_questions": 12,
    "avg_total_time": 52.34,
    "avg_ttft": 5.12,
    "avg_generation_time": 45.23
  }
}
```

## 주요 고려사항

1. **시간 측정 정확도**: `time.perf_counter()` 사용 (초 단위, 소수점 3자리)
2. **모델 로딩 감지**: 첫 실행 시 T8 측정, 이후는 0으로 기록
3. **에러 처리**: 각 단계별 예외 처리 및 기록
4. **결과 누적**: 각 테스트 실행마다 별도 파일로 저장, 통합 분석 스크립트 제공 가능
5. **환경 정보 수집**: `platform`, `psutil` 등 사용하여 자동 수집

---

## 테스트 실행 방법

### 1. 사전 준비

#### 1.1 Ollama 서버 실행 확인
```powershell
# Ollama 서버 상태 확인
ollama list

# 서버가 실행되지 않은 경우 (별도 터미널에서)
ollama serve
```

#### 1.2 테스트 문서 인덱싱
```powershell
# 가상환경 활성화 (필요시)
.venv\Scripts\activate

# sample_doc.txt 인덱싱
python -m src.cli index sample_doc.txt
```

### 2. 기본 테스트 실행

#### 2.1 전체 질문 세트 테스트
```powershell
# 모든 복잡도의 질문 실행 (15개)
python -m src.cli benchmark
```

#### 2.2 복잡도별 테스트
```powershell
# 단순 질문만 (5개)
python -m src.cli benchmark --questions simple

# 중간 복잡도 질문만 (5개)
python -m src.cli benchmark --questions medium

# 복잡한 질문만 (5개)
python -m src.cli benchmark --questions complex
```

### 3. 고급 옵션 사용

#### 3.1 워밍업 포함 (첫 실행 시 모델 로딩)
```powershell
# 워밍업 쿼리 실행 후 벤치마크 시작
python -m src.cli benchmark --warmup
```

#### 3.2 반복 실행
```powershell
# 3회 반복 실행 (통계 신뢰도 향상)
python -m src.cli benchmark --iterations 3
```

#### 3.3 커스텀 설정 파일 사용
```powershell
# 특정 설정 파일로 테스트
python -m src.cli benchmark --config config/my_test_config.json
```

#### 3.4 결과 저장 위치 지정
```powershell
# 결과를 다른 디렉토리에 저장
python -m src.cli benchmark --output-dir data/my_results
```

### 4. 조합 예시

```powershell
# 단순 질문만, 워밍업 포함, 3회 반복
python -m src.cli benchmark --questions simple --warmup --iterations 3

# 복잡한 질문만, 커스텀 설정 사용
python -m src.cli benchmark --questions complex --config config/benchmark_config.json
```

### 5. 결과 확인

#### 5.1 결과 파일 위치
```
data/benchmark_results/
├── benchmark_20260111_143022.json
├── benchmark_20260111_150530.json
└── ...
```

#### 5.2 결과 파일 구조
각 JSON 파일에는 다음 정보가 포함됩니다:
- `test_id`: 테스트 식별자
- `timestamp`: 실행 시간
- `environment`: 시스템 환경 정보 (CPU, RAM, OS 등)
- `config`: 사용된 설정값
- `results`: 각 질문별 상세 결과
  - `timings`: T1~T8 시간 측정값
  - `metadata`: 질문/답변 메타데이터
- `summary`: 전체 통계 (평균 시간 등)

#### 5.3 결과 확인 예시
```powershell
# PowerShell에서 JSON 파일 확인
Get-Content data\benchmark_results\benchmark_*.json | ConvertFrom-Json | Select-Object test_id, summary

# 최신 결과만 확인
Get-Content data\benchmark_results\benchmark_*.json | ConvertFrom-Json | Select-Object -Last 1 | Format-List
```

### 6. 예상 실행 시간

환경에 따라 다르지만, 대략적인 예상 시간:

- **단순 질문 (5개)**: 약 2-5분
- **중간 복잡도 (5개)**: 약 3-8분
- **복잡한 질문 (5개)**: 약 5-15분
- **전체 질문 (15개)**: 약 10-30분

**참고**: 첫 실행 시 모델 로딩으로 인해 추가 시간이 소요될 수 있습니다.

### 7. 문제 해결

#### 7.1 Ollama 서버 연결 오류
```
❌ Ollama 서버가 실행되지 않았습니다.
```
**해결 방법:**
- 별도 터미널에서 `ollama serve` 실행
- Windows 서비스로 실행 중인지 확인: `Get-Service | Where-Object {$_.Name -like '*ollama*'}`

#### 7.2 모델을 찾을 수 없음
```
⚠️ 모델 'qwen2.5:1.5b'이 설치되지 않았습니다.
```
**해결 방법:**
```powershell
ollama pull qwen2.5:1.5b
```

#### 7.3 문서가 인덱싱되지 않음
```
Error: No documents found in database
```
**해결 방법:**
```powershell
python -m src.cli index sample_doc.txt
```

#### 7.4 타임아웃 오류
```
타임아웃 오류: Ollama 응답이 600초를 초과했습니다.
```
**해결 방법:**
- `benchmark_config.json`에서 `ollama_max_tokens` 값을 줄이기 (예: 512 → 256)
- `ollama_timeout` 값을 늘리기 (예: 600 → 1200)
- 시스템 리소스 확인

### 8. 빠른 시작 예시

```powershell
# 1. 문서 인덱싱 (한 번만)
python -m src.cli index sample_doc.txt

# 2. 단순 질문으로 빠른 테스트
python -m src.cli benchmark --questions simple --warmup

# 3. 결과 확인
Get-Content data\benchmark_results\benchmark_*.json | ConvertFrom-Json | Select-Object -Last 1 | Format-List
```

### 9. 결과 분석 팁

#### 주요 지표 해석
- **`t7_total`**: 전체 응답 시간 (가장 중요, 사용자 체감 성능)
- **`t5_ttft`**: 첫 토큰 생성 시간 (사용자가 답변을 보기 시작하는 시간)
- **`t6_generation`**: 토큰 생성 시간 (답변 생성 속도)
- **`summary.avg_total_time`**: 평균 응답 시간 (전체 성능 평가)

#### 성능 개선 포인트
- **TTFT가 높은 경우**: 모델 로딩 시간 또는 프롬프트 처리 시간 최적화
- **생성 시간이 긴 경우**: `ollama_max_tokens` 조정 또는 모델 변경 고려
- **검색 시간이 긴 경우**: `max_search_results` 조정 또는 데이터베이스 최적화

### 10. 연속 테스트 실행

여러 설정값으로 비교 테스트를 수행하려면:

```powershell
# 설정 1: 기본값
python -m src.cli benchmark --config config/benchmark_config.json

# 설정 2: max_tokens 256으로 변경 후
# config/benchmark_config.json 수정: "ollama_max_tokens": 256
python -m src.cli benchmark --config config/benchmark_config.json

# 설정 3: max_search_results 5로 변경 후
# config/benchmark_config.json 수정: "max_search_results": 5
python -m src.cli benchmark --config config/benchmark_config.json
```

각 테스트 결과가 별도 파일로 저장되어 비교 분석이 가능합니다.
