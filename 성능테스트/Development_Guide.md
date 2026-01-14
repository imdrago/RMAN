# 개발 가이드 (Development Guide)

작성 일자: 2026년 1월 10일  
대상: 개발자  
목적: 실무 개발을 위한 단계별 가이드

---

## 목차

1. [개발 환경 설정](#1-개발-환경-설정)
2. [마일스톤별 개발 방안](#2-마일스톤별-개발-방안)
3. [수동 설치 및 설정](#3-수동-설치-및-설정)
4. [테스트 전략 및 예시](#4-테스트-전략-및-예시)
5. [트러블슈팅](#5-트러블슈팅)

---

## 1. 개발 환경 설정

### 1.1 사전 요구사항

#### 1.1.1 필수 소프트웨어

**Windows 사용자:**
- Python 3.10 이상 (3.11 권장)
  - 다운로드: https://www.python.org/downloads/
  - 설치 시 "Add Python to PATH" 체크 필수
- Git
  - 다운로드: https://git-scm.com/download/win
- Cursor (권장) 또는 Visual Studio Code
  - Cursor: https://cursor.sh/ (AI 기반 코드 편집, 프로젝트에서 사용 중)
  - VS Code: https://code.visualstudio.com/ (대안)

**macOS 사용자:**
- Python 3.10 이상 (3.11 권장)
  ```bash
  # Homebrew를 통한 설치 (권장)
  brew install python@3.11
  
  # 또는 공식 사이트에서 다운로드
  # https://www.python.org/downloads/macos/
  ```
- Git (일반적으로 기본 설치됨)
  ```bash
  # 확인
  git --version
  
  # 없으면 설치
  brew install git
  ```
- Cursor (권장) 또는 Visual Studio Code
  - Cursor: https://cursor.sh/ (AI 기반 코드 편집, 프로젝트에서 사용 중)
  - VS Code: https://code.visualstudio.com/ (대안)

#### 1.1.2 선택적 소프트웨어 (개발 편의용)

- **Ollama** (Stage 1에서 LLM 테스트용)
  - Windows: https://ollama.ai/download/windows
  - macOS: https://ollama.ai/download/mac
  - 설치 후 `ollama pull phi3` 명령으로 Phi-3 모델 다운로드

### 1.2 프로젝트 초기 설정

#### 1.2.1 저장소 클론 및 디렉토리 구조 생성

```bash
# 1. 프로젝트 디렉토리 생성
mkdir RMANARM
cd RMANARM

# 2. Git 저장소 초기화 (또는 기존 저장소 클론)
git init
# 또는
# git clone <repository-url>

# 3. 기본 디렉토리 구조 생성
mkdir -p src
mkdir -p tests
mkdir -p docs
mkdir -p data
mkdir -p scripts
```

**권장 디렉토리 구조:**
```
RMANARM/
├── src/                    # 소스 코드
│   ├── parsers/           # 문서 파서
│   ├── embedding/         # 임베딩 관련
│   ├── vector_db/         # 벡터 DB 관련
│   ├── search/            # 검색 엔진
│   ├── llm/               # LLM 연동
│   ├── cli/               # CLI 인터페이스
│   └── utils/             # 유틸리티
├── tests/                 # 테스트 코드
├── docs/                  # 문서
├── data/                  # 테스트 데이터
├── scripts/               # 빌드/배포 스크립트
├── .venv/                 # 가상환경 (gitignore에 추가)
├── requirements.txt       # Python 의존성
└── README.md
```

#### 1.2.2 Python 가상환경(venv) 설정

**Windows:**
```powershell
# 1. 가상환경 생성
python -m venv .venv

# 2. 가상환경 활성화
.venv\Scripts\Activate.ps1

# 만약 실행 정책 오류가 발생하면:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# 또는
.venv\Scripts\activate.bat  # CMD 사용 시
```

**macOS/Linux:**
```bash
# 1. 가상환경 생성
python3 -m venv .venv

# 2. 가상환경 활성화
source .venv/bin/activate
```

**활성화 확인:**
프롬프트 앞에 `(.venv)`가 표시되면 성공:
```
(.venv) PS C:\Users\김용희\Documents\RMANARM>
```

#### 1.2.3 Python 패키지 설치

**Stage 1 (PoC) 필수 패키지:**

```bash
# requirements.txt 생성
cat > requirements.txt << EOF
# 핵심 라이브러리
sentence-transformers>=2.2.2
chromadb>=0.4.15
pymupdf>=1.23.0
watchdog>=3.0.0

# LLM 연동
ollama>=0.1.0

# 유틸리티
python-dotenv>=1.0.0
tqdm>=4.66.0

# 개발 도구
pytest>=7.4.0
pytest-cov>=4.1.0
black>=23.9.0
flake8>=6.1.0
mypy>=1.5.0
EOF

# 패키지 설치
pip install --upgrade pip
pip install -r requirements.txt
```

**설치 확인:**
```bash
# 설치된 패키지 확인
pip list

# 주요 패키지 버전 확인
python -c "import sentence_transformers; print(sentence_transformers.__version__)"
python -c "import chromadb; print(chromadb.__version__)"
python -c "import fitz; print(fitz.version[0])"  # PyMuPDF
```

#### 1.2.4 환경 변수 설정

```bash
# .env 파일 생성 (프로젝트 루트에)
cat > .env << EOF
# Ollama 설정
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=phi3

# ChromaDB 설정
CHROMA_DB_PATH=./data/chroma_db
CHROMA_COLLECTION_NAME=documents

# 전용 폴더 설정
WATCH_FOLDER=./data/documents

# 로그 설정
LOG_LEVEL=INFO
LOG_FILE=./data/app.log
EOF
```

**`.gitignore` 파일 생성:**
```bash
cat > .gitignore << EOF
# 가상환경
.venv/
venv/
env/

# Python 캐시
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# 환경 변수
.env
.env.local

# 데이터 파일
data/
*.db
*.sqlite

# 로그
*.log
logs/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# 빌드 산출물
dist/
build/
*.egg-info/
EOF
```

### 1.3 개발 도구 설정

#### 1.3.1 Cursor / VS Code 확장 프로그램

**권장 확장 프로그램:**
- Python (Microsoft)
- Pylance (Microsoft)
- Black Formatter
- Python Test Explorer
- GitLens

**참고**: Cursor는 VS Code 기반이므로 VS Code 확장 프로그램과 설정이 호환됩니다.

**IDE 설정 (`.vscode/settings.json` 또는 Cursor 설정):**
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": false,
    "python.linting.flake8Enabled": true,
    "python.testing.pytestEnabled": true,
    "editor.formatOnSave": true,
    "files.exclude": {
        "**/__pycache__": true,
        "**/.pytest_cache": true
    }
}
```

#### 1.3.2 Git 설정

```bash
# 사용자 정보 설정 (처음 한 번만)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 초기 커밋
git add .
git commit -m "Initial commit: Project setup"
```

---

## 2. 마일스톤별 개발 방안

### 2.1 마일스톤 1: PoC 완성 (4주)

#### Week 1: 개발 환경 설정 및 기본 인프라 구축

**목표**: 개발 환경 완성 및 기본 파서 구현

**Day 1-2: 프로젝트 구조 및 기본 설정**

1. **프로젝트 구조 생성**
   ```bash
   # src 디렉토리 구조 생성
   mkdir -p src/{parsers,embedding,vector_db,search,llm,cli,utils}
   mkdir -p tests/{unit,integration}
   ```

2. **기본 모듈 파일 생성**
   ```bash
   # 각 디렉토리에 __init__.py 생성
   find src -type d -exec touch {}/__init__.py \;
   find tests -type d -exec touch {}/__init__.py \;
   ```

3. **설정 파일 생성 (`src/config.py`)**
   ```python
   """설정 관리 모듈"""
   import os
   from pathlib import Path
   from dotenv import load_dotenv

   load_dotenv()

   # 프로젝트 루트 경로
   PROJECT_ROOT = Path(__file__).parent.parent

   # 데이터 경로
   DATA_DIR = PROJECT_ROOT / "data"
   CHROMA_DB_PATH = Path(os.getenv("CHROMA_DB_PATH", DATA_DIR / "chroma_db"))
   WATCH_FOLDER = Path(os.getenv("WATCH_FOLDER", DATA_DIR / "documents"))

   # Ollama 설정
   OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
   OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3")

   # 로그 설정
   LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
   LOG_FILE = os.getenv("LOG_FILE", DATA_DIR / "app.log")

   # 디렉토리 생성
   DATA_DIR.mkdir(exist_ok=True)
   CHROMA_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
   WATCH_FOLDER.mkdir(parents=True, exist_ok=True)
   ```

**Day 3-4: 문서 파서 구현**

1. **PDF 파서 구현 (`src/parsers/pdf_parser.py`)**
   ```python
   """PDF 문서 파서"""
   import fitz  # PyMuPDF
   from pathlib import Path
   from typing import List, Dict
   from dataclasses import dataclass

   @dataclass
   class DocumentChunk:
       """문서 청크 데이터 클래스"""
       content: str
       page_number: int
       chunk_index: int
       metadata: Dict

   class PDFParser:
       """PDF 문서를 파싱하여 청크로 분할"""
       
       def __init__(self, chunk_size: int = 512, overlap: int = 50):
           self.chunk_size = chunk_size
           self.overlap = overlap
       
       def parse(self, file_path: Path) -> List[DocumentChunk]:
           """PDF 파일을 파싱하여 청크 리스트 반환"""
           doc = fitz.open(file_path)
           chunks = []
           
           for page_num in range(len(doc)):
               page = doc[page_num]
               text = page.get_text()
               
               # 텍스트를 청크로 분할
               page_chunks = self._split_text(text, page_num)
               chunks.extend(page_chunks)
           
           doc.close()
           return chunks
       
       def _split_text(self, text: str, page_num: int) -> List[DocumentChunk]:
           """텍스트를 청크로 분할"""
           words = text.split()
           chunks = []
           chunk_index = 0
           
           i = 0
           while i < len(words):
               chunk_words = words[i:i + self.chunk_size]
               chunk_text = " ".join(chunk_words)
               
               chunk = DocumentChunk(
                   content=chunk_text,
                   page_number=page_num + 1,
                   chunk_index=chunk_index,
                   metadata={
                       "source": str(file_path),
                       "page": page_num + 1
                   }
               )
               chunks.append(chunk)
               
               i += self.chunk_size - self.overlap
               chunk_index += 1
           
           return chunks
   ```

2. **파서 테스트 작성 (`tests/unit/test_pdf_parser.py`)**
   ```python
   """PDF 파서 테스트"""
   import pytest
   from pathlib import Path
   from src.parsers.pdf_parser import PDFParser, DocumentChunk

   @pytest.fixture
   def pdf_parser():
       return PDFParser(chunk_size=100, overlap=10)

   @pytest.fixture
   def sample_pdf(tmp_path):
       """테스트용 PDF 파일 생성"""
       # 실제 테스트에서는 data/ 폴더에 샘플 PDF를 준비
       pdf_path = Path("data/sample.pdf")
       if not pdf_path.exists():
           pytest.skip("Sample PDF not found")
       return pdf_path

   def test_parse_pdf(pdf_parser, sample_pdf):
       """PDF 파싱 테스트"""
       chunks = pdf_parser.parse(sample_pdf)
       
       assert len(chunks) > 0
       assert all(isinstance(chunk, DocumentChunk) for chunk in chunks)
       assert all(chunk.page_number > 0 for chunk in chunks)

   def test_chunk_size(pdf_parser, sample_pdf):
       """청크 크기 테스트"""
       chunks = pdf_parser.parse(sample_pdf)
       
       # 각 청크의 단어 수가 chunk_size 이하인지 확인
       for chunk in chunks:
           word_count = len(chunk.content.split())
           assert word_count <= pdf_parser.chunk_size + 10  # 약간의 여유
   ```

**Day 5: 테스트 실행 및 검증**

```bash
# 테스트 실행
pytest tests/unit/test_pdf_parser.py -v

# 커버리지 포함
pytest tests/unit/test_pdf_parser.py --cov=src/parsers --cov-report=html
```

**실제 테스트 예시:**
```bash
# 1. 샘플 PDF 준비
# data/sample.pdf 파일을 준비 (또는 테스트용 PDF 생성)

# 2. 파서 테스트 실행
python -m pytest tests/unit/test_pdf_parser.py -v

# 예상 출력:
# ============================= test session starts ==============================
# tests/unit/test_pdf_parser.py::test_parse_pdf PASSED
# tests/unit/test_pdf_parser.py::test_chunk_size PASSED
# =============================== 2 passed in 0.5s ===============================
```

#### Week 2: RAG 파이프라인 핵심 기능 구현

**Day 1-2: 임베딩 생성 구현**

1. **임베딩 모듈 구현 (`src/embedding/embedder.py`)**
   ```python
   """임베딩 생성 모듈"""
   from sentence_transformers import SentenceTransformer
   from typing import List
   import numpy as np

   class Embedder:
       """문서 청크를 벡터로 변환"""
       
       def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
           """
           Args:
               model_name: sentence-transformers 모델명
           """
           self.model = SentenceTransformer(model_name)
           self.model_name = model_name
       
       def embed(self, texts: List[str]) -> np.ndarray:
           """텍스트 리스트를 임베딩 벡터로 변환"""
           return self.model.encode(texts, show_progress_bar=True)
       
       def embed_single(self, text: str) -> np.ndarray:
           """단일 텍스트를 임베딩 벡터로 변환"""
           return self.model.encode([text])[0]
   ```

2. **임베딩 테스트 (`tests/unit/test_embedder.py`)**
   ```python
   """임베딩 모듈 테스트"""
   import pytest
   import numpy as np
   from src.embedding.embedder import Embedder

   @pytest.fixture
   def embedder():
       return Embedder()

   def test_embed_single(embedder):
       """단일 텍스트 임베딩 테스트"""
       text = "This is a test document"
       embedding = embedder.embed_single(text)
       
       assert isinstance(embedding, np.ndarray)
       assert embedding.shape[0] == 384  # all-MiniLM-L6-v2 차원

   def test_embed_multiple(embedder):
       """다중 텍스트 임베딩 테스트"""
       texts = ["First document", "Second document", "Third document"]
       embeddings = embedder.embed(texts)
       
       assert embeddings.shape == (3, 384)
       assert all(isinstance(emb, np.ndarray) for emb in embeddings)
   ```

**Day 3-4: ChromaDB 통합**

1. **벡터 DB 모듈 구현 (`src/vector_db/chroma_manager.py`)**
   ```python
   """ChromaDB 관리 모듈"""
   import chromadb
   from chromadb.config import Settings
   from pathlib import Path
   from typing import List, Dict, Optional
   import numpy as np

   class ChromaManager:
       """ChromaDB 벡터 데이터베이스 관리"""
       
       def __init__(self, db_path: Path, collection_name: str = "documents"):
           self.db_path = db_path
           self.collection_name = collection_name
           
           # ChromaDB 클라이언트 초기화
           self.client = chromadb.PersistentClient(
               path=str(db_path),
               settings=Settings(anonymized_telemetry=False)
           )
           
           # 컬렉션 가져오기 또는 생성
           self.collection = self.client.get_or_create_collection(
               name=collection_name,
               metadata={"hnsw:space": "cosine"}
           )
       
       def add_documents(
           self,
           texts: List[str],
           embeddings: np.ndarray,
           metadatas: List[Dict],
           ids: List[str]
       ):
           """문서를 벡터 DB에 추가"""
           # numpy 배열을 리스트로 변환
           embeddings_list = embeddings.tolist()
           
           self.collection.add(
               embeddings=embeddings_list,
               documents=texts,
               metadatas=metadatas,
               ids=ids
           )
       
       def search(
           self,
           query_embedding: np.ndarray,
           n_results: int = 5
       ) -> Dict:
           """유사 문서 검색"""
           results = self.collection.query(
               query_embeddings=[query_embedding.tolist()],
               n_results=n_results
           )
           
           return results
       
       def get_collection_info(self) -> Dict:
           """컬렉션 정보 조회"""
           return {
               "count": self.collection.count(),
               "name": self.collection.name
           }
   ```

2. **통합 테스트 (`tests/integration/test_rag_pipeline.py`)**
   ```python
   """RAG 파이프라인 통합 테스트"""
   import pytest
   from pathlib import Path
   from src.parsers.pdf_parser import PDFParser
   from src.embedding.embedder import Embedder
   from src.vector_db.chroma_manager import ChromaManager
   import tempfile
   import shutil

   @pytest.fixture
   def temp_db():
       """임시 DB 디렉토리"""
       temp_dir = tempfile.mkdtemp()
       yield Path(temp_dir)
       shutil.rmtree(temp_dir)

   def test_full_pipeline(temp_db, sample_pdf):
       """전체 RAG 파이프라인 테스트"""
       # 1. 문서 파싱
       parser = PDFParser()
       chunks = parser.parse(sample_pdf)
       
       assert len(chunks) > 0
       
       # 2. 임베딩 생성
       embedder = Embedder()
       texts = [chunk.content for chunk in chunks]
       embeddings = embedder.embed(texts)
       
       assert embeddings.shape[0] == len(chunks)
       
       # 3. 벡터 DB에 저장
       db_manager = ChromaManager(temp_db / "chroma_db")
       metadatas = [chunk.metadata for chunk in chunks]
       ids = [f"{sample_pdf.stem}_{i}" for i in range(len(chunks))]
       
       db_manager.add_documents(
           texts=texts,
           embeddings=embeddings,
           metadatas=metadatas,
           ids=ids
       )
       
       # 4. 검색 테스트
       query = "test query"
       query_embedding = embedder.embed_single(query)
       results = db_manager.search(query_embedding, n_results=3)
       
       assert len(results["documents"][0]) > 0
       assert "documents" in results
       assert "metadatas" in results
   ```

**실제 테스트 실행:**
```bash
# 통합 테스트 실행
pytest tests/integration/test_rag_pipeline.py -v -s

# 전체 테스트 실행
pytest tests/ -v --cov=src --cov-report=term-missing
```

#### Week 3: LLM 연동 및 출처 인용

**Day 1-2: Ollama 연동**

1. **LLM 클라이언트 구현 (`src/llm/ollama_client.py`)**
   ```python
   """Ollama LLM 클라이언트"""
   import ollama
   from typing import List, Dict
   from src.config import OLLAMA_BASE_URL, OLLAMA_MODEL

   class OllamaClient:
       """Ollama API 클라이언트"""
       
       def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
           self.base_url = base_url
           self.model = model
           # ollama 클라이언트는 기본적으로 localhost:11434 사용
       
       def generate(self, prompt: str, context: List[str] = None) -> str:
           """프롬프트를 기반으로 응답 생성"""
           # 컨텍스트를 프롬프트에 포함
           full_prompt = self._build_prompt(prompt, context)
           
           response = ollama.generate(
               model=self.model,
               prompt=full_prompt
           )
           
           return response["response"]
       
       def _build_prompt(self, prompt: str, context: List[str] = None) -> str:
           """프롬프트 구성"""
           system_prompt = """You are a helpful assistant that answers questions based on the provided context. 
           Always cite the source when referencing information from the context."""
           
           if context:
               context_text = "\n\n".join([
                   f"[Source {i+1}]: {ctx}" 
                   for i, ctx in enumerate(context)
               ])
               return f"{system_prompt}\n\nContext:\n{context_text}\n\nQuestion: {prompt}\n\nAnswer:"
           
           return f"{system_prompt}\n\nQuestion: {prompt}\n\nAnswer:"
   ```

2. **출처 인용 로직 (`src/llm/citation.py`)**
   ```python
   """출처 인용 관리"""
   from typing import List, Dict
   import re

   class CitationManager:
       """출처 인용 관리"""
       
       def extract_citations(self, text: str) -> List[Dict]:
           """텍스트에서 출처 인용 추출"""
           # [Source 1] 형식의 인용 찾기
           pattern = r'\[Source (\d+)\]'
           citations = []
           
           for match in re.finditer(pattern, text):
               source_num = int(match.group(1))
               citations.append({
                   "source_number": source_num,
                   "position": match.start()
               })
           
           return citations
       
       def format_response_with_citations(
           self,
           response: str,
           search_results: Dict
       ) -> Dict:
           """응답과 출처 정보를 결합"""
           citations = self.extract_citations(response)
           
           # 검색 결과에서 메타데이터 추출
           formatted_citations = []
           for citation in citations:
               source_num = citation["source_number"]
               if source_num <= len(search_results["metadatas"][0]):
                   metadata = search_results["metadatas"][0][source_num - 1]
                   formatted_citations.append({
                       "source_number": source_num,
                       "metadata": metadata,
                       "content": search_results["documents"][0][source_num - 1]
                   })
           
           return {
               "response": response,
               "citations": formatted_citations
           }
   ```

**Day 3-4: CLI 인터페이스 구현**

1. **CLI 메인 (`src/cli/main.py`)**
   ```python
   """CLI 메인 인터페이스"""
   import click
   from pathlib import Path
   from src.config import WATCH_FOLDER
   from src.parsers.pdf_parser import PDFParser
   from src.embedding.embedder import Embedder
   from src.vector_db.chroma_manager import ChromaManager
   from src.llm.ollama_client import OllamaClient
   from src.llm.citation import CitationManager

   @click.group()
   def cli():
       """RMANARM - 로컬 LLM 기반 지식 관리 시스템"""
       pass

   @cli.command()
   @click.argument("query")
   def search(query: str):
       """문서 검색 및 질의응답"""
       click.echo(f"검색 중: {query}")
       
       # 임베딩 생성
       embedder = Embedder()
       query_embedding = embedder.embed_single(query)
       
       # 벡터 DB 검색
       db_manager = ChromaManager(Path("./data/chroma_db"))
       results = db_manager.search(query_embedding, n_results=5)
       
       # LLM 응답 생성
       llm_client = OllamaClient()
       context = results["documents"][0]
       response = llm_client.generate(query, context)
       
       # 출처 인용 처리
       citation_manager = CitationManager()
       formatted = citation_manager.format_response_with_citations(
           response, results
       )
       
       # 결과 출력
       click.echo("\n답변:")
       click.echo(formatted["response"])
       click.echo("\n출처:")
       for citation in formatted["citations"]:
           click.echo(f"  [{citation['source_number']}] {citation['metadata']}")

   @cli.command()
   @click.argument("file_path", type=click.Path(exists=True))
   def index(file_path: str):
       """문서 인덱싱"""
       file_path = Path(file_path)
       click.echo(f"인덱싱 중: {file_path}")
       
       # 파싱
       parser = PDFParser()
       chunks = parser.parse(file_path)
       click.echo(f"  - {len(chunks)}개 청크 생성")
       
       # 임베딩
       embedder = Embedder()
       texts = [chunk.content for chunk in chunks]
       embeddings = embedder.embed(texts)
       click.echo(f"  - 임베딩 생성 완료")
       
       # 벡터 DB 저장
       db_manager = ChromaManager(Path("./data/chroma_db"))
       metadatas = [chunk.metadata for chunk in chunks]
       ids = [f"{file_path.stem}_{i}" for i in range(len(chunks))]
       
       db_manager.add_documents(
           texts=texts,
           embeddings=embeddings,
           metadatas=metadatas,
           ids=ids
       )
       click.echo(f"  - 벡터 DB 저장 완료")

   if __name__ == "__main__":
       cli()
   ```

2. **CLI 테스트**
   ```bash
   # CLI 설치
   pip install -e .

   # setup.py 생성 필요
   # 또는 직접 실행
   python -m src.cli.main index data/sample.pdf
   python -m src.cli.main search "What is this document about?"
   ```

#### Week 4: 성능 벤치마크 및 최적화

**성능 벤치마크 스크립트 (`scripts/benchmark.py`)**
```python
"""성능 벤치마크 스크립트"""
import time
from pathlib import Path
from src.parsers.pdf_parser import PDFParser
from src.embedding.embedder import Embedder
from src.vector_db.chroma_manager import ChromaManager

def benchmark_indexing(pdf_path: Path):
    """인덱싱 성능 측정"""
    print(f"인덱싱 벤치마크: {pdf_path.name}")
    
    # 파싱 시간 측정
    start = time.time()
    parser = PDFParser()
    chunks = parser.parse(pdf_path)
    parse_time = time.time() - start
    print(f"  파싱 시간: {parse_time:.2f}초 ({len(chunks)}개 청크)")
    
    # 임베딩 시간 측정
    start = time.time()
    embedder = Embedder()
    texts = [chunk.content for chunk in chunks]
    embeddings = embedder.embed(texts)
    embed_time = time.time() - start
    print(f"  임베딩 시간: {embed_time:.2f}초")
    
    # 저장 시간 측정
    start = time.time()
    db_manager = ChromaManager(Path("./data/chroma_db"))
    metadatas = [chunk.metadata for chunk in chunks]
    ids = [f"{pdf_path.stem}_{i}" for i in range(len(chunks))]
    db_manager.add_documents(texts, embeddings, metadatas, ids)
    save_time = time.time() - start
    print(f"  저장 시간: {save_time:.2f}초")
    
    total_time = parse_time + embed_time + save_time
    print(f"  총 시간: {total_time:.2f}초")
    
    return total_time

def benchmark_search():
    """검색 성능 측정"""
    print("검색 벤치마크")
    
    embedder = Embedder()
    db_manager = ChromaManager(Path("./data/chroma_db"))
    
    queries = [
        "What is the main topic?",
        "Who are the authors?",
        "What are the key findings?"
    ]
    
    for query in queries:
        start = time.time()
        query_embedding = embedder.embed_single(query)
        results = db_manager.search(query_embedding, n_results=5)
        search_time = time.time() - start
        print(f"  '{query}': {search_time:.2f}초")

if __name__ == "__main__":
    # 샘플 PDF로 테스트
    sample_pdf = Path("data/sample.pdf")
    if sample_pdf.exists():
        benchmark_indexing(sample_pdf)
        benchmark_search()
    else:
        print("샘플 PDF를 data/ 폴더에 준비해주세요.")
```

---

## 3. 수동 설치 및 설정

### 3.1 프로젝트 시작 시 필수 설치

#### 3.1.1 Python 및 기본 도구

**Windows:**
1. Python 3.11 다운로드 및 설치
   - https://www.python.org/downloads/
   - 설치 시 "Add Python to PATH" 체크 필수
   - 설치 확인: `python --version`

2. Git 설치
   - https://git-scm.com/download/win
   - 설치 확인: `git --version`

**macOS:**
```bash
# Homebrew 설치 (없는 경우)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Python 설치
brew install python@3.11

# Git 확인 (일반적으로 기본 설치됨)
git --version
```

#### 3.1.2 Ollama 설치 (Stage 1에서 필요)

**Windows:**
1. https://ollama.ai/download/windows 에서 다운로드
2. 설치 후 Ollama 서비스가 자동 실행됨
3. 확인: 브라우저에서 http://localhost:11434 접속

**macOS:**
```bash
# Homebrew를 통한 설치
brew install ollama

# 또는 공식 사이트에서 다운로드
# https://ollama.ai/download/mac
```

**Phi-3 모델 다운로드:**
```bash
ollama pull phi3

# 확인
ollama list
```

#### 3.1.3 개발 도구 (선택사항)

**Cursor / VS Code:**
- Cursor: https://cursor.sh/ (권장, AI 기반 코드 편집 기능 내장)
- VS Code: https://code.visualstudio.com/ (대안)

**확장 프로그램 설치:**
- Python (Microsoft)
- Pylance (Microsoft)
- Black Formatter
- Python Test Explorer

### 3.2 마일스톤별 추가 설치

#### 마일스톤 1 (PoC) - 추가 설치 없음

모든 필수 패키지는 `requirements.txt`에 포함되어 있으며, `pip install -r requirements.txt`로 설치됩니다.

#### 마일스톤 2 (GUI) - 추가 설치 필요

**Node.js 및 npm 설치:**
- Windows: https://nodejs.org/ (LTS 버전 권장)
- macOS: `brew install node`

**Tauri CLI 설치:**
```bash
# Rust 설치 (Tauri 필요)
# Windows: https://rustup.rs/ 에서 rustup-init.exe 다운로드
# macOS: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Tauri CLI 설치
npm install -g @tauri-apps/cli

# 확인
tauri --version
```

**추가 Python 패키지:**
```bash
# MS Office 문서 지원
pip install python-docx openpyxl python-pptx
```

#### 마일스톤 3 (배포) - 추가 설치 필요

**Windows:**
- WiX Toolset (MSI 빌드용)
  - https://wixtoolset.org/releases/
  - 또는 NSIS: https://nsis.sourceforge.io/Download

**macOS:**
- Xcode Command Line Tools
  ```bash
  xcode-select --install
  ```
- Apple Developer 계정 (코드 서명용)
  - https://developer.apple.com/

---

## 4. 테스트 전략 및 예시

### 4.1 테스트 구조

```
tests/
├── unit/              # 단위 테스트
│   ├── test_parsers.py
│   ├── test_embedding.py
│   └── test_vector_db.py
├── integration/       # 통합 테스트
│   ├── test_rag_pipeline.py
│   └── test_cli.py
└── fixtures/          # 테스트 픽스처
    └── sample_documents/
```

### 4.2 실제 테스트 예시

#### 예시 1: PDF 파서 단위 테스트

**테스트 파일:** `tests/unit/test_pdf_parser.py`
```python
import pytest
from pathlib import Path
from src.parsers.pdf_parser import PDFParser

def test_parse_simple_pdf():
    """간단한 PDF 파싱 테스트"""
    parser = PDFParser(chunk_size=100)
    pdf_path = Path("tests/fixtures/sample_documents/simple.pdf")
    
    chunks = parser.parse(pdf_path)
    
    assert len(chunks) > 0
    assert all(chunk.page_number > 0 for chunk in chunks)

def test_chunk_overlap():
    """청크 오버랩 테스트"""
    parser = PDFParser(chunk_size=50, overlap=10)
    pdf_path = Path("tests/fixtures/sample_documents/test.pdf")
    
    chunks = parser.parse(pdf_path)
    
    # 연속된 청크 간 오버랩 확인
    if len(chunks) > 1:
        chunk1_words = set(chunks[0].content.split())
        chunk2_words = set(chunks[1].content.split())
        overlap_words = chunk1_words & chunk2_words
        assert len(overlap_words) > 0  # 오버랩이 있어야 함
```

**실행:**
```bash
pytest tests/unit/test_pdf_parser.py -v
```

#### 예시 2: RAG 파이프라인 통합 테스트

**테스트 파일:** `tests/integration/test_rag_pipeline.py`
```python
import pytest
from src.parsers.pdf_parser import PDFParser
from src.embedding.embedder import Embedder
from src.vector_db.chroma_manager import ChromaManager
from src.llm.ollama_client import OllamaClient
import tempfile
import shutil
from pathlib import Path

@pytest.fixture
def test_db():
    """테스트용 임시 DB"""
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "test_db"
    yield db_path
    shutil.rmtree(temp_dir)

def test_end_to_end_rag(test_db):
    """End-to-End RAG 파이프라인 테스트"""
    # 1. 문서 파싱
    parser = PDFParser()
    pdf_path = Path("tests/fixtures/sample_documents/test.pdf")
    chunks = parser.parse(pdf_path)
    
    # 2. 임베딩 생성
    embedder = Embedder()
    texts = [chunk.content for chunk in chunks]
    embeddings = embedder.embed(texts)
    
    # 3. 벡터 DB 저장
    db_manager = ChromaManager(test_db)
    metadatas = [chunk.metadata for chunk in chunks]
    ids = [f"test_{i}" for i in range(len(chunks))]
    db_manager.add_documents(texts, embeddings, metadatas, ids)
    
    # 4. 검색
    query = "What is the main topic?"
    query_embedding = embedder.embed_single(query)
    results = db_manager.search(query_embedding, n_results=3)
    
    # 5. 검증
    assert len(results["documents"][0]) == 3
    assert "metadatas" in results
    
    # 6. LLM 응답 (Ollama 실행 중인 경우만)
    try:
        llm_client = OllamaClient()
        context = results["documents"][0]
        response = llm_client.generate(query, context)
        assert len(response) > 0
    except Exception:
        pytest.skip("Ollama not running")
```

**실행:**
```bash
# Ollama 실행 후
pytest tests/integration/test_rag_pipeline.py -v -s
```

#### 예시 3: 성능 테스트

**테스트 파일:** `tests/performance/test_indexing_speed.py`
```python
import pytest
import time
from pathlib import Path
from src.parsers.pdf_parser import PDFParser
from src.embedding.embedder import Embedder

@pytest.mark.performance
def test_indexing_speed():
    """인덱싱 속도 테스트 (목표: 100페이지 < 30초)"""
    parser = PDFParser()
    embedder = Embedder()
    
    pdf_path = Path("tests/fixtures/sample_documents/large.pdf")
    if not pdf_path.exists():
        pytest.skip("Large PDF not found")
    
    start = time.time()
    chunks = parser.parse(pdf_path)
    parse_time = time.time() - start
    
    start = time.time()
    texts = [chunk.content for chunk in chunks]
    embeddings = embedder.embed(texts)
    embed_time = time.time() - start
    
    total_time = parse_time + embed_time
    
    print(f"파싱 시간: {parse_time:.2f}초")
    print(f"임베딩 시간: {embed_time:.2f}초")
    print(f"총 시간: {total_time:.2f}초")
    
    # 성공 기준: 100페이지 기준 30초 이하
    # (실제 페이지 수에 비례하여 계산)
    assert total_time < 30, f"인덱싱이 너무 느림: {total_time:.2f}초"
```

**실행:**
```bash
pytest tests/performance/ -v -m performance
```

### 4.3 테스트 실행 가이드

**전체 테스트 실행:**
```bash
# 모든 테스트
pytest tests/ -v

# 커버리지 포함
pytest tests/ --cov=src --cov-report=html

# 특정 카테고리만
pytest tests/unit/ -v
pytest tests/integration/ -v
```

**CI/CD용 테스트:**
```bash
# 실패 시 즉시 중단
pytest tests/ -v --tb=short

# 병렬 실행 (pytest-xdist 필요)
pytest tests/ -n auto
```

---

## 5. 트러블슈팅

### 5.1 일반적인 문제

#### 문제 1: 가상환경 활성화 실패 (Windows)

**증상:**
```
.venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled
```

**해결:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### 문제 2: Ollama 연결 실패

**증상:**
```
Connection refused to http://localhost:11434
```

**해결:**
```bash
# Ollama 서비스 확인
# Windows: 서비스 관리자에서 Ollama 서비스 시작
# macOS: ollama serve

# 또는 Ollama 재시작
ollama serve
```

#### 문제 3: ChromaDB 경로 오류

**증상:**
```
Permission denied: ./data/chroma_db
```

**해결:**
```bash
# 디렉토리 생성 및 권한 확인
mkdir -p data/chroma_db
chmod 755 data/chroma_db
```

### 5.2 플랫폼별 이슈

#### Windows: 경로 문제

**문제:** 백슬래시와 슬래시 혼용
**해결:** `pathlib.Path` 사용 권장

#### macOS: 권한 문제

**문제:** 파일 시스템 접근 권한
**해결:** 
```bash
# 터미널에 전체 디스크 접근 권한 부여
# 시스템 설정 > 보안 및 개인 정보 보호 > 개인 정보 보호 > 전체 디스크 접근
```

---

## 부록

### A. 유용한 명령어 모음

```bash
# 가상환경 활성화
# Windows
.venv\Scripts\activate
# macOS
source .venv/bin/activate

# 패키지 설치
pip install -r requirements.txt

# 테스트 실행
pytest tests/ -v

# 코드 포맷팅
black src/ tests/

# 린팅
flake8 src/ tests/

# 타입 체크
mypy src/
```

### B. 개발 워크플로우

1. **기능 개발 시작 전:**
   ```bash
   git checkout -b feature/feature-name
   ```

2. **개발 중:**
   ```bash
   # 테스트 실행
   pytest tests/ -v
   
   # 커밋
   git add .
   git commit -m "feat: add feature description"
   ```

3. **완료 후:**
   ```bash
   # 테스트 및 린팅
   pytest tests/ --cov=src
   black src/ tests/
   flake8 src/ tests/
   
   # 푸시
   git push origin feature/feature-name
   ```

---

**문서 끝**
