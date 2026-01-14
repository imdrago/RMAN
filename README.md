# RAG Personal Knowledge Management System

로컬 LLM 기반 개인 지식 관리 시스템 (PoC)

## 환경 요구사항

- Python 3.10 이상 (3.11 권장)
- Git
- llama-cpp-python
- GGUF 모델 파일

## 설치 방법

1. 가상환경 생성 및 활성화:
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

2. 의존성 설치:
```bash
pip install -r requirements.txt
```

3. 모델 다운로드:
- GGUF 모델 파일을 `models/` 폴더에 배치
- 예: `kanana-nano-2.1b-instruct.Q4_K_M.gguf`

4. 설정 파일 준비:
```bash
# 설정 템플릿 복사
cp config/config.example.json config/config.json

# config/config.json을 편집하여 모델 경로 등 설정
```

## 프로젝트 구조

```
RMANARM/
├── src/
│   ├── parsers/      # 문서 파서 (PDF, Markdown, TXT)
│   ├── embedding/    # 임베딩 생성
│   ├── vector_db/    # 벡터 데이터베이스 통합
│   ├── search/       # 하이브리드 검색
│   ├── llm/          # LLM 연동 (llama.cpp)
│   ├── cli/          # CLI 인터페이스
│   ├── monitor/      # 파일 시스템 감시
│   └── performance/  # 성능 벤치마크
├── config/           # 설정 파일
│   ├── config.example.json  # 설정 템플릿
│   └── config.json   # 실제 설정 (git에 포함 안됨)
├── models/           # 모델 파일 (git에 포함 안됨)
├── data/             # 데이터 저장소 (git에 포함 안됨)
└── requirements.txt  # 의존성 목록
```

## 사용 방법

### CLI 사용

```bash
# 문서 인덱싱
python -m src.cli index sample_doc.txt

# 질의
python -m src.cli query "웹북 시스템의 핵심 원칙은 무엇인가?"

# 성능 테스트
python -m src.cli benchmark --questions simple
```

## 개발 상태

현재 마일스톤 1 (PoC) 개발 진행 중
- ✅ llama.cpp 통합 완료
- ✅ RAG 파이프라인 구현 완료
- ✅ 성능 벤치마크 시스템 완료
- ⏭️ UI 개발 예정
