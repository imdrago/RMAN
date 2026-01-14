# llama.cpp 성능 테스트 빠른 시작 가이드

## 📋 체크리스트

### ✅ 수동 작업 (필수)

1. **llama-cpp-python 설치**
   ```powershell
   pip install llama-cpp-python
   ```

2. **GGUF 모델 다운로드**
   ```powershell
   # 방법 1: Python 스크립트 사용 (권장)
   pip install huggingface_hub
   python download_model.py
   
   # 방법 2: 수동 다운로드
   # https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
   # 파일: kanana-nano-2.1b-instruct-Q4_K_M.gguf
   # 저장: models/kanana-nano-2.1b-instruct-Q4_K_M.gguf
   ```

3. **설정 파일 수정**
   - `config/config.json` 파일 열기
   - 다음 내용 추가:
   ```json
   {
     "llm": {
       "mode": "llamacpp",
       "llamacpp": {
         "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
         "context_length": 1024,
         "max_tokens": 128,
         "n_threads": 2,
         "n_gpu_layers": 0
       }
     }
   }
   ```

## 🚀 테스트 실행

### 방법 1: 테스트 스크립트 사용 (권장)

```powershell
python test_llamacpp_benchmark.py
```

### 방법 2: CLI 명령어 사용

```powershell
python -m src.cli benchmark --questions simple
```

## 📊 테스트 내용

- **질문 수**: 5개 (간단한 질문)
- **임베딩 모델**: dragonkue/multilingual-e5-small-ko-v2
- **LLM 모델**: kanana-nano-2.1b-instruct-Q4_K_M.gguf
- **테스트 질문**:
  1. "웹북 시스템의 핵심 원칙은 무엇인가?"
  2. "로컬 전용 데이터 저장이란 무엇인가?"
  3. "PDF 공유 기능은 어떻게 작동하는가?"
  4. "웹북 생성 기능에는 무엇이 포함되는가?"
  5. "프라이버시 및 보안 기능의 주요 특징은?"

## ⚙️ 최적화 설정 (2코어 CPU, 16GB RAM)

```json
{
  "llm": {
    "mode": "llamacpp",
    "llamacpp": {
      "model_path": "./models/kanana-nano-2.1b-instruct-Q4_K_M.gguf",
      "context_length": 1024,    // 2048보다 빠름
      "max_tokens": 128,          // 256보다 빠름
      "n_threads": 2,             // CPU 코어 수와 동일
      "n_gpu_layers": 0           // CPU만 사용
    }
  }
}
```

## 📈 예상 성능

| 항목 | 예상 시간 |
|------|----------|
| **TTFT** | 90-120초 |
| **생성 시간** | 15-25초 |
| **전체 시간** | 105-145초 |

**Ollama 대비**: 36-54% 빠름

## 🔧 문제 해결

### ImportError: No module named 'llama_cpp'
```powershell
pip install llama-cpp-python
```

### ValueError: model_path is required
- 모델 파일 다운로드 확인
- `config.json`에서 `model_path` 확인

### 메모리 부족
- 컨텍스트 길이를 1024로 감소
- 더 작은 양자화 모델 사용

## 📚 상세 가이드

- **환경 구축**: `LLAMACPP_BENCHMARK_SETUP_GUIDE.md`
- **테스트 방법**: `LLAMACPP_BENCHMARK_TEST_GUIDE.md`
- **설정 가이드**: `LLM_FRAMEWORK_SELECTION_GUIDE.md`
