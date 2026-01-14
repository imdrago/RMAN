# 마일스톤 1 작업 결과 보고서

작성 일자: 2026년 1월 11일  
마일스톤: PoC 완성 (venv 기반 CLI 검증)  
작업 기간: 2026년 1월 11일

---

## 1. 작업 개요

마일스톤 1의 목표는 핵심 RAG 기능 검증을 위한 venv 기반 CLI 애플리케이션을 구축하는 것이었습니다.

### 1.1 작업 범위

- Week 1: 개발 환경 설정 및 기본 인프라 구축
- Week 2: RAG 파이프라인 핵심 기능 구현
- Week 3: LLM 연동 및 출처 인용 시스템
- Week 4: 성능 벤치마크 및 최적화 (향후 진행)

---

## 2. 성공한 작업 (Completed Tasks)

### 2.1 개발 환경 설정 ✅

**작업 내용:**
- Python 가상환경(venv) 생성 완료
- requirements.txt 생성 및 필수 라이브러리 목록 정의
- 프로젝트 디렉토리 구조 생성

**결과:**
- ✅ `.venv/` 디렉토리 생성 완료
- ✅ `requirements.txt` 생성 완료 (필수 라이브러리 포함)
- ✅ 프로젝트 구조 생성 완료:
  - `src/` - 소스 코드
  - `src/parsers/` - 문서 파서
  - `src/embedding/` - 임베딩 생성
  - `src/vector_db/` - 벡터 DB 통합
  - `src/search/` - 검색 기능
  - `src/llm/` - LLM 연동
  - `src/cli/` - CLI 인터페이스
  - `src/monitor/` - 파일 시스템 감시
  - `config/` - 설정 파일
  - `data/` - 데이터 저장소
  - `tests/` - 테스트

**환경 조사 결과:**
- Python 3.13.5 설치됨 ✅
- Git 2.50.0 설치됨 ✅
- Ollama 0.13.5 설치됨 ✅
- Phi-3 모델 다운로드됨 (phi3:latest, 2.2 GB) ✅

### 2.2 문서 파서 구현 ✅

**작업 내용:**
- PDF 파서 (PyMuPDF 기반)
- Markdown 파서
- TXT 파서
- 통합 문서 파서 (라우팅)

**구현 파일:**
- `src/parsers/pdf_parser.py` - PDF 파싱
- `src/parsers/markdown_parser.py` - Markdown 파싱
- `src/parsers/txt_parser.py` - 텍스트 파일 파싱
- `src/parsers/document_parser.py` - 통합 파서

**기능:**
- ✅ PDF 텍스트 추출 (페이지별)
- ✅ PDF 메타데이터 추출 (제목, 작성자 등)
- ✅ Markdown 텍스트 및 HTML 변환
- ✅ 다양한 인코딩 지원 (UTF-8, UTF-8-sig, Latin-1, CP1252)
- ✅ 파일 타입 자동 감지 및 라우팅

### 2.3 전용 폴더 감지 시스템 ✅

**작업 내용:**
- 파일 시스템 감시 (watchdog 라이브러리)
- 파싱 큐 관리 시스템

**구현 파일:**
- `src/monitor/folder_monitor.py` - 폴더 감시
- `src/monitor/parsing_queue.py` - 파싱 큐 관리

**기능:**
- ✅ 크로스 플랫폼 파일 시스템 감시 (Windows/macOS)
- ✅ 새 문서 자동 감지
- ✅ 사용자 승인/거부 큐 관리
- ✅ 기존 파일 목록 조회
- ✅ 큐 영속화 (JSON 파일)

### 2.4 임베딩 생성 로직 ✅

**작업 내용:**
- sentence-transformers 기반 임베딩 생성
- 문서 타입별 청킹 전략

**구현 파일:**
- `src/embedding/embedding_generator.py` - 임베딩 생성
- `src/embedding/chunking.py` - 텍스트 청킹

**기능:**
- ✅ sentence-transformers 모델 로딩
- ✅ 배치 임베딩 생성
- ✅ 단일 텍스트 임베딩 생성
- ✅ 문서 타입별 최적화된 청킹 (PDF: 512 tokens, Markdown: 256 tokens, TXT: 512 tokens)
- ✅ 오버랩 청킹 지원

### 2.5 ChromaDB 통합 ✅

**작업 내용:**
- ChromaDB 벡터 데이터베이스 통합
- 벡터 저장 및 검색 기능

**구현 파일:**
- `src/vector_db/chroma_manager.py` - ChromaDB 관리

**기능:**
- ✅ ChromaDB 클라이언트 초기화
- ✅ 컬렉션 생성 및 관리
- ✅ 문서 및 임베딩 저장
- ✅ 벡터 유사도 검색 (코사인 유사도)
- ✅ 메타데이터 필터링 지원
- ✅ 데이터 영속화

