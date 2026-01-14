# 성능 테스트 가이드

작성 일자: 2026년 1월 11일  
목적: 질문-답변 프로세스의 성능 측정 및 벤치마크 표준 수립

---

## 목차

1. [성능 영향 요소 분석](#1-성능-영향-요소-분석)
2. [성능 테스트 표준](#2-성능-테스트-표준)
3. [표준 질문 세트](#3-표준-질문-세트)
4. [측정 지표 및 방법](#4-측정-지표-및-방법)
5. [성능 테스트 실행 방법](#5-성능-테스트-실행-방법)

---

## 1. 성능 영향 요소 분석

질문-답변 프로세스에서 성능에 영향을 미치는 모든 요소를 기능, 모델명, 성능 영향도 순으로 나열합니다.

### 1.1 질의 임베딩 생성 단계

| 기능 | 모델/라이브러리 | 성능 영향도 | 설명 |
|------|----------------|------------|------|
| **질의 텍스트 임베딩 생성** | `dragonkue/multilingual-e5-small-ko-v2` (450MB) | ⭐⭐⭐ 중간 | 질의를 벡터로 변환하는 과정. 모델 크기와 질의 길이에 비례하여 시간 소요. 일반적으로 0.1-0.5초 소요. |
| **임베딩 모델 로딩** | `sentence-transformers` | ⭐⭐⭐⭐ 높음 | 첫 실행 시 모델을 메모리에 로드. 약 2-5초 소요 (모델 크기 450MB). 이후 재사용 시 0초. |
| **배치 처리** | `sentence-transformers` | ⭐⭐ 낮음 | 단일 질의이므로 배치 처리 영향 없음. |

**성능 영향 요약:**
- 첫 실행: 약 2-5초 (모델 로딩) + 0.1-0.5초 (임베딩 생성) = **2.5-5.5초**
- 이후 실행: 약 **0.1-0.5초** (임베딩 생성만)

**설정 파일 위치:** `config/config.json` - `embedding_model`

---

### 1.2 벡터 검색 단계

| 기능 | 모델/라이브러리 | 성능 영향도 | 설명 |
|------|----------------|------------|------|
| **ChromaDB 벡터 검색** | `ChromaDB` (HNSW 인덱스, 코사인 유사도) | ⭐⭐⭐ 중간 | 벡터 유사도 검색. 데이터베이스 크기와 검색 결과 수(`n_results`)에 비례. 일반적으로 0.05-0.3초 소요. |
| **검색 결과 수** | `max_search_results` (config: 3) | ⭐⭐ 낮음 | 검색 결과 수가 많을수록 약간 느려짐. 3개 결과 기준 0.05-0.2초. |
| **데이터베이스 크기** | ChromaDB 컬렉션 크기 | ⭐⭐⭐ 중간 | 문서 수가 많을수록 검색 시간 증가. 100개 문서: 0.05초, 1000개: 0.1초, 10000개: 0.3초 (예상). |

**성능 영향 요약:**
- 일반적인 경우: 약 **0.05-0.3초**
- 대용량 데이터베이스 (10,000+ 문서): 약 **0.3-1.0초**

**설정 파일 위치:** `config/config.json` - `max_search_results` (현재: 3)

---

### 1.3 하이브리드 검색 단계

| 기능 | 모델/라이브러리 | 성능 영향도 | 설명 |
|------|----------------|------------|------|
| **BM25 키워드 검색** | `rank-bm25` | ⭐⭐ 낮음 | BM25 인덱스 기반 키워드 검색. 일반적으로 0.01-0.1초 소요. |
| **BM25 인덱스 구축** | `rank-bm25` | ⭐⭐⭐⭐ 높음 | 문서 인덱싱 시 한 번만 수행. 인덱싱 시 약 0.5-2초 소요 (문서 수에 비례). 질의 시에는 영향 없음. |
| **점수 통합** | 하이브리드 검색 로직 | ⭐ 낮음 | 벡터 점수와 BM25 점수 가중치 통합. 0.001-0.01초 소요. |
| **가중치 설정** | `vector_search_weight` (0.7), `bm25_weight` (0.3) | ⭐ 낮음 | 가중치 자체는 성능에 영향 없음. 결과 품질에만 영향. |

**성능 영향 요약:**
- 질의 시: 약 **0.01-0.1초** (BM25 검색 + 점수 통합)
- 인덱싱 시: 약 **0.5-2초** (BM25 인덱스 구축, 한 번만)

**설정 파일 위치:** `config/config.json` - `vector_search_weight` (0.7), `bm25_weight` (0.3)

---

### 1.4 프롬프트 구성 단계

| 기능 | 모델/라이브러리 | 성능 영향도 | 설명 |
|------|----------------|------------|------|
| **프롬프트 템플릿 구성** | Python 문자열 처리 | ⭐ 매우 낮음 | 검색 결과를 프롬프트 형식으로 구성. 0.001초 미만. |
| **컨텍스트 문서 결합** | Python 문자열 처리 | ⭐⭐ 낮음 | 검색된 문서들을 컨텍스트로 결합. 문서 수와 길이에 비례. 3개 결과 기준 약 0.001-0.01초. |
| **시스템 프롬프트 추가** | Python 문자열 처리 | ⭐ 매우 낮음 | 시스템 프롬프트 추가. 0.001초 미만. |

**성능 영향 요약:**
- 일반적인 경우: 약 **0.001-0.01초**

---

### 1.5 LLM 답변 생성 단계

| 기능 | 모델/라이브러리 | 성능 영향도 | 설명 |
|------|----------------|------------|------|
| **모델 로딩** | `qwen2.5:1.5b` (2GB) | ⭐⭐⭐⭐⭐ 매우 높음 | 첫 실행 시 Ollama 서버가 모델을 메모리에 로드. 약 10-30초 소요 (CPU 환경). 이후 재사용 시 0초. |
| **첫 토큰 생성 시간 (TTFT)** | `qwen2.5:1.5b` | ⭐⭐⭐⭐ 높음 | 프롬프트 처리 후 첫 토큰이 생성되는 시간. CPU 환경: 2-10초, GPU 환경: 0.5-2초. |
| **토큰 생성 속도** | `qwen2.5:1.5b` | ⭐⭐⭐⭐ 높음 | 초당 생성 토큰 수. CPU 환경: 5-15 tokens/sec, GPU 환경: 30-60 tokens/sec. |
| **생성 토큰 수** | `ollama_max_tokens` (config: 512) | ⭐⭐⭐ 중간 | 생성할 최대 토큰 수. 512 토큰 기준 CPU: 30-100초, GPU: 8-17초. |
| **컨텍스트 길이** | `ollama_context_length` (config: 8192) | ⭐⭐ 낮음 | 최대 컨텍스트 길이. 실제 사용 길이에 따라 약간의 영향. |
| **타임아웃 설정** | `ollama_timeout` (config: 600초) | ⭐ 낮음 | 타임아웃 자체는 성능에 영향 없음. 안전장치 역할. |

**성능 영향 요약:**
- 첫 실행 (모델 로딩 포함): 약 **10-30초** (모델 로딩) + **2-10초** (TTFT) + **30-100초** (512 토큰 생성, CPU) = **42-140초**
- 이후 실행 (모델 이미 로드됨): 약 **2-10초** (TTFT) + **30-100초** (512 토큰 생성, CPU) = **32-110초**
- GPU 환경: 약 **0.5-2초** (TTFT) + **8-17초** (512 토큰 생성) = **8.5-19초**

**설정 파일 위치:** `config/config.json`
- `ollama_model`: "qwen2.5:1.5b"
- `ollama_max_tokens`: 512
- `ollama_context_length`: 8192
- `ollama_timeout`: 600

---

### 1.6 전체 프로세스 성능 요약

#### CPU 환경 (일반적인 경우)

| 단계 | 첫 실행 | 이후 실행 |
|------|---------|----------|
| 1. 질의 임베딩 생성 | 2.5-5.5초 | 0.1-0.5초 |
| 2. 벡터 검색 | 0.05-0.3초 | 0.05-0.3초 |
| 3. 하이브리드 검색 | 0.01-0.1초 | 0.01-0.1초 |
| 4. 프롬프트 구성 | 0.001-0.01초 | 0.001-0.01초 |
| 5. LLM 답변 생성 | 42-140초 | 32-110초 |
| **전체 소요 시간** | **45-146초** | **32-111초** |

#### GPU 환경 (가속화된 경우)

| 단계 | 첫 실행 | 이후 실행 |
|------|---------|----------|
| 1. 질의 임베딩 생성 | 2.5-5.5초 | 0.1-0.5초 |
| 2. 벡터 검색 | 0.05-0.3초 | 0.05-0.3초 |
| 3. 하이브리드 검색 | 0.01-0.1초 | 0.01-0.1초 |
| 4. 프롬프트 구성 | 0.001-0.01초 | 0.001-0.01초 |
| 5. LLM 답변 생성 | 18.5-29초 | 8.5-19초 |
| **전체 소요 시간** | **21-35초** | **9-20초** |

**주요 병목 지점:**
1. **LLM 답변 생성** (가장 큰 영향, 80-95%의 시간 소요)
2. **모델 로딩** (첫 실행 시만, 10-30초)
3. **임베딩 모델 로딩** (첫 실행 시만, 2-5초)

---

## 2. 성능 테스트 표준

### 2.1 테스트 환경 요구사항

#### 하드웨어 사양 기록
- CPU: 모델명, 코어 수, 클럭 속도
- RAM: 총 용량, 사용 가능 용량
- GPU: 모델명, VRAM 용량 (GPU 사용 시)
- 저장장치: SSD/HDD, 읽기 속도

#### 소프트웨어 환경 기록
- OS: Windows/macOS/Linux 버전
- Python 버전: 3.10 이상
- Ollama 버전: 확인 필요
- 모델 버전: qwen2.5:1.5b

#### 시스템 상태
- 백그라운드 프로세스 최소화
- 네트워크 연결 상태 (임베딩 모델 다운로드 시)
- 메모리 사용량 (테스트 전/후)

---

### 2.2 테스트 전 준비사항

1. **벡터 데이터베이스 준비**
   - 표준 테스트 문서 세트 인덱싱 완료
   - 데이터베이스 크기 기록 (문서 수, 청크 수)

2. **모델 상태 확인**
   - Ollama 서버 실행 중
   - 모델 다운로드 완료 확인: `ollama list`
   - 임베딩 모델 캐시 확인

3. **환경 초기화**
   - 첫 실행 테스트: Ollama 서버 재시작 (`ollama serve` 재시작)
   - 이후 실행 테스트: 모델이 이미 로드된 상태

---

## 3. 표준 질문 세트

다양한 복잡도와 길이의 질문으로 성능을 측정합니다.

### 3.1 단순 질문 (Short & Simple)

**목적:** 기본적인 검색 및 생성 성능 측정

1. **질문:** "RAG 시스템이란 무엇인가?"
   - 예상 답변 길이: 짧음 (50-100 토큰)
   - 복잡도: 낮음
   - 검색 난이도: 낮음

2. **질문:** "벡터 검색의 장점은?"
   - 예상 답변 길이: 중간 (100-200 토큰)
   - 복잡도: 낮음
   - 검색 난이도: 낮음

3. **질문:** "임베딩 모델은 무엇인가?"
   - 예상 답변 길이: 중간 (100-200 토큰)
   - 복잡도: 낮음
   - 검색 난이도: 낮음

---

### 3.2 중간 복잡도 질문 (Medium Complexity)

**목적:** 여러 문서를 참조하는 답변 생성 성능 측정

4. **질문:** "하이브리드 검색이 벡터 검색보다 우수한 이유를 설명하시오."
   - 예상 답변 길이: 중간-길음 (200-400 토큰)
   - 복잡도: 중간
   - 검색 난이도: 중간

5. **질문:** "RAG 시스템의 전체 프로세스를 단계별로 설명하시오."
   - 예상 답변 길이: 길음 (300-500 토큰)
   - 복잡도: 중간
   - 검색 난이도: 중간

6. **질문:** "임베딩 모델 선택 시 고려해야 할 요소들은 무엇인가?"
   - 예상 답변 길이: 중간-길음 (200-400 토큰)
   - 복잡도: 중간
   - 검색 난이도: 중간

---

### 3.3 복잡한 질문 (Complex & Long)

**목적:** 긴 컨텍스트 처리 및 복잡한 추론 성능 측정

7. **질문:** "현재 시스템에서 사용 중인 모델들의 성능 특성을 비교하고, 각 모델이 시스템 성능에 미치는 영향을 분석하시오."
   - 예상 답변 길이: 매우 길음 (400-600 토큰)
   - 복잡도: 높음
   - 검색 난이도: 높음

8. **질문:** "성능 최적화를 위해 어떤 설정값들을 조정할 수 있으며, 각 설정이 응답 시간에 미치는 영향을 설명하시오."
   - 예상 답변 길이: 매우 길음 (400-600 토큰)
   - 복잡도: 높음
   - 검색 난이도: 높음

9. **질문:** "벡터 검색과 BM25 검색을 결합한 하이브리드 검색의 작동 원리와 장단점을 상세히 설명하시오."
   - 예상 답변 길이: 매우 길음 (400-600 토큰)
   - 복잡도: 높음
   - 검색 난이도: 높음

---

### 3.4 특수 케이스 질문 (Edge Cases)

**목적:** 엣지 케이스 처리 성능 측정

10. **질문:** "존재하지 않는 정보에 대해 질문합니다. 이 시스템은 어떻게 동작하나요?"
    - 예상 답변 길이: 중간 (100-200 토큰)
    - 복잡도: 중간
    - 검색 난이도: 매우 높음 (관련 문서 없음)

11. **질문:** "매우 짧은 질문: 'RAG?'"
    - 예상 답변 길이: 짧음 (50-100 토큰)
    - 복잡도: 낮음
    - 검색 난이도: 중간

12. **질문:** "매우 긴 질문: 'RAG 시스템에서 문서를 인덱싱하는 과정, 벡터 검색을 수행하는 방법, 하이브리드 검색의 구현, LLM을 통한 답변 생성, 그리고 출처 인용 시스템의 작동 원리를 모두 포함하여 전체 프로세스를 상세히 설명하시오.'"
    - 예상 답변 길이: 매우 길음 (500-700 토큰)
    - 복잡도: 매우 높음
    - 검색 난이도: 높음

---

## 4. 측정 지표 및 방법

### 4.1 측정 지표 정의

#### T1: 질의 임베딩 생성 시간 (Query Embedding Time)
- **정의:** 질의 텍스트를 벡터로 변환하는 데 소요된 시간
- **측정 시점:** `EmbeddingGenerator.generate_single()` 호출 시작 ~ 종료
- **단위:** 초 (소수점 3자리)
- **예상 범위:** 0.1-0.5초 (모델 로딩 제외)

#### T2: 벡터 검색 시간 (Vector Search Time)
- **정의:** ChromaDB에서 유사 문서를 검색하는 데 소요된 시간
- **측정 시점:** `ChromaManager.search()` 호출 시작 ~ 종료
- **단위:** 초 (소수점 3자리)
- **예상 범위:** 0.05-0.3초

#### T3: 하이브리드 검색 시간 (Hybrid Search Time)
- **정의:** BM25 검색과 점수 통합에 소요된 시간
- **측정 시점:** `HybridSearch.search()` 호출 시작 ~ 종료
- **단위:** 초 (소수점 3자리)
- **예상 범위:** 0.01-0.1초

#### T4: 프롬프트 구성 시간 (Prompt Construction Time)
- **정의:** 검색 결과를 프롬프트 형식으로 구성하는 데 소요된 시간
- **측정 시점:** `RAGPipeline._build_prompt()` 호출 시작 ~ 종료
- **단위:** 초 (소수점 3자리)
- **예상 범위:** 0.001-0.01초

#### T5: 첫 토큰 생성 시간 - TTFT (Time To First Token)
- **정의:** LLM이 프롬프트를 받은 후 첫 번째 토큰을 생성하기까지의 시간
- **측정 시점:** `OllamaClient.generate()` 호출 시작 ~ 첫 토큰 수신
- **단위:** 초 (소수점 2자리)
- **예상 범위:** 
  - CPU: 2-10초
  - GPU: 0.5-2초

#### T6: 전체 토큰 생성 시간 (Total Generation Time)
- **정의:** 첫 토큰부터 마지막 토큰까지 생성하는 데 소요된 시간
- **측정 시점:** 첫 토큰 수신 ~ 마지막 토큰 수신
- **단위:** 초 (소수점 2자리)
- **예상 범위:**
  - CPU (512 토큰): 30-100초
  - GPU (512 토큰): 8-17초

#### T7: 전체 응답 시간 (Total Response Time)
- **정의:** 질의 입력부터 최종 답변 완료까지의 전체 시간
- **측정 시점:** 질의 입력 ~ 답변 완료
- **단위:** 초 (소수점 2자리)
- **계산식:** T1 + T2 + T3 + T4 + T5 + T6
- **예상 범위:**
  - CPU (첫 실행): 45-146초
  - CPU (이후 실행): 32-111초
  - GPU (첫 실행): 21-35초
  - GPU (이후 실행): 9-20초

#### T8: 모델 로딩 시간 (Model Loading Time, 첫 실행 시만)
- **정의:** 임베딩 모델과 LLM 모델을 메모리에 로드하는 데 소요된 시간
- **측정 시점:** 
  - 임베딩 모델: `EmbeddingGenerator.__init__()` ~ 모델 로드 완료
  - LLM 모델: Ollama 서버가 모델을 로드하는 시간 (간접 측정)
- **단위:** 초 (소수점 2자리)
- **예상 범위:**
  - 임베딩 모델: 2-5초
  - LLM 모델: 10-30초

---

### 4.2 측정 방법

#### 방법 1: 코드에 타이밍 추가 (권장)

각 단계에 `time.time()` 또는 `time.perf_counter()`를 사용하여 시간 측정:

```python
import time

# T1: 질의 임베딩 생성 시간
start_t1 = time.perf_counter()
query_embedding = embedding_generator.generate_single(query_text)
t1 = time.perf_counter() - start_t1

# T2: 벡터 검색 시간
start_t2 = time.perf_counter()
vector_results = chroma_manager.search(query_embedding, n_results=3)
t2 = time.perf_counter() - start_t2

# T3: 하이브리드 검색 시간
start_t3 = time.perf_counter()
search_results = hybrid_search.search(query_text, vector_results, n_results=3)
t3 = time.perf_counter() - start_t3

# T4: 프롬프트 구성 시간
start_t4 = time.perf_counter()
full_prompt = rag_pipeline._build_prompt(query_text, context_docs)
t4 = time.perf_counter() - start_t4

# T5, T6: LLM 생성 시간 (스트리밍 응답 사용)
start_t5 = time.perf_counter()
first_token_time = None
last_token_time = None
token_count = 0

for chunk in ollama_client.generate_stream(full_prompt):
    if first_token_time is None:
        first_token_time = time.perf_counter()
        t5 = first_token_time - start_t5  # TTFT
    token_count += 1
    last_token_time = time.perf_counter()

t6 = last_token_time - first_token_time  # 전체 토큰 생성 시간
t7 = last_token_time - start_t1  # 전체 응답 시간
```

#### 방법 2: 프로파일링 도구 사용

Python 프로파일러를 사용하여 상세한 성능 분석:

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# 질의 실행
rag_pipeline.query(query_text, n_results=3)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)  # 상위 20개 함수 출력
```

#### 방법 3: 외부 도구 사용

- **Windows:** 작업 관리자, Resource Monitor
- **Python:** `memory_profiler`, `line_profiler`
- **Ollama:** Ollama API의 응답 메타데이터 (가능한 경우)

---

### 4.3 측정 결과 기록 형식

각 질문에 대해 다음 형식으로 기록:

```markdown
## 질문 N: [질문 내용]

### 환경 정보
- 날짜/시간: YYYY-MM-DD HH:MM:SS
- CPU: [모델명]
- RAM: [용량] GB
- GPU: [모델명] (또는 없음)
- Ollama 버전: [버전]
- 모델: qwen2.5:1.5b

### 측정 결과 (초)
| 지표 | 값 | 비고 |
|------|-----|------|
| T1: 질의 임베딩 생성 | 0.XXX | 모델 로딩 포함/제외 |
| T2: 벡터 검색 | 0.XXX | |
| T3: 하이브리드 검색 | 0.XXX | |
| T4: 프롬프트 구성 | 0.XXX | |
| T5: 첫 토큰 생성 (TTFT) | X.XX | |
| T6: 전체 토큰 생성 | XX.XX | 생성된 토큰 수: XXX |
| T7: 전체 응답 시간 | XX.XX | |
| T8: 모델 로딩 (첫 실행) | XX.XX | 해당 시에만 |

### 추가 정보
- 검색된 문서 수: X
- 생성된 토큰 수: XXX
- 답변 길이: XXX 자
- 메모리 사용량: XXX MB (테스트 전/후)
```

---

## 5. 성능 테스트 실행 방법

### 5.1 수동 테스트 스크립트

다음 Python 스크립트를 사용하여 성능 테스트를 자동화할 수 있습니다:

```python
# performance_test.py
import time
from src.cli.main import RAGCLI

# 표준 질문 세트
standard_questions = [
    "RAG 시스템이란 무엇인가?",
    "벡터 검색의 장점은?",
    "임베딩 모델은 무엇인가?",
    "하이브리드 검색이 벡터 검색보다 우수한 이유를 설명하시오.",
    "RAG 시스템의 전체 프로세스를 단계별로 설명하시오.",
    "임베딩 모델 선택 시 고려해야 할 요소들은 무엇인가?",
    "현재 시스템에서 사용 중인 모델들의 성능 특성을 비교하고, 각 모델이 시스템 성능에 미치는 영향을 분석하시오.",
    "성능 최적화를 위해 어떤 설정값들을 조정할 수 있으며, 각 설정이 응답 시간에 미치는 영향을 설명하시오.",
    "벡터 검색과 BM25 검색을 결합한 하이브리드 검색의 작동 원리와 장단점을 상세히 설명하시오.",
    "존재하지 않는 정보에 대해 질문합니다. 이 시스템은 어떻게 동작하나요?",
    "RAG?",
    "RAG 시스템에서 문서를 인덱싱하는 과정, 벡터 검색을 수행하는 방법, 하이브리드 검색의 구현, LLM을 통한 답변 생성, 그리고 출처 인용 시스템의 작동 원리를 모두 포함하여 전체 프로세스를 상세히 설명하시오."
]

def run_performance_test():
    cli = RAGCLI()
    
    results = []
    
    for i, question in enumerate(standard_questions, 1):
        print(f"\n{'='*60}")
        print(f"질문 {i}: {question}")
        print(f"{'='*60}\n")
        
        start_total = time.perf_counter()
        
        # 질의 실행 (내부적으로 시간 측정 필요)
        cli.query(question, n_results=3)
        
        end_total = time.perf_counter()
        total_time = end_total - start_total
        
        results.append({
            'question_num': i,
            'question': question,
            'total_time': total_time
        })
        
        print(f"\n총 소요 시간: {total_time:.2f}초\n")
    
    # 결과 요약
    print("\n" + "="*60)
    print("성능 테스트 결과 요약")
    print("="*60)
    for result in results:
        print(f"질문 {result['question_num']}: {result['total_time']:.2f}초")
    
    avg_time = sum(r['total_time'] for r in results) / len(results)
    print(f"\n평균 응답 시간: {avg_time:.2f}초")

if __name__ == '__main__':
    run_performance_test()
```

### 5.2 상세 측정 스크립트 (권장)

각 단계별 시간을 측정하는 상세한 스크립트:

```python
# detailed_performance_test.py
import time
import json
from datetime import datetime
from src.embedding.embedding_generator import EmbeddingGenerator
from src.vector_db.chroma_manager import ChromaManager
from src.search.hybrid_search import HybridSearch
from src.llm.rag_pipeline import RAGPipeline
from src.llm.ollama_client import OllamaClient

def measure_performance(query_text: str, config_path: str = "config/config.json"):
    """상세한 성능 측정"""
    
    # 설정 로드
    import json
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
        # 주석 제거 (간단한 처리)
        lines = []
        for line in content.split('\n'):
            if '//' in line:
                line = line[:line.index('//')]
            lines.append(line)
        config = json.loads('\n'.join(lines))
    
    # 컴포넌트 초기화
    embedding_gen = EmbeddingGenerator(config.get("embedding_model", "dragonkue/multilingual-e5-small-ko-v2"))
    chroma_manager = ChromaManager(persist_directory="data/chroma_db")
    hybrid_search = HybridSearch(
        vector_search_weight=config.get("vector_search_weight", 0.7),
        bm25_weight=config.get("bm25_weight", 0.3)
    )
    ollama_client = OllamaClient(
        model_name=config.get("ollama_model", "qwen2.5:1.5b"),
        context_length=config.get("ollama_context_length", 8192)
    )
    rag_pipeline = RAGPipeline(
        chroma_manager=chroma_manager,
        embedding_generator=embedding_gen,
        ollama_client=ollama_client,
        hybrid_search=hybrid_search,
        max_tokens=config.get("ollama_max_tokens", 512)
    )
    
    # BM25 인덱스 구축 (필요 시)
    all_docs = chroma_manager.collection.get()['documents']
    if all_docs:
        hybrid_search.build_bm25_index(all_docs)
    
    results = {
        'query': query_text,
        'timestamp': datetime.now().isoformat(),
        'timings': {}
    }
    
    # T1: 질의 임베딩 생성
    start_t1 = time.perf_counter()
    query_embedding = embedding_gen.generate_single(query_text)
    t1 = time.perf_counter() - start_t1
    results['timings']['t1_embedding'] = round(t1, 3)
    
    # T2: 벡터 검색
    start_t2 = time.perf_counter()
    vector_results = chroma_manager.search(
        query_embedding=query_embedding,
        n_results=config.get("max_search_results", 3)
    )
    t2 = time.perf_counter() - start_t2
    results['timings']['t2_vector_search'] = round(t2, 3)
    
    # T3: 하이브리드 검색
    start_t3 = time.perf_counter()
    search_results = hybrid_search.search(
        query=query_text,
        vector_results=vector_results,
        n_results=config.get("max_search_results", 3)
    )
    t3 = time.perf_counter() - start_t3
    results['timings']['t3_hybrid_search'] = round(t3, 3)
    
    # T4: 프롬프트 구성 (간접 측정)
    start_t4 = time.perf_counter()
    context_docs = [result['document'] for result in search_results]
    # 프롬프트 구성은 RAGPipeline 내부에서 수행되므로 전체 쿼리 시간에서 추정
    t4 = time.perf_counter() - start_t4
    results['timings']['t4_prompt_construction'] = round(t4, 3)
    
    # T5, T6: LLM 생성 (스트리밍 없이 전체 시간 측정)
    start_t5 = time.perf_counter()
    response = rag_pipeline.query(
        query_text=query_text,
        n_results=config.get("max_search_results", 3),
        include_citations=True
    )
    end_t5 = time.perf_counter()
    
    # TTFT와 전체 생성 시간은 Ollama 클라이언트 내부에서 측정 필요
    # 여기서는 전체 LLM 시간만 측정
    t5_t6_total = end_t5 - start_t5
    results['timings']['t5_t6_llm_total'] = round(t5_t6_total, 2)
    
    # T7: 전체 응답 시간
    t7 = time.perf_counter() - start_t1
    results['timings']['t7_total_response'] = round(t7, 2)
    
    # 추가 정보
    results['metadata'] = {
        'num_search_results': len(search_results),
        'answer_length': len(response.get('answer', '')),
        'num_sources': len(response.get('sources', []))
    }
    
    return results

if __name__ == '__main__':
    questions = [
        "RAG 시스템이란 무엇인가?",
        "벡터 검색의 장점은?",
        # ... 나머지 질문들
    ]
    
    all_results = []
    for i, question in enumerate(questions, 1):
        print(f"\n질문 {i}: {question}")
        result = measure_performance(question)
        all_results.append(result)
        print(f"총 소요 시간: {result['timings']['t7_total_response']:.2f}초")
    
    # 결과 저장
    with open('performance_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print("\n결과가 performance_test_results.json에 저장되었습니다.")
```

### 5.3 테스트 실행 순서

1. **환경 준비**
   ```powershell
   # 가상환경 활성화
   .venv\Scripts\activate
   
   # Ollama 서버 재시작 (첫 실행 테스트용)
   # 별도 터미널에서: ollama serve
   ```

2. **데이터베이스 준비**
   ```powershell
   # 표준 테스트 문서 인덱싱
   python -m src.cli index sample_doc.txt
   ```

3. **첫 실행 테스트 실행**
   ```powershell
   python detailed_performance_test.py
   ```

4. **이후 실행 테스트 실행**
   - Ollama 서버는 그대로 유지 (모델이 메모리에 로드된 상태)
   - 같은 스크립트 재실행

5. **결과 분석**
   - `performance_test_results.json` 파일 확인
   - 각 질문별 시간 분석
   - 평균, 최소, 최대 시간 계산

---

## 부록: 성능 최적화 권장사항

### A.1 설정값 조정

| 설정 | 현재 값 | 최적화 권장값 | 영향 |
|------|---------|--------------|------|
| `ollama_max_tokens` | 512 | 256-1024 | 토큰 수에 비례하여 생성 시간 증가 |
| `max_search_results` | 3 | 3-5 | 검색 시간 약간 증가, 답변 품질 향상 |
| `vector_search_weight` | 0.7 | 0.6-0.8 | 성능 영향 없음, 품질에만 영향 |
| `ollama_context_length` | 8192 | 4096-8192 | 실제 사용 길이에 따라 약간의 영향 |

### A.2 하드웨어 최적화

- **GPU 사용:** Ollama가 GPU를 지원하는 경우, LLM 생성 시간이 크게 단축됨 (5-10배)
- **메모리 증설:** 모델 로딩 시간 단축, 대용량 데이터베이스 처리 향상
- **SSD 사용:** 벡터 데이터베이스 읽기 속도 향상

### A.3 소프트웨어 최적화

- **모델 캐싱:** 임베딩 모델과 LLM 모델을 메모리에 유지
- **배치 처리:** 여러 질의를 동시에 처리 (향후 구현)
- **비동기 처리:** I/O 작업을 비동기로 처리 (향후 구현)

---

**문서 버전:** 1.0  
**최종 업데이트:** 2026년 1월 11일
