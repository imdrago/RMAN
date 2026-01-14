"""
GGUF 파일 목록 확인 스크립트
실제 GGUF 파일명을 확인하기 위한 유틸리티
"""

from huggingface_hub import list_repo_files

def check_gguf_repositories():
    """GGUF 저장소의 실제 파일 목록 확인"""
    
    # GGUF 전용 저장소 목록
    gguf_repos = [
        "mradermacher/kanana-nano-2.1b-instruct-GGUF",
        "DevQuasar/kakaocorp.kanana-nano-2.1b-instruct-GGUF",
    ]
    
    print("="*70)
    print("GGUF 파일 목록 확인")
    print("="*70)
    print("\n⚠️  중요:")
    print("   원본 저장소 (kakaocorp/kanana-nano-2.1b-instruct)에는")
    print("   GGUF 파일이 없습니다!")
    print("   GGUF 파일은 별도의 변환 저장소에 있습니다.\n")
    
    for repo_id in gguf_repos:
        print(f"\n{'='*70}")
        print(f"저장소: {repo_id}")
        print(f"URL: https://huggingface.co/{repo_id}")
        print(f"{'='*70}")
        
        try:
            files = list_repo_files(repo_id=repo_id, repo_type="model")
            gguf_files = [f for f in files if f.endswith('.gguf')]
            
            if gguf_files:
                print(f"\n✅ 발견된 GGUF 파일: {len(gguf_files)}개\n")
                
                # Q4_K_M 파일 강조
                q4km_files = [f for f in gguf_files if 'Q4_K_M' in f.upper()]
                if q4km_files:
                    print("  ⭐ Q4_K_M 파일 (권장):")
                    for f in q4km_files:
                        print(f"     📄 {f}")
                    print()
                
                # 모든 GGUF 파일 목록
                print("  전체 GGUF 파일 목록:")
                for f in sorted(gguf_files):
                    marker = "⭐" if 'Q4_K_M' in f.upper() else "  "
                    print(f"     {marker} {f}")
                
                # 파일명만 추출 (다운로드용)
                print(f"\n  📋 다운로드용 파일명 (Q4_K_M 우선):")
                if q4km_files:
                    print(f"     '{q4km_files[0]}'")
                else:
                    q4_files = [f for f in gguf_files if 'Q4' in f.upper()]
                    if q4_files:
                        print(f"     '{q4_files[0]}'")
                    else:
                        print(f"     '{gguf_files[0]}'")
                        
            else:
                print("\n  ❌ GGUF 파일 없음")
                print("     이 저장소에는 GGUF 파일이 없습니다.")
                
        except Exception as e:
            print(f"\n  ❌ 저장소 접근 실패: {e}")
    
    print(f"\n{'='*70}")
    print("사용 방법:")
    print("="*70)
    print("1. 위에서 확인한 파일명을 복사하세요")
    print("2. download_model.py를 실행하거나")
    print("3. 수동으로 다운로드:")
    print("   - 브라우저에서 저장소 URL 방문")
    print("   - 'Files and versions' 탭 클릭")
    print("   - 파일명 클릭하여 다운로드")
    print("="*70)

if __name__ == "__main__":
    try:
        import huggingface_hub
    except ImportError:
        print("huggingface_hub가 설치되지 않았습니다.")
        print("설치 중...")
        import subprocess
        subprocess.check_call(["pip", "install", "huggingface_hub"])
        print("설치 완료!\n")
    
    check_gguf_repositories()
