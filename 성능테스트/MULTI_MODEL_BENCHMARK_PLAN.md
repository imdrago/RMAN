# 다중 모델 성능 테스트 계획

## 개요

13개의 Ollama 모델에 대해 자동으로 다운로드하고 성능 테스트를 수행하여 CSV 형식의 결과를 생성합니다.

## 테스트 환경 설정

### 1. 설정 변경 사항

#### 1.1 Ollama 모델 Keep Alive 설정
- **목적**: 모델을 메모리에 상주시켜 매 질문마다 로딩 시간 제거
- **방법**: 
  - `OllamaClient.generate_with_timing()` 및 `generate()` 메서드에 `keep_alive` 파라미터 추가
  - `keep_alive=-1` 설정 (무한정 메모리 유지)
  - 벤치마크 시작 전 모델 사전 로드 (더미 요청으로 모델을 메모리에 로드)

#### 1.2 성능 최적화 설정값
- `ollama_context_length`: 8192 → **2048**
- `ollama_max_tokens`: 512 → **256**
- `num_batch`: **512** (Ollama API 옵션으로 추가)

### 2. 테스트 대상 모델 목록 (13개)

```
1. EEVE-Korean-10.8B-v1.0
2. Solar-10.7B-Instruct-v1.0
3. gemma-2-9b-it
4. HyperCLOVA X SEED 1.5B
5. Gumini-1.5B
6. DeepSeek-R1 Distill Qwen-1.5B
7. Kanana Nano 2.1B
8. KoGPT Trinity 1.2B
9. mistral:7b-instruct-q4_K_M
10. neural-chat:7b
11. llama2:7b-q4
12. Gemma-2-2b
13. qwen2.5:1.5b (기준 모델, 비교용)
```

## 구현 계획

### 3. OllamaClient 수정

#### 3.1 Keep Alive 및 Num Batch 지원 추가
- `generate_with_timing()` 메서드에 `keep_alive` 파라미터 추가
- `generate()` 메서드에도 `keep_alive` 파라미터 추가
- Ollama API 호출 시 `keep_alive=-1` 옵션 전달
- `num_batch` 옵션 추가 (Ollama API의 `num_batch` 파라미터)

#### 3.2 모델 사전 로드 메서드 추가
- `preload_model()` 메서드 추가: 더미 요청으로 모델을 메모리에 로드
- `unload_model()` 메서드 추가: `keep_alive=0`으로 모델 언로드

### 4. 모델 다운로드 기능

#### 4.1 Ollama 모델 다운로드 유틸리티
- `src/performance/model_downloader.py` 생성
- `download_model(model_name: str)` 함수 구현
- Ollama API 또는 `ollama pull` 명령을 사용하여 모델 다운로드
- 다운로드 진행률 표시
- 다운로드 완료 확인

#### 4.2 다운로드 방법
- **방법 1 (권장)**: Ollama Python API 사용
  ```python
  client = Client(host="http://localhost:11434")
  client.pull(model_name, stream=True)  # 스트림으로 진행률 표시
  ```
- **방법 2**: subprocess로 `ollama pull` 명령 실행
  ```python
  subprocess.run(["ollama", "pull", model_name], check=True)
  ```

### 5. 다중 모델 벤치마크 스크립트

#### 5.1 `src/performance/multi_model_benchmark.py` 생성

**주요 기능:**
1. 모델 목록 로드
2. 각 모델에 대해:
   - 모델 다운로드 확인 및 다운로드 (없는 경우)
   - 모델별 설정 파일 생성 (context_length=2048, max_tokens=256, num_batch=512)
   - 이전 모델 언로드 (keep_alive=0)
   - 현재 모델 사전 로드 (keep_alive=-1로 더미 요청)
   - 벤치마크 실행 (`--questions simple`)
   - 결과 수집
3. 모든 결과를 CSV 파일로 통합 저장

