# 다중 모델 성능 테스트 실행 가이드

## 사전 준비

### 1. Ollama 서버 실행 확인

```powershell
# Ollama 서버가 실행 중인지 확인
ollama list

# 서버가 실행되지 않은 경우
ollama serve
```

### 2. 문서 인덱싱 (필수)

벤치마크 테스트를 실행하기 전에 `sample_doc.txt`를 인덱싱해야 합니다:

```powershell
python -m src.cli index sample_doc.txt
```

**중요**: 인덱싱이 완료되어야 벤치마크가 정상적으로 실행됩니다.

## 기본 사용법

### 1. 모든 모델 테스트 (다운로드 포함)

가장 기본적인 사용법입니다. 모든 기본 모델(13개)을 다운로드하고 테스트합니다:

```powershell
python -m src.cli benchmark-multi
```

**예상 소요 시간:**
- 모델 다운로드: 약 2-4시간 (인터넷 속도에 따라 다름)
- 벤치마크 실행: 약 30분
- **총 시간: 약 2.5-4.5시간**

### 2. 특정 모델만 테스트

특정 모델만 테스트하려면 `--models` 옵션을 사용합니다:

```powershell
# 쉼표로 구분된 모델 목록
python -m src.cli benchmark-multi --models "qwen2.5:1.5b,gemma-2-2b"

# 파일에서 모델 목록 읽기 (각 줄에 모델명)
python -m src.cli benchmark-multi --models models.txt
```

**models.txt 예시:**
```
qwen2.5:1.5b
gemma-2-2b
mistral:7b-instruct-q4_K_M
```

### 3. 모델 다운로드 건너뛰기

이미 모델이 다운로드되어 있는 경우:

```powershell
python -m src.cli benchmark-multi --skip-download
```

**예상 소요 시간: 약 30분**

### 4. 질문 복잡도 선택

```powershell
# 단순 질문만 (기본값, 5개 질문)
python -m src.cli benchmark-multi --questions simple

# 중간 복잡도 질문
python -m src.cli benchmark-multi --questions medium

# 복잡한 질문
python -m src.cli benchmark-multi --questions complex

# 모든 질문 (15개)
python -m src.cli benchmark-multi --questions all
```

### 5. 설정 커스터마이징

```powershell
python -m src.cli benchmark-multi \
    --context-length 2048 \
    --max-tokens 256 \
    --num-batch 512
```

**기본 설정:**
- `context_length`: 2048
- `max_tokens`: 256
- `num_batch`: 512

### 6. 결과 저장 위치 지정

```powershell
python -m src.cli benchmark-multi --output-dir "data/my_benchmark_results"
```

## 전체 옵션 목록

```powershell
python -m src.cli benchmark-multi --help
```

**사용 가능한 옵션:**

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--models` | 테스트할 모델 목록 (쉼표 구분 또는 파일 경로) | 모든 기본 모델 |
| `--questions` | 질문 복잡도 (simple, medium, complex, all) | simple |
| `--output-dir` | 결과 저장 디렉토리 | data/benchmark_results |
| `--skip-download` | 모델 다운로드 건너뛰기 | False |
| `--context-length` | Context length 설정 | 2048 |
| `--max-tokens` | Max tokens 설정 | 256 |
| `--num-batch` | Num batch 설정 | 512 |

## 실행 예시

### 예시 1: 빠른 테스트 (이미 다운로드된 모델 2개)

```powershell
python -m src.cli benchmark-multi \
    --models "qwen2.5:1.5b,gemma-2-2b" \
    --skip-download \
    --questions simple
```

**예상 소요 시간: 약 5-10분**

### 예시 2: 전체 테스트 (다운로드 포함)

```powershell
python -m src.cli benchmark-multi \
    --questions simple \
    --context-length 2048 \
    --max-tokens 256 \
    --num-batch 512
```

**예상 소요 시간: 약 2.5-4.5시간**

### 예시 3: 특정 모델만 다운로드 및 테스트

```powershell
python -m src.cli benchmark-multi \
    --models "EEVE-Korean-10.8B-v1.0" \
    --questions simple