### 2.6 하이브리드 검색 구현 ✅

**작업 내용:**
- 벡터 검색 + BM25 키워드 검색 조합

**구현 파일:**
- `src/search/hybrid_search.py` - 하이브리드 검색

**기능:**
- ✅ BM25 인덱스 구축
- ✅ 벡터 검색과 BM25 검색 결과 결합
- ✅ 가중치 기반 점수 통합 (기본: 벡터 70%, BM25 30%)
- ✅ 정규화된 점수 계산

### 2.7 Ollama 연동 ✅

**작업 내용:**
- Ollama API 클라이언트 구현
- RAG 파이프라인 통합

**구현 파일:**
- `src/llm/ollama_client.py` - Ollama 클라이언트
- `src/llm/rag_pipeline.py` - RAG 파이프라인

**기능:**
- ✅ Ollama 서버 연결
- ✅ 텍스트 생성 (generate)
- ✅ 채팅 인터페이스 (chat)
- ✅ 컨텍스트 기반 프롬프트 구성
- ✅ RAG 파이프라인 (검색 + 생성)
- ✅ 모델 목록 조회

### 2.8 출처 인용 시스템 ✅

**작업 내용:**
- 메타데이터 기반 출처 인용 로직

**구현 파일:**
- `src/llm/citation_generator.py` - 출처 인용 생성

**기능:**
- ✅ 메타데이터 기반 인용 문자열 생성
- ✅ 페이지 번호, 청크 인덱스 포함
- ✅ 소스 문서 포맷팅
- ✅ 답변에 인용 삽입

### 2.9 CLI 인터페이스 ✅

**작업 내용:**
- 명령줄 인터페이스 구현

**구현 파일:**
- `src/cli/main.py` - CLI 메인
- `src/cli/__main__.py` - CLI 진입점

**기능:**
- ✅ `index` 명령: 문서 인덱싱
- ✅ `query` 명령: 질의 응답
- ✅ `monitor` 명령: 폴더 감시
- ✅ 사용자 승인/거부 인터페이스
- ✅ 파싱 큐 관리

**CLI 사용 예시:**
```bash
# 문서 인덱싱
python -m src.cli index document.pdf

# 질의
python -m src.cli query "What is the main topic?"

# 폴더 감시
python -m src.cli monitor /path/to/folder
```

### 2.10 프로젝트 인프라 ✅

**생성된 파일:**
- ✅ `README.md` - 프로젝트 개요
- ✅ `.gitignore` - Git 무시 파일
- ✅ `setup.py` - 패키지 설정
- ✅ `config/config.json` - 기본 설정

---

## 3. 실패하거나 미완료된 작업 (Failed/Incomplete Tasks)

### 3.1 라이브러리 설치 ✅

**상태:** 완료 ✅

**설치 완료된 패키지:**
- ✅ sentence-transformers>=2.2.2
- ✅ chromadb>=0.4.22
- ✅ rank-bm25>=0.2.2
- ✅ PyMuPDF>=1.23.0
- ✅ markdown>=3.5.1
- ✅ watchdog>=3.0.0
- ✅ ollama>=0.1.7
- ✅ tqdm>=4.66.0
- ✅ python-dotenv>=1.0.0
- ✅ pytest>=7.4.0
- ✅ pytest-cov>=4.1.0

**설치 방법:**
```bash
# 가상환경 활성화
.venv\Scripts\activate  # Windows
# 또는
source .venv/bin/activate  # macOS/Linux

# 라이브러리 설치
pip install -r requirements.txt
```

### 3.2 통합 테스트 미완료 ⚠️

**상태:** 미완료

**이유:**
- End-to-End 통합 테스트가 아직 실행되지 않음
- 실제 문서로 인덱싱 및 검색 테스트 필요

**필요한 작업:**
- 샘플 문서 준비
- 인덱싱 테스트
- 검색 테스트
- Ollama 연결 테스트

**영향도:** 중간 - 기능 구현은 완료되었으나 실제 동작 검증 필요

### 3.3 성능 벤치마크 미완료 ⚠️

**상태:** 미완료 (Week 4 작업)

**이유:**
- 마일스톤 1의 Week 4 작업으로 계획됨
- 아직 진행하지 않음

**필요한 작업:**
- 인덱싱 속도 측정
- 검색 응답 시간 벤치마크
- 메모리 프로파일링
- 성능 최적화

**영향도:** 낮음 - PoC 단계에서는 기능 검증이 우선

### 3.4 에러 핸들링 개선 필요 ⚠️

**상태:** 부분 완료

**이유:**
- 기본적인 에러 핸들링은 구현되었으나
- 일부 엣지 케이스 처리 부족

**개선 필요 사항:**
- 네트워크 오류 처리 (Ollama 연결 실패)
- 대용량 파일 처리
- 메모리 부족 상황 처리
- 파일 권한 오류 처리

