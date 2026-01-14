# Kanana Nano 2.1B 모델로 변경 완료

## 변경 사항

모든 관련 파일에서 LLM 모델을 `kakaocorp/kanana-nano-2.1b-instruct`로 변경했습니다.

### 변경된 모델 정보

- **모델**: Kakao Kanana Nano 2.1B Instruct
- **GGUF 파일**: `kanana-nano-2.1b-instruct-Q4_K_M.gguf`
- **크기**: 약 1.39GB
- **저장소**: `DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF`
- **양자화**: Q4_K_M (2코어 CPU에 최적)

### 수정된 파일

1. ✅ `download_model.py` - Kanana 모델 다운로드로 변경
2. ✅ `config/config.example.json` - 모델 경로 변경
3. ✅ `LLAMACPP_BENCHMARK_COMPLETE_GUIDE.md` - 모든 참조 업데이트
4. ✅ `LLAMACPP_BENCHMARK_SETUP_GUIDE.md` - 다운로드 방법 업데이트
5. ✅ `LLAMACPP_BENCHMARK_TEST_GUIDE.md` - 테스트 가이드 업데이트
6. ✅ `LLAMACPP_QUICK_START.md` - 빠른 시작 가이드 업데이트

## 사용 방법

### 1. 모델 다운로드

```powershell
# 방법 1: Python 스크립트 (권장)
pip install huggingface_hub
python download_model.py

# 방법 2: 수동 다운로드
# https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF
# 파일: kanana-nano-2.1b-instruct-Q4_K_M.gguf
```

### 2. 설정 파일 수정

`config/config.json`:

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
  },
  "embedding_model": "dragonkue/multilingual-e5-small-ko-v2"
}
```

### 3. 테스트 실행

```powershell
python test_llamacpp_benchmark.py
```

## 모델 정보

### Kanana Nano 2.1B Instruct

- **개발사**: Kakao
- **언어**: 한국어/영어 (Bilingual)
- **파라미터**: 2.1B
- **라이선스**: CC-BY-NC-4.0
- **특징**: 한국어에 최적화된 경량 모델

### 양자화 옵션

| 양자화 | 파일 크기 | 품질 | 속도 | 권장도 (2코어) |
|--------|----------|------|------|---------------|
| Q4_K_M | 1.39GB | 높음 | 빠름 | ⭐⭐⭐⭐⭐ |
| Q5_K_M | 1.58GB | 매우 높음 | 보통 | ⭐⭐⭐⭐ |
| Q3_K_M | 1.2GB | 보통 | 매우 빠름 | ⭐⭐⭐ |

**2코어 CPU 환경에서는 Q4_K_M 권장**

## 예상 성능 (2코어 CPU)

| 항목 | 예상 시간 |
|------|----------|
| **TTFT** | 90-120초 |
| **생성 시간** | 15-25초 |
| **전체 시간** | 105-145초 |

**참고**: Kanana Nano 2.1B는 Qwen2.5 1.5B보다 약간 크지만, 한국어에 최적화되어 있어 품질이 더 좋을 수 있습니다.
