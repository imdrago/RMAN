"""
벡터DB 및 ChromaDB 초기화 스크립트

사용법:
    python reset_vector_db.py

이 스크립트는:
1. ChromaDB 컬렉션을 완전히 삭제하고 재생성합니다
2. 현재 설정된 임베딩 모델에 맞는 차원으로 새 컬렉션을 생성합니다
3. 기존 벡터 데이터를 모두 삭제합니다
"""

import sys
from pathlib import Path

# 프로젝트 루트를 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.cli.main import RAGCLI
from src.embedding.embedding_generator import EmbeddingGenerator
import json


def reset_vector_db():
    """벡터DB 및 ChromaDB 초기화"""
    print("=" * 60)
    print("벡터DB 및 ChromaDB 초기화 시작")
    print("=" * 60)
    
    try:
        # 설정 로드
        config_dir = Path("config")
        config_file = config_dir / "config.json"
        
        if not config_file.exists():
            print(f"오류: 설정 파일을 찾을 수 없습니다: {config_file}")
            return False
        
        # 설정 파일 읽기 (주석 제거)
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = []
            for line in content.split('\n'):
                if '//' in line:
                    line = line[:line.index('//')]
                if '#' in line and not line.strip().startswith('"'):
                    line = line[:line.index('#')]
                lines.append(line)
            content_cleaned = '\n'.join(lines)
            config = json.loads(content_cleaned)
        
        # 임베딩 모델 설정 확인
        embedding_model = config.get("embedding_model", "BAAI/bge-m3-korean")
        embedding_model_path = config.get("embedding_model_path")
        
        print(f"\n임베딩 모델: {embedding_model}")
        if embedding_model_path:
            print(f"로컬 모델 경로: {embedding_model_path}")
        
        # 임베딩 생성기 초기화 (차원 확인용)
        print("\n임베딩 모델 로드 중...")
        embedding_gen = EmbeddingGenerator(
            model_name=embedding_model,
            model_path=embedding_model_path
        )
        
        # 임베딩 차원 확인
        embedding_dim = embedding_gen.get_embedding_dimension()
        print(f"임베딩 차원: {embedding_dim}")
        
        # RAGCLI 초기화 (ChromaDB 접근용)
        print("\nRAG 시스템 초기화 중...")
        rag_cli = RAGCLI(config_dir="config", data_dir="data")
        
        # 기존 컬렉션 정보 확인
        collection_info = rag_cli.chroma_manager.get_collection_info()
        print(f"\n기존 컬렉션 정보:")
        print(f"  - 이름: {collection_info['name']}")
        print(f"  - 문서 수: {collection_info['count']}")
        print(f"  - 저장 경로: {collection_info['persist_directory']}")
        
        if collection_info['count'] > 0:
            print(f"\n경고: {collection_info['count']}개의 문서가 컬렉션에 있습니다.")
            response = input("모든 데이터를 삭제하고 초기화하시겠습니까? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print("초기화가 취소되었습니다.")
                return False
        
        # ChromaDB 컬렉션 초기화
        print("\nChromaDB 컬렉션 초기화 중...")
        rag_cli.chroma_manager.clear_collection()
        
        # 새 컬렉션 정보 확인
        new_collection_info = rag_cli.chroma_manager.get_collection_info()
        print(f"\n새 컬렉션 정보:")
        print(f"  - 이름: {new_collection_info['name']}")
        print(f"  - 문서 수: {new_collection_info['count']}")
        print(f"  - 저장 경로: {new_collection_info['persist_directory']}")
        
        print("\n" + "=" * 60)
        print("초기화 완료!")
        print("=" * 60)
        print(f"\n다음 단계:")
        print(f"1. 문서를 다시 인덱싱하세요")
        print(f"2. 현재 임베딩 모델: {embedding_model}")
        print(f"3. 임베딩 차원: {embedding_dim}")
        
        return True
        
    except Exception as e:
        print(f"\n오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = reset_vector_db()
    sys.exit(0 if success else 1)