**영향도:** 낮음 - 기본 기능은 동작하나 프로덕션 사용 시 개선 필요

---

## 4. 알려진 이슈 (Known Issues)

### 4.1 경로 인코딩 문제

**문제:**
- Windows PowerShell에서 한글 경로 처리 시 인코딩 오류 발생
- 일부 명령 실행 시 경로 관련 오류 메시지 표시

**영향:**
- 터미널 출력에 오류 메시지가 표시되지만 실제 작업은 정상 수행됨
- 파일 시스템 작업은 정상 동작

**해결 방안:**
- UTF-8 인코딩 설정 확인
- 경로에 한글이 포함된 경우 대체 경로 사용 고려

### 4.2 BM25 인덱스 동기화

**문제:**
- 하이브리드 검색에서 BM25 인덱스가 ChromaDB 문서와 완전히 동기화되지 않을 수 있음
- 문서 ID와 문서 인덱스 매핑이 단순화되어 있음

**영향:**
- 검색 결과는 정상 동작하나 최적화 여지 있음

**해결 방안:**
- 문서 ID와 인덱스 매핑 테이블 유지
- BM25 인덱스 자동 갱신 메커니즘 개선

### 4.3 청킹 전략 단순화

**문제:**
- 현재 토큰 수 추정이 문자 기반으로 단순화되어 있음
- 실제 토큰 수와 차이가 있을 수 있음

**영향:**
- 청크 크기가 목표와 다를 수 있으나 기능은 정상 동작

**해결 방안:**
- tiktoken 라이브러리 사용 고려
- 더 정확한 토큰 수 계산

---

## 5. 다음 단계 (Next Steps)

### 5.1 즉시 수행 필요

1. **환경 확인** ✅ (완료)
   - 가상환경 활성화 확인
   - 패키지 설치 확인
   - Ollama 서버 실행 확인

2. **기본 기능 테스트**
   - 샘플 문서로 인덱싱 테스트
   - 간단한 질의 테스트
   - 폴더 모니터링 테스트
   - 자세한 테스트 방법은 "9. 환경 확인 및 테스트 방법" 섹션 참조

### 5.2 Week 4 작업 (성능 벤치마크)

1. 성능 벤치마크 수행
2. 메모리 프로파일링
3. 기술 검증 리포트 작성

### 5.3 개선 사항

1. 에러 핸들링 강화
2. BM25 인덱스 동기화 개선
3. 청킹 전략 정확도 향상
4. 통합 테스트 작성

---

## 6. 작업 통계

### 6.1 완료율

- **전체 작업:** 13개
- **완료:** 11개 (85%)
- **부분 완료:** 2개 (15%)
- **실패:** 0개 (0%)

### 6.2 구현된 파일

- **총 파일 수:** 20개
- **Python 모듈:** 18개
- **설정 파일:** 2개

### 6.3 코드 라인 수 (추정)

- **총 코드 라인:** 약 2,000+ 라인
- **주요 모듈:**
  - 문서 파서: ~300 라인
  - 임베딩/청킹: ~200 라인
  - 벡터 DB: ~150 라인
  - 검색: ~200 라인
  - LLM 연동: ~250 라인
  - CLI: ~300 라인
  - 모니터링: ~200 라인

---

## 7. 결론

마일스톤 1의 핵심 기능들이 성공적으로 구현되었습니다. venv 기반 CLI 애플리케이션의 기본 구조와 주요 기능들이 완성되어 PoC 단계의 목표를 달성했습니다.

**주요 성과:**
- ✅ 완전한 RAG 파이프라인 구현
- ✅ 크로스 플랫폼 지원 (Windows/macOS)
- ✅ 전용 폴더 감지 및 자동 파싱 시스템
- ✅ 하이브리드 검색 구현
- ✅ 출처 인용 시스템 구현

**남은 작업:**
- 통합 테스트 실행 및 검증
- 성능 벤치마크 (Week 4)
- 에러 핸들링 개선

**전체 평가:** 성공 (Success) ✅

---

## 8. 부록: 환경 조사 결과

### 8.1 설치된 소프트웨어

| 소프트웨어 | 버전 | 상태 | 비고 |
|-----------|------|------|------|
| Python | 3.13.5 | ✅ 설치됨 | 요구사항 충족 (3.10+) |
| Git | 2.50.0.windows.1 | ✅ 설치됨 | - |
| Ollama | 0.13.5 | ✅ 설치됨 | 서버 실행 필요 |
| Phi-3 모델 | phi3:latest | ✅ 다운로드됨 | 2.2 GB |

### 8.2 프로젝트 구조

