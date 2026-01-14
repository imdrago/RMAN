로컬 LLM 기반 개인 맞춤형 AI 지식 관리 어시스턴트

작성 일자: 2026년 1월 10일

작성자: 김용희

1. 프로젝트 개요
본 프로젝트는 사용자의 로컬 환경(On-Device)에서 구동되는 차세대 개인 지식 관리 시스템(PKM)을 개발하는 것을 목표로 합니다. NotebookLM의 출처 인용 및 오디오 브리핑 기능을 벤치마킹하되, 데이터 주권 보호를 위해 모든 프로세스는 인터넷 연결 없이 로컬에서 수행됩니다.

1.1 핵심 가치
Privacy-First: 데이터 외부 유출 원천 차단.

Lightweight: 저사양(Intel i3 등) 노트북에서도 구동 가능한 최적화.

Reliability: 답변의 근거(출처)를 시각적으로 제시하여 환각 현상 극복.

2. 기술 아키텍처 (Technical Architecture)
2.1 개발 환경 (Isolation)
환경 격리: Python 가상환경(venv)을 사용하여 로컬의 다른 개발 환경과 충돌 방지.

IDE: Cursor (AI 기반 코드 편집 및 워크스페이스 관리).

LLM 엔진 (개발기): 로컬에 설치된 Ollama를 활용하여 Phi-3 모델 구동.

2.2 핵심 엔진 (Knowledge & Inference)
임베딩 및 저장: ChromaDB (로컬 벡터 데이터베이스).

검색 알고리즘: Hybrid Search (벡터 검색 + BM25 키워드 검색 결합).

출처 추적: 문서 로딩 시 페이지 및 위치 메타데이터를 추출하여 청크(Chunk)와 매핑.

오디오 엔진: Piper 또는 Sherpa-ONNX (초경량 로컬 TTS).

3. 기능 명세 (Core Features)
3.1 지능형 문서 분석 및 검색
자동 인덱싱: 로컬 폴더에 문서를 추가하면 배경에서 자동으로 임베딩 및 메타데이터 추출.

하이브리드 검색: 사용자의 질문 의도를 파악하여 관련 문서 조각을 정밀하게 추출.

3.2 NotebookLM 벤치마킹 기능
출처 인용 (Citation): AI 답변 내에 클릭 가능한 인용 태그를 생성하고, 클릭 시 원본 PDF의 해당 페이지를 하이라이트하여 표시.

오디오 요약 (Audio Briefing): 신규 문서나 검색 결과를 팟캐스트 형식의 대화체 음성으로 브리핑.

4. 단계별 개발 로드맵
Stage 1: venv 기반 CLI 검증 (PoC)
목표: RAG 로직 및 출처 추출 기능의 기술적 타당성 검토.

작업: * Python 가상환경 설정 및 라이브러리(LangChain, PyMuPDF, ChromaDB) 설치.

Ollama(Phi-3) API 연동 및 메타데이터 기반 인용구 생성 로직 완성.

Stage 2: GUI 구현 및 사용자 경험 고도화
목표: Tauri 기반의 데스크톱 애플리케이션 구축.

작업: * '나만의 서재' 테마의 UI 대시보드 제작 (React + Tailwind).

PDF 뷰어 내장 및 출처 하이라이트 기능 인터랙션 구현.

로컬 TTS 엔진을 통합한 오디오 브리핑 기능 추가.

Stage 3: 배포 최적화 및 엔진 내장 (Embedded)
목표: Ollama 의존성 제거 및 단일 실행 파일(.msi) 제작.

작업: * llama.cpp를 Tauri Sidecar로 내장하여 별도 설치 없이 구동.

GGUF 양자화 모델 배포 및 자동 로드 메커니즘 구축.

5. 배포 및 산출물 관리 방안
배포: GitHub Actions를 활용한 CI/CD 파이프라인 구축 (Windows .msi 자동 빌드).

산출물: * 기술 사양서 및 사용자 매뉴얼 자동 생성.

로컬 처리 확인을 위한 보안 무결성 리포트 제공.

6. 하드웨어 최적화 (Target: Intel i3-1115G4)
메모리 관리: 16GB RAM을 효율적으로 사용하기 위해 모델 동적 로딩(Dynamic Loading) 적용.

연산 가속: Intel AVX2 명령어를 활용한 CPU 추론 최적화.

경량화: Phi-3 (3.8B)급 소형 모델을 주력으로 사용.