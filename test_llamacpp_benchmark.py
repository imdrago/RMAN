"""
llama.cpp 성능 테스트 스크립트
"""

from datetime import datetime
from src.performance.performance_benchmark import PerformanceBenchmark
from src.performance.config_manager import ConfigManager
from src.performance.question_sets import QuestionSets
from src.performance.results_manager import ResultsManager

def main():
    """llama.cpp 모드로 성능 테스트 실행"""
    
    # 테스트 시작 시간 기록
    test_start_time = datetime.now()
    test_start_timestamp = test_start_time.isoformat()
    
    print(f"\n{'='*60}")
    print(f"llama.cpp 성능 테스트")
    print(f"{'='*60}")
    print(f"테스트 시작 시간: {test_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 설정 로드
    try:
        config_manager = ConfigManager(config_path="config/config.json")
        benchmark = PerformanceBenchmark(config_manager)
        
        # LLM 모드 확인
        llm_mode = benchmark.config.get("llm", {}).get("mode", "ollama")
        print(f"LLM 모드: {llm_mode}")
        
        if llm_mode != "llamacpp":
            print("⚠️  경고: config.json에서 llm.mode가 'llamacpp'로 설정되지 않았습니다.")
            print("   현재 모드로 테스트를 진행합니다.")
        
        # 간단한 질문 5개 가져오기
        questions = QuestionSets.get_questions_by_complexity("simple")
        print(f"질문 수: {len(questions)}")
        print(f"질문 복잡도: simple")
        print(f"{'='*60}\n")
        
        # 벤치마크 실행
        print("벤치마크 시작...\n")
        results = benchmark.run_benchmark(questions, warmup=True)
        
        # 테스트 종료 시간 기록
        test_end_time = datetime.now()
        test_end_timestamp = test_end_time.isoformat()
        test_duration_seconds = (test_end_time - test_start_time).total_seconds()
        
        # 결과 저장
        results_manager = ResultsManager(output_dir="data/benchmark_results")
        env_info = results_manager.collect_environment_info()
        test_id = results_manager.generate_test_id()
        
        # LLM 클라이언트 정보 수집
        llm_client_info = {}
        if hasattr(benchmark.llm_client, 'model_path'):
            # LlamaCppClient인 경우
            llm_client_info = {
                "type": "LlamaCppClient",
                "model_path": benchmark.llm_client.model_path,
                "context_length": benchmark.llm_client.context_length,
                "max_tokens": benchmark.llm_client.max_tokens,
                "n_gpu_layers": getattr(benchmark.llm_client, 'n_gpu_layers', 0),
                "n_threads": getattr(benchmark.llm_client, 'n_threads', "auto"),
                "kv_cache_minimized": benchmark.llm_client.context_length <= 2048
            }
        elif hasattr(benchmark.llm_client, 'model_name'):
            # OllamaClient인 경우
            llm_client_info = {
                "type": "OllamaClient",
                "model_name": benchmark.llm_client.model_name,
                "context_length": benchmark.llm_client.context_length
            }
        
        # JSON 저장
        json_path = results_manager.save_results_to_json(
            results=results,
            test_id=test_id,
            environment_info=env_info,
            config=benchmark.config,
            llm_client_info=llm_client_info,
            test_start_time=test_start_timestamp,
            test_end_time=test_end_timestamp,
            test_duration_seconds=test_duration_seconds
        )
        
        # 요약 출력
        print(f"\n{'='*60}")
        print(f"테스트 완료")
        print(f"{'='*60}")
        print(f"테스트 시작 시간: {test_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"테스트 종료 시간: {test_end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"테스트 소요 시간: {test_duration_seconds:.2f}초")
        print(f"결과 파일: {json_path}")
        print(f"\n성능 요약:")
        
        # 오류가 발생한 결과는 제외하고 통계 계산
        total_times = [r['timings']['t7_total'] for r in results if 'timings' in r and 't7_total' in r['timings'] and 'error' not in r]
        ttft_times = [r['timings'].get('t5_ttft', 0) for r in results if 'timings' in r and 't5_ttft' in r['timings'] and 'error' not in r]
        gen_times = [r['timings'].get('t6_generation', 0) for r in results if 'timings' in r and 't6_generation' in r['timings'] and 'error' not in r]
        
        # 오류 발생한 질문 수 확인
        error_count = sum(1 for r in results if 'error' in r)
        if error_count > 0:
            print(f"\n⚠️  경고: {error_count}개의 질문에서 오류가 발생했습니다.")
            for r in results:
                if 'error' in r:
                    print(f"  - 질문 {r.get('question_num', '?')}: {r['error']}")
        
        if total_times:
            print(f"  평균 전체 시간: {sum(total_times) / len(total_times):.2f}초")
            print(f"  최소: {min(total_times):.2f}초")
            print(f"  최대: {max(total_times):.2f}초")
        
        if ttft_times:
            print(f"  평균 TTFT: {sum(ttft_times) / len(ttft_times):.2f}초")
        
        if gen_times:
            print(f"  평균 생성 시간: {sum(gen_times) / len(gen_times):.2f}초")
        
        print(f"\n{'='*60}")
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