```

**예상 소요 시간: 약 20-30분 (다운로드) + 2-3분 (테스트)**

## 실행 과정

### 1. 초기화 단계

```
다중 모델 성능 테스트 시작
============================================================
총 모델 수: 13
질문 복잡도: simple
질문 수: 5
설정: context_length=2048, max_tokens=256, num_batch=512
============================================================
```

### 2. 각 모델별 처리

```
[1/13] EEVE-Korean-10.8B-v1.0
------------------------------------------------------------
  모델이 설치되지 않음. 다운로드 시작...
  모델 다운로드 중: EEVE-Korean-10.8B-v1.0...
    pulling manifest
    downloading...
    진행률: 45.2% (1234/2734)
  ✅ 모델 다운로드 완료: EEVE-Korean-10.8B-v1.0
  모델 사전 로드 중...
  벤치마크 실행 중...

[1/5] 질문 (simple): 웹북 시스템의 핵심 원칙은 무엇인가?...
  완료: 총 245.23초 (TTFT: 198.23초, 생성: 45.12초)

[2/5] 질문 (simple): 로컬 전용 데이터 저장이란 무엇인가?...
  완료: 총 120.45초 (TTFT: 87.48초, 생성: 31.26초)

...

  ✅ 완료 (평균 응답 시간: 245.23초)
```

### 3. 결과 저장

```
============================================================
결과 저장 중...
============================================================
✅ 상세 결과 저장: data\benchmark_results\multi_model_benchmark_20260112_143022.csv
✅ 요약 통계 저장: data\benchmark_results\multi_model_benchmark_summary_20260112_143022.csv
```

## 결과 파일

### 1. 상세 결과 CSV

**파일명:** `multi_model_benchmark_YYYYMMDD_HHMMSS.csv`

**헤더:**
```csv
model_name,question_num,question,complexity,t8_embedding_model_loading,t1_embedding,t2_vector_search,t3_hybrid_search,t4_prompt_construction,t8_llm_model_loading,t5_ttft,t6_generation,t7_total,num_search_results,answer_length,query_length,answer
```

**데이터 예시:**
```csv
qwen2.5:1.5b,1,"웹북 시스템의 핵심 원칙은 무엇인가?",simple,0.199,0.199,0.059,0.0,0.0,0.0,2.38,21.88,24.56,3,267,20,"웹북 시스템의 핵심 원칙은..."
```

### 2. 요약 통계 CSV

**파일명:** `multi_model_benchmark_summary_YYYYMMDD_HHMMSS.csv`

**헤더:**
```csv
model_name,total_questions,avg_total_time,min_total_time,max_total_time,avg_ttft,avg_generation_time,avg_embedding_time,avg_vector_search_time,avg_llm_model_loading_time
```

**데이터 예시:**
```csv
qwen2.5:1.5b,5,227.38,99.59,476.66,187.15,39.62,0.169,0.018,0.0
EEVE-Korean-10.8B-v1.0,5,245.23,120.45,512.34,198.23,45.12,0.169,0.018,0.0
```

## Excel에서 결과 확인

CSV 파일은 UTF-8 with BOM 인코딩으로 저장되어 Excel에서 바로 열 수 있습니다:

1. Excel 실행
2. 파일 열기 → `multi_model_benchmark_summary_YYYYMMDD_HHMMSS.csv` 선택
3. 데이터가 자동으로 표시됨

**요약 통계 CSV를 Excel에서 정렬하여 성능 비교:**
- `avg_total_time` 컬럼으로 정렬하여 가장 빠른 모델 확인
- `avg_ttft` 컬럼으로 TTFT 비교
- `avg_generation_time` 컬럼으로 생성 속도 비교

## 문제 해결

### 문제 1: "Ollama 서버 연결 실패"

**증상:**
```
❌ Ollama 서버가 실행되지 않았습니다.
```

**해결 방법:**
```powershell
# Ollama 서버 실행 확인
ollama list

# 서버가 실행되지 않은 경우, 새 터미널에서 실행
ollama serve
```

### 문제 2: "모델을 찾을 수 없음"

**증상:**
```
⚠️  모델이 설치되지 않음. 건너뜁니다.
```

**해결 방법:**
```powershell
# 모델 수동 다운로드
ollama pull 모델명