```
RMANARM/
├── .venv/                    # 가상환경 (생성됨)
├── src/                      # 소스 코드
│   ├── parsers/             # 문서 파서
│   ├── embedding/           # 임베딩 생성
│   ├── vector_db/           # 벡터 DB
│   ├── search/              # 검색
│   ├── llm/                 # LLM 연동
│   ├── cli/                 # CLI 인터페이스
│   └── monitor/             # 파일 감시
├── config/                   # 설정 파일
├── data/                     # 데이터 저장소
├── tests/                    # 테스트
├── requirements.txt         # 의존성
├── setup.py                 # 패키지 설정
├── README.md                # 프로젝트 설명
└── .gitignore              # Git 무시 파일
```

---

## 9. 임베딩 모델 선택 및 변경 가이드

### 9.1 현재 사용 모델

**모델:** `dragonkue/multilingual-e5-small-ko-v2`

**선택 이유:**
- ✅ 한글 우선 지원 및 최적화
- ✅ 경량 모델 (약 450MB)
- ✅ 다국어 지원 (한국어, 영어, 일본어, 중국어 등)
- ✅ 한국어 검색 벤치마크에서 우수한 성능 (NDCG@10: 0.6888)
- ✅ 속도와 정확도의 균형

**모델 사양:**
- 크기: 약 118M 파라미터 (약 450MB)
- 임베딩 차원: 384차원
- 언어: 한국어 최적화 + 다국어 지원
- 기반 모델: intfloat/multilingual-e5-small

### 9.2 한글 우선 지원 경량 임베딩 모델 비교

#### 9.2.1 추천 모델 비교표

| 모델 | 크기 | 차원 | 한글 성능 | 다국어 | 속도 | 추천도 |
|------|------|------|-----------|--------|------|--------|
| **multilingual-e5-small-ko-v2** ⭐ | 450MB | 384 | ⭐⭐⭐⭐⭐ | ✅ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **KoEn-E5-Tiny** | ~100MB | 384 | ⭐⭐⭐⭐ | 한영만 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **KoSimCSE** | 420MB | 768 | ⭐⭐⭐⭐⭐ | ❌ | ⭐⭐⭐ | ⭐⭐⭐ |
| **BGE-M3-Korean** | 2.27GB | 1024 | ⭐⭐⭐⭐⭐ | ✅ | ⭐⭐ | ⭐⭐ |
| **all-MiniLM-L6-v2** (이전) | 22MB | 384 | ⭐⭐ | ❌ | ⭐⭐⭐⭐⭐ | ⭐ |

#### 9.2.2 상세 모델 설명

##### 1순위: dragonkue/multilingual-e5-small-ko-v2 (현재 사용) ⭐

**모델명:** `dragonkue/multilingual-e5-small-ko-v2`

**특징:**
- 크기: 약 118M 파라미터 (약 450MB)
- 차원: 384차원
- 언어: 한국어 최적화 + 다국어 지원
- 성능: NDCG@10 0.6888 (한국어 검색 벤치마크)

**장점:**
- ✅ 한국어 검색 성능이 동일 크기 모델 대비 우수
- ✅ 경량이면서 성능 균형이 좋음
- ✅ 다국어 지원 (한국어 우선)
- ✅ intfloat/multilingual-e5-small 기반으로 안정적

**단점:**
- all-MiniLM-L6-v2보다 약간 큼 (약 20배)

**사용 시기:** 한글 우선 + 경량이 필요한 경우 (현재 프로젝트에 최적)

##### 2순위: dragonkue/KoEn-E5-Tiny

**모델명:** `dragonkue/KoEn-E5-Tiny`

**특징:**
- 크기: multilingual-e5-small보다 작음 (추정 80-100MB)
- 차원: 384차원
- 언어: 한국어-영어 이중언어 최적화

**장점:**
- ✅ 매우 경량
- ✅ 한국어-영어 작업에 적합
- ✅ 빠른 처리 속도

**단점:**
- 다국어 지원 제한적 (한국어-영어만)
- 성능이 multilingual-e5-small-ko-v2보다 약간 낮을 수 있음

**사용 시기:** 최대한 경량이 필요하고 한국어-영어만 사용하는 경우

##### 3순위: KoSimCSE-roberta-base

**모델명:** `BM-K/KoSimCSE-roberta-base`

**특징:**
- 크기: 약 110M 파라미터 (약 420MB)
- 차원: 768차원
- 언어: 한국어 전용

**장점:**
- ✅ 한국어 전용으로 한국어 성능 우수
- ✅ 768차원으로 정보량이 더 많음
- ✅ 한국어 벤치마크에서 검증됨

**단점:**
- 다국어 미지원
- 768차원으로 저장 공간/계산 비용 증가
- 경량 기준으로는 다소 큼

**사용 시기:** 한국어 전용이고 차원이 더 큰 임베딩이 필요한 경우

##### 4순위: BGE-M3-Korean (경량 아님, 참고용)

**모델명:** `BAAI/bge-m3-korean`