**실행 흐름:**
```python
for model in model_list:
    # 1. 모델 다운로드 확인 및 다운로드
    if not model_exists(model):
        download_model(model)
    
    # 2. 모델별 설정 생성
    create_model_config(model, context_length=2048, max_tokens=256, num_batch=512)
    
    # 3. 이전 모델 언로드
    if previous_model:
        unload_model(previous_model)
    
    # 4. 현재 모델 사전 로드
    preload_model(model, keep_alive=-1)
    
    # 5. 벤치마크 실행
    results = run_benchmark(model, questions='simple')
    
    # 6. 결과 수집
    all_results.append({
        'model': model,
        'results': results
    })
    
    previous_model = model

# 7. CSV로 저장
save_results_to_csv(all_results)
```

### 6. CSV 결과 형식

#### 6.1 CSV 헤더 구조

```csv
model_name,question_num,question,complexity,t8_embedding_model_loading,t1_embedding,t2_vector_search,t3_hybrid_search,t4_prompt_construction,t8_llm_model_loading,t5_ttft,t6_generation,t7_total,num_search_results,answer_length,query_length,answer
```

#### 6.2 CSV 데이터 예시

```csv
qwen2.5:1.5b,1,"웹북 시스템의 핵심 원칙은 무엇인가?",simple,0.199,0.199,0.059,0.0,0.0,0.0,2.38,21.88,24.56,3,267,20,"웹북 시스템의 핵심 원칙은..."
qwen2.5:1.5b,2,"로컬 전용 데이터 저장이란 무엇인가?",simple,0.0,0.123,0.005,0.0,0.0,0.0,87.48,31.26,118.87,3,464,20,"로컬 전용 데이터 저장은..."
EEVE-Korean-10.8B-v1.0,1,"웹북 시스템의 핵심 원칙은 무엇인가?",simple,0.199,0.199,0.059,0.0,0.0,0.0,5.23,45.12,50.54,3,312,20,"웹북 시스템의 핵심 원칙은..."
```

#### 6.3 요약 통계 CSV (별도 파일)

```csv
model_name,total_questions,avg_total_time,min_total_time,max_total_time,avg_ttft,avg_generation_time,avg_embedding_time,avg_vector_search_time
qwen2.5:1.5b,5,227.38,99.59,476.66,187.15,39.62,0.169,0.018
EEVE-Korean-10.8B-v1.0,5,245.23,120.45,512.34,198.23,45.12,0.169,0.018
```

### 7. ResultsManager 확장

#### 7.1 CSV 저장 기능 추가
- `save_results_to_csv()` 메서드 추가
- `save_summary_to_csv()` 메서드 추가 (요약 통계용)
- CSV 인코딩: UTF-8 with BOM (Excel 호환성)
- 큰따옴표로 필드 감싸기 (쉼표, 줄바꿈 포함 가능)

#### 7.2 CSV 파일 구조
```
data/benchmark_results/
├── multi_model_benchmark_YYYYMMDD_HHMMSS.csv (상세 결과)
└── multi_model_benchmark_summary_YYYYMMDD_HHMMSS.csv (요약 통계)
```

### 8. CLI 명령 추가

#### 8.1 `src/cli/main.py` 수정
- `benchmark-multi` 서브커맨드 추가
- 옵션:
  - `--models`: 테스트할 모델 목록 (파일 경로 또는 쉼표 구분)
  - `--questions`: 질문 복잡도 (simple, medium, complex, all)
  - `--output-dir`: 결과 저장 디렉토리
  - `--skip-download`: 모델 다운로드 건너뛰기 (이미 다운로드된 경우)
  - `--config-template`: 설정 템플릿 파일 경로

**사용 예시:**
```powershell
# 모든 모델 테스트
python -m src.cli benchmark-multi

# 특정 모델만 테스트
python -m src.cli benchmark-multi --models "qwen2.5:1.5b,gemma-2-2b"

# 모델 다운로드 건너뛰기
python -m src.cli benchmark-multi --skip-download
```

### 9. 파일 구조

```
RMANARM/
├── config/
│   ├── benchmark_config.json (기본)
│   └── benchmark_configs/ (신규, 모델별 임시 설정)
│       ├── EEVE-Korean-10.8B-v1.0.json
│       ├── Solar-10.7B-Instruct-v1.0.json
│       └── ...
├── src/
│   ├── llm/
│   │   └── ollama_client.py (수정: keep_alive, num_batch 지원)
│   └── performance/
│       ├── model_downloader.py (신규)
│       ├── multi_model_benchmark.py (신규)
│       ├── results_manager.py (수정: CSV 저장 기능 추가)
│       └── ... (기존 파일들)
└── data/
    └── benchmark_results/
        ├── multi_model_benchmark_YYYYMMDD_HHMMSS.csv (상세 결과)
        └── multi_model_benchmark_summary_YYYYMMDD_HHMMSS.csv (요약 통계)
```