# 예시
ollama pull qwen2.5:1.5b
```

### 문제 3: "문서가 인덱싱되지 않음"

**증상:**
```
벤치마크 실행 중 오류 발생
```

**해결 방법:**
```powershell
# 문서 인덱싱
python -m src.cli index sample_doc.txt
```

### 문제 4: 다운로드 중 네트워크 오류

**증상:**
```
❌ 모델 다운로드 실패
재시도 1/2...
```

**해결 방법:**
- 자동으로 3회까지 재시도합니다
- 계속 실패하는 경우 네트워크 연결 확인
- 또는 `--skip-download` 옵션으로 이미 다운로드된 모델만 테스트

### 문제 5: 메모리 부족

**증상:**
- 큰 모델(10B+) 테스트 시 메모리 부족 오류

**해결 방법:**
- 다른 애플리케이션 종료
- 작은 모델부터 테스트
- 또는 큰 모델을 제외하고 테스트:
  ```powershell
  python -m src.cli benchmark-multi --models "qwen2.5:1.5b,gemma-2-2b"
  ```

### 문제 6: 테스트 중단

**증상:**
- Ctrl+C로 테스트 중단

**해결 방법:**
- 부분 결과가 저장될 수 있습니다
- 다음 실행 시 `--skip-download` 옵션 사용하여 이미 테스트한 모델 건너뛰기

## 권장 테스트 순서

### 1단계: 빠른 검증 (5-10분)

```powershell
# 이미 다운로드된 모델 1-2개로 빠른 테스트
python -m src.cli benchmark-multi \
    --models "qwen2.5:1.5b" \
    --skip-download \
    --questions simple
```

### 2단계: 소규모 테스트 (30분-1시간)

```powershell
# 작은 모델들만 다운로드 및 테스트
python -m src.cli benchmark-multi \
    --models "qwen2.5:1.5b,gemma-2-2b,HyperCLOVA X SEED 1.5B" \
    --questions simple
```

### 3단계: 전체 테스트 (2.5-4.5시간)

```powershell
# 모든 모델 다운로드 및 테스트
python -m src.cli benchmark-multi --questions simple
```

## 결과 분석 팁

### 1. Excel에서 성능 비교

1. 요약 통계 CSV 열기
2. `avg_total_time` 컬럼으로 정렬
3. 가장 빠른 모델과 가장 느린 모델 확인

### 2. 주요 지표 해석

- **avg_total_time**: 전체 응답 시간 (가장 중요)
- **avg_ttft**: 첫 토큰까지 시간 (사용자 체감 속도)
- **avg_generation_time**: 토큰 생성 시간
- **avg_llm_model_loading_time**: 모델 로딩 시간 (keep_alive로 0에 가까워야 함)

### 3. 모델 선택 기준

- **속도 우선**: `avg_total_time`이 가장 작은 모델
- **품질 우선**: 답변 품질을 확인하고 적절한 속도의 모델 선택
- **메모리 제약**: 작은 모델(1.5B-2B) 선택

## 추가 정보

### 모델 목록 확인

```powershell
# Ollama에 설치된 모델 목록 확인
ollama list
```

### 디스크 공간 확인

13개 모델의 총 크기는 약 50-100GB입니다. 충분한 디스크 공간이 있는지 확인하세요.

### 테스트 중단 및 재개

테스트 중단 시:
- 이미 완료된 모델의 결과는 저장됩니다
- 다음 실행 시 `--skip-download` 옵션 사용
- 특정 모델만 테스트하려면 `--models` 옵션 사용

---

## 빠른 참조

```powershell
# 가장 기본적인 사용법
python -m src.cli benchmark-multi

# 빠른 테스트 (이미 다운로드된 모델)
python -m src.cli benchmark-multi --skip-download --models "qwen2.5:1.5b"

# 특정 모델만 테스트
python -m src.cli benchmark-multi --models "qwen2.5:1.5b,gemma-2-2b"

# 도움말
python -m src.cli benchmark-multi --help
```