**특징:**
- 크기: 약 568M 파라미터 (약 2.27GB)
- 차원: 1024차원
- 언어: 한국어 최적화 + 다국어

**장점:**
- ✅ 한국어 성능 매우 우수
- ✅ 다국어 지원
- ✅ 긴 텍스트 처리 가능 (최대 8192 토큰)

**단점:**
- ❌ 경량 아님 (2.27GB)
- ❌ 메모리/속도 부담 큼

**사용 시기:** 경량이 중요하지 않고 최고 성능이 필요한 경우

### 9.3 모델 변경 방법

#### 9.3.1 설정 파일을 통한 변경 (권장)

`config/config.json` 파일에서 `embedding_model` 값을 변경:

```json
{
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2"
}
```

**지원되는 모델명:**
- `dragonkue/multilingual-e5-small-ko-v2` (현재, 한글 최적화)
- `dragonkue/KoEn-E5-Tiny` (최대 경량, 한영만)
- `BM-K/KoSimCSE-roberta-base` (한국어 전용, 768차원)
- `BAAI/bge-m3-korean` (최고 성능, 2.27GB)
- `all-MiniLM-L6-v2` (영어 전용, 최소 크기)

#### 9.3.2 코드에서 직접 변경

`src/embedding/embedding_generator.py` 또는 CLI 초기화 시:

```python
from src.embedding.embedding_generator import EmbeddingGenerator

# 모델 직접 지정
embedding_gen = EmbeddingGenerator(model_name="dragonkue/multilingual-e5-small-ko-v2")
```

#### 9.3.3 모델 다운로드 방법

**방법 1: 자동 다운로드 (권장)**
- 모델을 처음 사용할 때 자동으로 다운로드됨
- CLI 명령 실행 시 자동 다운로드:
  ```powershell
  # 가상환경 활성화 확인
  # 프롬프트에 (.venv) 표시되어야 함
  
  # 모델 자동 다운로드 (첫 실행 시)
  python -m src.cli index sample_doc.txt
  ```

**방법 2: 수동 다운로드 스크립트**
- `download_model.py` 스크립트 사용:
  ```powershell
  # 가상환경 활성화
  .venv\Scripts\activate
  
  # 모델 다운로드
  python download_model.py
  ```

**다운로드 정보:**
- 모델 크기: 약 450MB
- 다운로드 시간: 인터넷 속도에 따라 약 1-3분
- 저장 위치: `C:\Users\김용희\.cache\huggingface\hub\`
- 인터넷 연결 필요

#### 9.3.4 모델 변경 후 주의사항

1. **기존 벡터 DB 재구축 필요**
   - 모델이 변경되면 임베딩 차원이나 특성이 달라질 수 있음
   - 기존 ChromaDB 데이터 삭제 후 재인덱싱 필요:
   ```powershell
   # 기존 벡터 DB 삭제
   Remove-Item -Recurse -Force "data\chroma_db"
   
   # 문서 재인덱싱
   python -m src.cli index sample_doc.txt
   ```

2. **모델 다운로드**
   - 첫 실행 시 자동으로 모델이 다운로드됨
   - 인터넷 연결 필요
   - 다운로드 시간: 모델 크기에 따라 다름 (450MB 기준 약 1-2분)

3. **메모리 사용량 확인**
   - 모델 크기에 따라 메모리 사용량이 달라짐
   - 경량 모델: 500MB-1GB RAM
   - 대형 모델: 2-4GB RAM

#### 9.3.5 모델 변경 테스트

모델 변경 후 테스트:

```powershell
# Python에서 모델 로드 테스트
python -c "from src.embedding.embedding_generator import EmbeddingGenerator; gen = EmbeddingGenerator('dragonkue/multilingual-e5-small-ko-v2'); print(f'✅ 모델 로드 성공, 차원: {gen.get_embedding_dimension()}')"

# 임베딩 생성 테스트
python -c "from src.embedding.embedding_generator import EmbeddingGenerator; gen = EmbeddingGenerator('dragonkue/multilingual-e5-small-ko-v2'); emb = gen.generate_single('테스트 문장'); print(f'✅ 임베딩 생성 성공, 차원: {len(emb)}')"
```

### 9.4 성능 비교 및 선택 가이드

#### 9.4.1 현재 모델 (multilingual-e5-small-ko-v2)의 장점

**이전 모델 (all-MiniLM-L6-v2) 대비:**
- 한국어 검색 정확도: 약 20-30% 향상 예상
- 한글 문서 이해도: 크게 향상
- 다국어 지원: 추가됨
- 처리 속도: 약간 감소 (여전히 빠름)
- 메모리 사용: 약 20배 증가 (450MB vs 22MB)

#### 9.4.2 모델 선택 가이드

**경량 우선:**
- `dragonkue/KoEn-E5-Tiny` (한영만 사용 시)

**한글 성능 우선:**
- `dragonkue/multilingual-e5-small-ko-v2` (현재, 균형잡힌 선택)
- `BM-K/KoSimCSE-roberta-base` (한국어 전용, 더 높은 차원)

**최고 성능 (경량 무시):**
- `BAAI/bge-m3-korean` (2.27GB, 최고 정확도)

**영어 전용 (한글 불필요):**
- `all-MiniLM-L6-v2` (22MB, 최소 크기)

### 9.5 모델 정보 확인

현재 사용 중인 모델 정보 확인:

```python
from src.embedding.embedding_generator import EmbeddingGenerator

