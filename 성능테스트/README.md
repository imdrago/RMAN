# RAG Personal Knowledge Management System

로컬 LLM 기반 개인 지식 관리 시스템 (PoC)

## 환경 요구사항

- Python 3.10 이상 (3.11 권장)
- Git
- Ollama (LLM 서버)
- Phi-3 모델 (Ollama를 통해 다운로드)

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

3. Ollama 서버 실행 확인:
```bash
ollama list
```

## 프로젝트 구조

```
RMANARM/
├── src/
│   ├── parsers/      # 문서 파서 (PDF, Markdown, TXT)
│   ├── embedding/    # 임베딩 생성
│   ├── vector_db/    # 벡터 데이터베이스 통합
│   ├── search/       # 하이브리드 검색
│   ├── llm/          # LLM 연동
│   ├── cli/          # CLI 인터페이스
│   └── monitor/      # 파일 시스템 감시
├── config/           # 설정 파일
├── data/             # 데이터 저장소
├── tests/            # 테스트
└── requirements.txt  # 의존성 목록
```

## 개발 상태

현재 마일스톤 1 (PoC) 개발 진행 중