### 10. 실행 흐름 상세

```
1. 초기화
   - 모델 목록 로드
   - 출력 디렉토리 생성
   - 환경 정보 수집

2. 각 모델에 대해 반복:
   
   a. 모델 다운로드 단계
      - ollama list로 모델 존재 확인
      - 없으면 ollama pull 실행
      - 다운로드 진행률 표시
      - 다운로드 완료 확인
   
   b. 설정 준비 단계
      - 모델별 benchmark_config.json 생성
      - context_length=2048, max_tokens=256, num_batch=512 설정
   
   c. 모델 전환 단계
      - 이전 모델 언로드 (keep_alive=0)
      - 현재 모델 사전 로드 (keep_alive=-1로 더미 요청)
      - 모델 로드 완료 대기
   
   d. 벤치마크 실행 단계
      - PerformanceBenchmark 인스턴스 생성 (모델별 설정 사용)
      - simple 질문 세트로 벤치마크 실행
      - 결과 수집
   
   e. 결과 저장 단계
      - 모델별 결과를 임시 저장
      - 진행 상황 표시

3. 결과 통합 및 저장
   - 모든 모델의 결과를 하나의 CSV로 통합
   - 요약 통계 CSV 생성
   - 파일 저장 완료 메시지

4. 정리
   - 마지막 모델 언로드
   - 임시 설정 파일 정리 (선택사항)
```

### 11. 예상 소요 시간

#### 11.1 모델 다운로드 시간 (예상)
- 1.5B 모델: 약 1-2분
- 2B 모델: 약 2-3분
- 7B 모델: 약 5-10분
- 9-10B 모델: 약 10-20분
- **총 다운로드 시간**: 약 2-4시간 (인터넷 속도에 따라 다름)

#### 11.2 벤치마크 실행 시간
- 모델당 약 1-3분 (단순 질문 5개, keep_alive로 로딩 시간 제거)
- 13개 모델 × 2분 = 약 26분

#### 11.3 총 예상 시간
- **다운로드 포함**: 약 2.5-4.5시간
- **다운로드 제외** (이미 다운로드된 경우): 약 30분

### 12. 에러 처리

#### 12.1 모델 다운로드 실패
- 네트워크 오류: 재시도 로직 (최대 3회)
- 모델명 오류: 경고 메시지 출력 후 다음 모델로 진행
- 디스크 공간 부족: 명확한 에러 메시지 출력

#### 12.2 벤치마크 실행 실패
- 특정 모델 실패 시: 에러 로그 기록 후 다음 모델로 진행
- 모든 모델 실패 시: 부분 결과라도 CSV로 저장

#### 12.3 메모리 부족
- 큰 모델(10B+) 테스트 시 메모리 부족 가능성
- 메모리 체크 후 경고 메시지 출력
- 모델 언로드 강제 실행

### 13. 진행 상황 표시

#### 13.1 콘솔 출력 형식
```
다중 모델 성능 테스트 시작
============================================================
총 모델 수: 13
질문 복잡도: simple
설정: context_length=2048, max_tokens=256, num_batch=512
============================================================

[1/13] EEVE-Korean-10.8B-v1.0
  - 모델 다운로드 중... (진행률: 45%)
  - 모델 다운로드 완료
  - 모델 사전 로드 중...
  - 벤치마크 실행 중...
  - 완료 (평균 응답 시간: 245.23초)

[2/13] Solar-10.7B-Instruct-v1.0
  ...
```

### 14. 주요 고려사항

1. **모델 다운로드 시간**: 첫 실행 시 매우 오래 걸릴 수 있음 (2-4시간)
2. **디스크 공간**: 13개 모델의 총 크기는 약 50-100GB
3. **메모리 관리**: 큰 모델 테스트 시 메모리 부족 가능성
4. **네트워크 안정성**: 다운로드 중 네트워크 끊김 시 재시도 필요
5. **중단 및 재개**: 테스트 중단 시 부분 결과 저장 기능 필요 (선택사항)

