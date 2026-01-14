"""
GGUF 모델 다운로드 스크립트
"""

from huggingface_hub import hf_hub_download, list_repo_files
import os
from pathlib import Path

def download_kanana_model():
    """Kakao Kanana Nano 2.1B Instruct GGUF 모델 다운로드"""
    
    # 모델 디렉토리 생성
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    print("="*60)
    print("GGUF 모델 다운로드")
    print("="*60)
    print("모델: Kakao Kanana Nano 2.1B Instruct (Q4_K_M 양자화)")
    print("크기: 약 1.5GB")
    print("="*60)
    
    # 여러 저장소와 파일명 조합 시도
    repo_configs = [
        {
            "repo_id": "mradermacher/kanana-nano-2.1b-instruct-GGUF",
            "filename": "kanana-nano-2.1b-instruct-Q4_K_M.gguf",
            "url": "https://huggingface.co/mradermacher/kanana-nano-2.1b-instruct-GGUF"
        },
        {
            "repo_id": "DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF",
            "filename": "kanana-nano-2.1b-instruct-Q4_K_M.gguf",
            "url": "https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF"
        },
        {
            "repo_id": "DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF",
            "filename": "kakaocorp.kanana-nano-2.1b-instruct-Q4_K_M.gguf",
            "url": "https://huggingface.co/DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF"
        }
    ]
    
    print("\n다운로드 시작...")
    
    # 먼저 각 저장소의 실제 파일 목록 확인
    print("\n📋 저장소별 파일 목록 확인 중...")
    available_files = {}
    
    for config in repo_configs:
        repo_id = config["repo_id"]
        try:
            print(f"\n  {repo_id} 확인 중...")
            files = list_repo_files(repo_id=repo_id, repo_type="model")
            gguf_files = [f for f in files if f.endswith('.gguf')]
            if gguf_files:
                available_files[repo_id] = gguf_files
                print(f"    ✅ 발견된 GGUF 파일: {len(gguf_files)}개")
                for f in gguf_files[:5]:  # 처음 5개만 표시
                    print(f"       - {f}")
                if len(gguf_files) > 5:
                    print(f"       ... 외 {len(gguf_files) - 5}개")
            else:
                print(f"    ⚠️  GGUF 파일 없음")
        except Exception as e:
            print(f"    ❌ 저장소 접근 실패: {str(e)[:80]}")
    
    # Q4_K_M 파일 찾기
    print("\n🔍 Q4_K_M 양자화 파일 검색 중...")
    target_file = None
    target_repo = None
    
    for repo_id, files in available_files.items():
        q4km_files = [f for f in files if 'Q4_K_M' in f.upper() or 'Q4KM' in f.upper()]
        if q4km_files:
            target_file = q4km_files[0]
            target_repo = repo_id
            print(f"  ✅ 발견: {repo_id}")
            print(f"     파일: {target_file}")
            break
    
    # Q4_K_M이 없으면 다른 Q4 버전 시도
    if not target_file:
        print("  ⚠️  Q4_K_M 파일 없음, 다른 Q4 버전 검색 중...")
        for repo_id, files in available_files.items():
            q4_files = [f for f in files if 'Q4' in f.upper() and f.endswith('.gguf')]
            if q4_files:
                target_file = q4_files[0]
                target_repo = repo_id
                print(f"  ✅ 발견: {repo_id}")
                print(f"     파일: {target_file}")
                break
    
    # 실제 파일명으로 다운로드 시도
    if target_file and target_repo:
        print(f"\n📥 다운로드 시작: {target_repo}/{target_file}")
        try:
            model_path = hf_hub_download(
                repo_id=target_repo,
                filename=target_file,
                local_dir=str(models_dir)
            )
            
            print(f"\n✅ 모델 다운로드 완료!")
            print(f"   저장소: {target_repo}")
            print(f"   파일명: {target_file}")
            print(f"   경로: {model_path}")
            print(f"\n다음 단계:")
            print(f"  1. config/config.json에서 llm.mode를 'llamacpp'로 설정")
            print(f"  2. config/config.json에서 model_path를 './models/{target_file}'로 설정")
            print(f"  3. python test_llamacpp_benchmark.py 실행")
            return 0
        except Exception as e:
            print(f"\n❌ 다운로드 실패: {e}")
    
    # 자동 검색 실패 시 기존 방식으로 시도
    print("\n🔄 기존 방식으로 다운로드 시도...")
    for i, config in enumerate(repo_configs, 1):
        print(f"\n[{i}/{len(repo_configs)}] 시도 중: {config['repo_id']}")
        print(f"   파일명: {config['filename']}")
        
        try:
            model_path = hf_hub_download(
                repo_id=config["repo_id"],
                filename=config["filename"],
                local_dir=str(models_dir)
            )
            
            print(f"\n✅ 모델 다운로드 완료!")
            print(f"   저장소: {config['repo_id']}")
            print(f"   파일명: {config['filename']}")
            print(f"   경로: {model_path}")
            print(f"\n다음 단계:")
            print(f"  1. config/config.json에서 llm.mode를 'llamacpp'로 설정")
            print(f"  2. config/config.json에서 model_path를 './models/{config['filename']}'로 설정")
            print(f"  3. python test_llamacpp_benchmark.py 실행")
            return 0
            
        except Exception as e:
            print(f"   ❌ 실패: {str(e)[:100]}")
            continue
    
    # 모든 시도 실패
    print(f"\n❌ 모든 다운로드 시도 실패")
    print(f"\n📚 실제 파일명 확인 방법:")
    print(f"  1. 다음 저장소 중 하나를 브라우저에서 방문:")
    for config in repo_configs:
        print(f"     - {config['url']}")
    print(f"\n  2. 'Files and versions' 탭 클릭")
    print(f"  3. '.gguf' 확장자를 가진 파일 목록 확인")
    print(f"  4. 'Q4_K_M' 또는 'Q4'가 포함된 파일명 확인")
    print(f"\n  5. 확인된 파일명으로 수동 다운로드:")
    print(f"     - 파일명을 복사")
    print(f"     - models/ 디렉토리에 저장")
    print(f"     - config/config.json에서 model_path 설정")
    
    # 발견된 파일 목록 출력
    if available_files:
        print(f"\n📋 발견된 GGUF 파일 목록:")
        for repo_id, files in available_files.items():
            print(f"\n  {repo_id}:")
            for f in files:
                print(f"    - {f}")
    
    return 1

if __name__ == "__main__":
    try:
        import huggingface_hub
    except ImportError:
        print("huggingface_hub가 설치되지 않았습니다.")
        print("설치 중...")
        import subprocess
        subprocess.check_call(["pip", "install", "huggingface_hub"])
        print("설치 완료!\n")
    
    exit(download_kanana_model())