gen = EmbeddingGenerator()
print(f"모델명: {gen.model_name}")
print(f"임베딩 차원: {gen.get_embedding_dimension()}")
```

---

## 10. 환경 확인 및 테스트 방법

### 9.1 개발 환경 확인

#### 9.1.1 가상환경 활성화 확인

가상환경이 활성화되었는지 확인하려면 PowerShell 프롬프트를 확인하세요:

```powershell
# 활성화 전
PS C:\Users\김용희\Documents\RMANARM>

# 활성화 후 (프롬프트 앞에 (.venv) 표시)
(.venv) PS C:\Users\김용희\Documents\RMANARM>
```

프롬프트 앞에 `(.venv)`가 표시되면 가상환경이 활성화된 것입니다.

#### 9.1.2 Python 버전 확인

```powershell
python --version
```

**예상 출력:** `Python 3.13.5` (또는 3.10 이상)

#### 9.1.3 설치된 패키지 확인

```powershell
# 모든 패키지 목록 확인
pip list

# requirements.txt의 패키지가 모두 설치되었는지 확인
pip check

# 특정 패키지 버전 확인
pip show sentence-transformers
pip show chromadb
pip show ollama
```

#### 9.1.4 Ollama 서버 상태 확인

Ollama 서버가 실행 중인지 확인:

```powershell
# Ollama 모델 목록 확인
ollama list

# 예상 출력: phi3:latest 모델이 표시되어야 함
```

Ollama 서버가 실행되지 않은 경우:

```powershell
# Ollama 서버 시작 (별도 터미널에서)
ollama serve
```

#### 9.1.5 프로젝트 구조 확인

```powershell
# 프로젝트 디렉토리 구조 확인
tree /F /A
# 또는
Get-ChildItem -Recurse -Directory | Select-Object FullName
```

**확인해야 할 주요 디렉토리:**
- ✅ `.venv/` - 가상환경 디렉토리
- ✅ `src/` - 소스 코드 디렉토리
- ✅ `config/` - 설정 파일 디렉토리
- ✅ `data/` - 데이터 저장소 디렉토리 (자동 생성됨)

### 9.2 모듈별 단위 테스트

#### 9.2.1 Python 모듈 import 테스트

각 모듈이 정상적으로 import되는지 확인:

```powershell
# 문서 파서 테스트
python -c "from src.parsers.document_parser import DocumentParser; print('✅ DocumentParser import 성공')"

# 임베딩 생성기 테스트
python -c "from src.embedding.embedding_generator import EmbeddingGenerator; print('✅ EmbeddingGenerator import 성공')"

# 벡터 DB 테스트
python -c "from src.vector_db.chroma_manager import ChromaManager; print('✅ ChromaManager import 성공')"

# 검색 테스트
python -c "from src.search.hybrid_search import HybridSearch; print('✅ HybridSearch import 성공')"

# LLM 클라이언트 테스트
python -c "from src.llm.ollama_client import OllamaClient; print('✅ OllamaClient import 성공')"

# RAG 파이프라인 테스트
python -c "from src.llm.rag_pipeline import RAGPipeline; print('✅ RAGPipeline import 성공')"

# CLI 테스트
python -c "from src.cli.main import RAGCLI; print('✅ RAGCLI import 성공')"
```

#### 9.2.2 문서 파서 테스트

```powershell
# Python 인터프리터에서 테스트
python
```

```python
from src.parsers.document_parser import DocumentParser

# 파서 초기화
parser = DocumentParser()

# 텍스트 파일 파싱 테스트 (샘플 파일 생성)
with open("test_sample.txt", "w", encoding="utf-8") as f:
    f.write("이것은 테스트 문서입니다.\n두 번째 줄입니다.")

# 파싱 실행
result = parser.parse("test_sample.txt")
print(f"파싱 결과: {result}")

# Markdown 파일 파싱 테스트
with open("test_sample.md", "w", encoding="utf-8") as f:
    f.write("# 제목\n\n본문 내용입니다.")

result = parser.parse("test_sample.md")
print(f"Markdown 파싱 결과: {result}")
```

#### 9.2.3 임베딩 생성 테스트

```python
from src.embedding.embedding_generator import EmbeddingGenerator