### 15. 구현 우선순위

1. ✅ OllamaClient에 keep_alive 및 num_batch 지원 추가
2. ✅ model_downloader.py 생성 (모델 다운로드 기능)
3. ✅ ResultsManager에 CSV 저장 기능 추가
4. ✅ multi_model_benchmark.py 생성 (다중 모델 테스트 로직)
5. ✅ CLI 명령 추가 (benchmark-multi)
6. ✅ 에러 처리 및 진행 상황 표시

### 16. CSV 파일 상세 구조

#### 16.1 상세 결과 CSV 헤더
```csv
model_name,question_num,question,complexity,t8_embedding_model_loading,t1_embedding,t2_vector_search,t3_hybrid_search,t4_prompt_construction,t8_llm_model_loading,t5_ttft,t6_generation,t7_total,num_search_results,answer_length,query_length,answer
```

**필드 설명:**
- `model_name`: 테스트한 모델명
- `question_num`: 질문 번호 (1-5)
- `question`: 질문 텍스트
- `complexity`: 질문 복잡도 (simple)
- `t8_embedding_model_loading`: 임베딩 모델 로딩 시간 (초)
- `t1_embedding`: 질의 임베딩 생성 시간 (초)
- `t2_vector_search`: 벡터 검색 시간 (초)
- `t3_hybrid_search`: 하이브리드 검색 시간 (초)
- `t4_prompt_construction`: 프롬프트 구성 시간 (초)
- `t8_llm_model_loading`: LLM 모델 로딩 시간 (초)
- `t5_ttft`: Time To First Token (초)
- `t6_generation`: 전체 생성 시간 (초)
- `t7_total`: 전체 응답 시간 (초)
- `num_search_results`: 검색 결과 수
- `answer_length`: 답변 길이 (문자 수)
- `query_length`: 질문 길이 (문자 수)
- `answer`: 답변 텍스트 (큰따옴표로 감싸짐)

#### 16.2 요약 통계 CSV 헤더
```csv
model_name,total_questions,avg_total_time,min_total_time,max_total_time,avg_ttft,avg_generation_time,avg_embedding_time,avg_vector_search_time,avg_llm_model_loading_time
```

**필드 설명:**
- `model_name`: 테스트한 모델명
- `total_questions`: 총 질문 수
- `avg_total_time`: 평균 전체 응답 시간 (초)
- `min_total_time`: 최소 전체 응답 시간 (초)
- `max_total_time`: 최대 전체 응답 시간 (초)
- `avg_ttft`: 평균 TTFT (초)
- `avg_generation_time`: 평균 생성 시간 (초)
- `avg_embedding_time`: 평균 임베딩 시간 (초)
- `avg_vector_search_time`: 평균 벡터 검색 시간 (초)
- `avg_llm_model_loading_time`: 평균 LLM 모델 로딩 시간 (초)

### 17. 테스트 실행 예시

```powershell
# 모든 모델 테스트 (다운로드 포함)
python -m src.cli benchmark-multi

# 특정 모델만 테스트
python -m src.cli benchmark-multi --models "qwen2.5:1.5b,gemma-2-2b"

# 모델 다운로드 건너뛰기 (이미 다운로드된 경우)
python -m src.cli benchmark-multi --skip-download

# 결과 저장 위치 지정
python -m src.cli benchmark-multi --output-dir "data/my_benchmark_results"
```

### 18. 결과 파일 예시

#### 18.1 상세 결과 파일명
```
multi_model_benchmark_20260112_143022.csv
```

#### 18.2 요약 통계 파일명
```
multi_model_benchmark_summary_20260112_143022.csv
```

---

## 다음 단계

이 계획에 따라 구현을 시작하면 됩니다. 주요 작업 순서:

1. OllamaClient 수정 (keep_alive, num_batch)
2. model_downloader.py 생성
3. ResultsManager에 CSV 저장 기능 추가
4. multi_model_benchmark.py 생성
5. CLI 명령 추가
6. 테스트 및 검증
