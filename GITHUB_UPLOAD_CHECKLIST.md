# GitHub 업로드 준비 체크리스트

## 현재 상태

✅ **준비 완료된 항목:**
- `.gitignore` 파일 존재
- `requirements.txt` 정리 완료
- Ollama 관련 코드 제거 완료
- `config.example.json` 존재 (템플릿 파일)

⚠️ **수정 필요 항목:**
- Git 저장소 미초기화
- `.gitignore`에 `models/` 폴더 제외 필요 (큰 모델 파일)
- `.gitignore`에 `config/config.json` 제외 필요 (실제 설정 파일)
- `README.md` 업데이트 필요 (Ollama → llama.cpp)

## 수정 사항

### 1. `.gitignore` 업데이트 필요

다음 항목들을 추가해야 합니다:

```
# 모델 파일 (용량이 큼)
models/
*.gguf

# 실제 설정 파일 (config.example.json은 포함)
config/config.json
config/benchmark_config.json

# 벤치마크 결과 (선택적)
data/benchmark_results/
```

### 2. `README.md` 업데이트 필요

현재 README에 Ollama 관련 내용이 남아있습니다. llama.cpp로 업데이트해야 합니다.

### 3. Git 저장소 초기화 및 업로드

## GitHub 업로드 단계별 가이드

### Step 1: `.gitignore` 업데이트

`.gitignore` 파일에 다음을 추가하세요:

```
# 모델 파일 (용량이 큼)
models/
*.gguf

# 실제 설정 파일
config/config.json
config/benchmark_config.json

# 벤치마크 결과 (선택적)
data/benchmark_results/
```

### Step 2: Git 저장소 초기화

```powershell
# 프로젝트 디렉토리로 이동
cd "C:\Users\김용희\Documents\RMANARM"

# Git 저장소 초기화
git init

# 기본 브랜치 이름 설정 (선택사항)
git branch -M main
```

### Step 3: 파일 추가 및 커밋

```powershell
# 모든 파일 추가 (.gitignore에 제외된 파일은 자동 제외됨)
git add .

# 첫 커밋
git commit -m "Initial commit: RAG Personal Knowledge Management System with llama.cpp"
```

### Step 4: GitHub 저장소 생성

1. GitHub에 로그인
2. 새 저장소 생성 (New Repository)
3. 저장소 이름: `RMANARM` (또는 원하는 이름)
4. Public 또는 Private 선택
5. **README, .gitignore, license 추가하지 않기** (이미 있음)

### Step 5: 원격 저장소 연결 및 푸시

```powershell
# 원격 저장소 추가 (YOUR_USERNAME을 실제 GitHub 사용자명으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/RMANARM.git

# 메인 브랜치로 푸시
git push -u origin main
```

## 주의사항

### 제외된 파일/폴더

다음 항목들은 `.gitignore`에 의해 자동으로 제외됩니다:

- `models/` - 모델 파일 (용량이 큼, GitHub에 올리지 않음)
- `config/config.json` - 실제 설정 파일 (개인별로 다름)
- `data/` - 데이터베이스 및 벤치마크 결과
- `__pycache__/` - Python 캐시
- `.venv/` - 가상환경

### 포함된 파일

다음 항목들은 저장소에 포함됩니다:

- 모든 소스 코드 (`src/`)
- `config/config.example.json` - 설정 템플릿
- `requirements.txt` - 의존성 목록
- `README.md` - 프로젝트 설명
- 문서 파일들 (`성능테스트/` 폴더의 마크다운 파일들)

## README 업데이트 권장 사항

현재 README.md에 Ollama 관련 내용이 남아있습니다. 다음 내용으로 업데이트하는 것을 권장합니다:

```markdown
# RAG Personal Knowledge Management System

로컬 LLM 기반 개인 지식 관리 시스템 (PoC)

## 환경 요구사항

- Python 3.10 이상 (3.11 권장)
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
- `config/config.json`에서 모델 경로 설정

4. 설정 파일 준비:
```bash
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
│   └── monitor/      # 파일 시스템 감시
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
```

## 다음 단계

1. `.gitignore` 업데이트
2. `README.md` 업데이트
3. Git 저장소 초기화
4. GitHub에 업로드