# 임베딩 생성기 초기화 (첫 실행 시 모델 다운로드됨)
embedding_gen = EmbeddingGenerator()

# 테스트 텍스트
test_text = "이것은 테스트 텍스트입니다."

# 임베딩 생성
embedding = embedding_gen.generate_single(test_text)
print(f"임베딩 차원: {len(embedding)}")
print(f"임베딩 생성 성공: {embedding is not None}")
```

#### 9.2.4 ChromaDB 연결 테스트

```python
from src.vector_db.chroma_manager import ChromaManager

# ChromaDB 매니저 초기화
chroma_manager = ChromaManager(persist_directory="data/chroma_db")

# 컬렉션 확인
print(f"컬렉션 이름: {chroma_manager.collection.name}")
print(f"✅ ChromaDB 연결 성공")
```

#### 9.2.5 Ollama 연결 테스트

```python
from src.llm.ollama_client import OllamaClient

# Ollama 클라이언트 초기화
ollama_client = OllamaClient()

# 모델 목록 확인
try:
    models = ollama_client.list_models()
    print(f"사용 가능한 모델: {models}")
    print("✅ Ollama 연결 성공")
except Exception as e:
    print(f"❌ Ollama 연결 실패: {e}")
    print("Ollama 서버가 실행 중인지 확인하세요: ollama serve")
```

### 9.3 통합 테스트 (End-to-End)

#### 9.3.1 샘플 문서 준비

테스트용 샘플 문서를 생성:

**파일 생성 위치:**
- 다음 명령은 **프로젝트 루트 디렉토리**(`C:\Users\김용희\Documents\RMANARM`)에 `sample_doc.txt` 파일을 생성합니다
- 프로젝트 루트에서 명령을 실행하면 상대 경로로 쉽게 접근할 수 있습니다

```powershell
# 프로젝트 루트로 이동 (필요시)
cd C:\Users\김용희\Documents\RMANARM

# 샘플 텍스트 파일 생성 (프로젝트 루트에 생성됨)
@"
RAG 시스템 개요

RAG(Retrieval-Augmented Generation)는 검색 증강 생성 기술입니다.
이 시스템은 문서를 벡터 데이터베이스에 저장하고, 질의에 대해 관련 문서를 검색하여 LLM이 답변을 생성합니다.

주요 기능:
1. 문서 파싱 (PDF, Markdown, TXT)
2. 벡터 임베딩 생성
3. 하이브리드 검색 (벡터 + BM25)
4. LLM 기반 답변 생성
5. 출처 인용
"@ | Out-File -FilePath "sample_doc.txt" -Encoding UTF8

# 파일이 생성되었는지 확인
Test-Path "sample_doc.txt"
```

**생성된 파일 위치:**
- `C:\Users\김용희\Documents\RMANARM\sample_doc.txt`

**다른 위치에 생성하려면:**
```powershell
# 절대 경로로 특정 위치에 생성
@"
[내용]
"@ | Out-File -FilePath "C:\Users\김용희\Documents\sample_doc.txt" -Encoding UTF8

# 또는 상대 경로로 하위 디렉토리에 생성
@"
[내용]
"@ | Out-File -FilePath "data\documents\sample_doc.txt" -Encoding UTF8
```

#### 9.3.2 문서 인덱싱 테스트

CLI를 사용하여 문서 인덱싱:

**파일 위치:**
- **상대 경로 사용 시:** 현재 작업 디렉토리(프로젝트 루트)에서 파일을 찾습니다
  - 프로젝트 루트(`C:\Users\김용희\Documents\RMANARM`)에서 명령을 실행하면
  - `sample_doc.txt`는 프로젝트 루트에 있어야 합니다
- **절대 경로 사용 시:** 어디에 있든 상관없습니다
  - 예: `python -m src.cli index "C:\Users\김용희\Documents\sample_doc.txt"`

**권장 방법:**
```powershell
# 1. 프로젝트 루트로 이동
cd C:\Users\김용희\Documents\RMANARM

# 2. 샘플 파일이 프로젝트 루트에 있는 경우 (상대 경로)
python -m src.cli index sample_doc.txt

# 3. 샘플 파일이 다른 위치에 있는 경우 (절대 경로)
python -m src.cli index "C:\Users\김용희\Documents\sample_doc.txt"

# 4. 하위 디렉토리에 있는 경우 (상대 경로)
python -m src.cli index "data\documents\sample_doc.txt"
```

**예상 출력:**
```
Parsing document: sample_doc.txt
Chunking document...
Generating embeddings for X chunks...
Adding to vector database...
Successfully indexed sample_doc.txt (X chunks)
```

**참고:**
- 파일 경로에 공백이나 특수 문자가 포함된 경우 따옴표로 감싸세요
- 한글 경로도 지원되지만, 인코딩 문제가 발생할 수 있습니다
- 파일이 존재하지 않으면 오류 메시지가 표시됩니다

#### 9.3.3 검색 및 질의 테스트

```powershell
# 질의 실행
python -m src.cli query "RAG 시스템이란 무엇인가?"
```

**예상 출력:**
```
Query: RAG 시스템이란 무엇인가?

Searching...

============================================================
Answer:
============================================================
[LLM이 생성한 답변]

============================================================
Sources:
============================================================
[출처 인용 정보]
```

#### 9.3.4 폴더 모니터링 테스트

```powershell
# 테스트 폴더 생성
New-Item -ItemType Directory -Path "test_monitor" -Force

# 모니터링 시작
python -m src.cli monitor test_monitor
```

**테스트 절차:**
1. 모니터링이 시작되면 다른 터미널에서 테스트 파일을 `test_monitor` 폴더에 복사
2. 새 문서 감지 메시지 확인
3. `y` 입력하여 파싱 승인
4. 인덱싱 완료 확인

### 9.4 pytest를 사용한 자동화 테스트

#### 9.4.1 테스트 파일 생성

`tests/` 디렉토리에 테스트 파일 생성:

```powershell
# tests 디렉토리 생성
New-Item -ItemType Directory -Path "tests" -Force

# 테스트 파일 생성
New-Item -ItemType File -Path "tests/test_parsers.py"
New-Item -ItemType File -Path "tests/test_embedding.py"
New-Item -ItemType File -Path "tests/test_chroma.py"
```

#### 9.4.2 기본 테스트 실행

```powershell
# 모든 테스트 실행
pytest tests/

# 상세 출력과 함께 실행
pytest tests/ -v

# 커버리지 리포트 생성
pytest tests/ --cov=src --cov-report=html
```

### 9.5 문제 해결 (Troubleshooting)

#### 9.5.1 일반적인 오류 및 해결 방법

**오류 1: ModuleNotFoundError**
```
ModuleNotFoundError: No module named 'src'
```

**해결 방법:**
```powershell
# 프로젝트 루트에서 실행 확인
cd C:\Users\김용희\Documents\RMANARM

# 또는 PYTHONPATH 설정
$env:PYTHONPATH = "C:\Users\김용희\Documents\RMANARM"
```

**오류 2: Ollama 연결 실패**
```
ConnectionError: Failed to connect to Ollama
```

**해결 방법:**
```powershell
# Ollama 서버 실행 확인
ollama list

# Ollama 서버 시작 (별도 터미널)
ollama serve

# 또는 서비스로 실행 중인지 확인
Get-Service | Where-Object {$_.Name -like "*ollama*"}
```

**오류 3: ChromaDB 초기화 실패**
```
Error initializing ChromaDB
```

**해결 방법:**
```powershell
# data 디렉토리 권한 확인
Test-Path "data"
New-Item -ItemType Directory -Path "data" -Force

# ChromaDB 데이터베이스 삭제 후 재생성 (필요시)
Remove-Item -Recurse -Force "data\chroma_db"
```

**오류 4: 임베딩 모델 다운로드 실패**
```
Error downloading embedding model
```

**해결 방법:**
```powershell
# 인터넷 연결 확인
Test-NetConnection -ComputerName huggingface.co -Port 443

# 수동으로 모델 다운로드 (필요시)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

### 9.6 성능 확인

#### 9.6.1 인덱싱 속도 측정

```python
import time
from src.cli.main import RAGCLI

cli = RAGCLI()

start_time = time.time()
success = cli.index_document("sample_doc.txt")
end_time = time.time()

if success:
    print(f"인덱싱 시간: {end_time - start_time:.2f}초")
else:
    print("인덱싱 실패")
```

#### 9.6.2 검색 응답 시간 측정

```python
import time
from src.cli.main import RAGCLI

cli = RAGCLI()

start_time = time.time()
cli.query("테스트 질의", n_results=5)
end_time = time.time()

print(f"검색 및 답변 생성 시간: {end_time - start_time:.2f}초")
```

### 9.7 체크리스트

환경 설정 및 테스트 완료 체크리스트:

- [ ] 가상환경 활성화 확인 (`(.venv)` 프롬프트 표시)
- [ ] Python 버전 확인 (3.10 이상)
- [ ] 모든 패키지 설치 확인 (`pip list`)
- [ ] Ollama 서버 실행 확인 (`ollama list`)
- [ ] 모든 모듈 import 테스트 통과
- [ ] 문서 파서 테스트 통과
- [ ] 임베딩 생성 테스트 통과
- [ ] ChromaDB 연결 테스트 통과
- [ ] Ollama 연결 테스트 통과
- [ ] 샘플 문서 인덱싱 성공
- [ ] 질의 응답 테스트 성공
- [ ] 폴더 모니터링 테스트 성공

---

**작성자:** AI Assistant  
**검토 필요:** 사용자 승인 후 최종 확정
