"""
Question sets for performance benchmarking based on sample_doc.txt
"""

from typing import List, Dict, Optional


class QuestionSets:
    """Manage question sets categorized by complexity"""
    
    # 단순 질문 (Simple - 5개)
    SIMPLE_QUESTIONS = [
        "웹북 시스템의 핵심 원칙은 무엇인가?",
        "로컬 전용 데이터 저장이란 무엇인가?",
        "PDF 공유 기능은 어떻게 작동하는가?",
        "웹북 생성 기능에는 무엇이 포함되는가?",
        "프라이버시 및 보안 기능의 주요 특징은?"
    ]
    
    # 중간 복잡도 질문 (Medium - 5개)
    MEDIUM_QUESTIONS = [
        "데이터 저장 프로세스에서 외부 URL 크롤링은 어떻게 처리되는가?",
        "PDF 공유 프로세스에서 원본 정보 제거는 왜 필요한가?",
        "외부 서비스 사용 프로세스에서 사용자 동의는 어떻게 처리되는가?",
        "하이브리드 검색 기능은 텍스트와 멀티미디어를 어떻게 통합하는가?",
        "경험 기반 맥락 검색에서 시간적 맥락과 경험 메타데이터는 어떻게 결합되는가?"
    ]
    
    # 복잡한 질문 (Complex - 5개)
    COMPLEX_QUESTIONS = [
        "웹북 시스템의 전체 아키텍처를 설명하고, 로컬 환경과 외부 서비스의 관계를 설명하시오.",
        "대용량 데이터 처리 방안에서 배치 처리, 인덱싱 최적화, 스토리지 최적화가 어떻게 연계되는가?",
        "프라이버시 중심 설계에서 로컬 전용 저장, 암호화, 네트워크 차단이 어떻게 통합되어 보안을 보장하는가?",
        "자동 분류 시스템에서 로컬 AI와 선택적 외부 AI의 역할을 비교하고, 클러스터링과 책 제목 생성 프로세스를 설명하시오.",
        "웹북 시스템의 구현 우선순위 5단계를 설명하고, 각 단계의 핵심 기능과 의존성을 분석하시오."
    ]
    
    @classmethod
    def get_all_questions(cls) -> List[Dict[str, str]]:
        """
        Get all questions with complexity labels
        
        Returns:
            List of dictionaries with 'question' and 'complexity' keys
        """
        questions = []
        
        # 단순 질문
        for q in cls.SIMPLE_QUESTIONS:
            questions.append({
                'question': q,
                'complexity': 'simple',
                'expected_tokens': 'short'  # 50-100 tokens
            })
        
        # 중간 복잡도 질문
        for q in cls.MEDIUM_QUESTIONS:
            questions.append({
                'question': q,
                'complexity': 'medium',
                'expected_tokens': 'medium'  # 200-400 tokens
            })
        
        # 복잡한 질문
        for q in cls.COMPLEX_QUESTIONS:
            questions.append({
                'question': q,
                'complexity': 'complex',
                'expected_tokens': 'long'  # 400-600 tokens
            })
        
        return questions
    
    @classmethod
    def get_questions_by_complexity(cls, complexity: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Get questions filtered by complexity
        
        Args:
            complexity: 'simple', 'medium', 'complex', or None for all
            
        Returns:
            List of question dictionaries
        """
        if complexity is None:
            return cls.get_all_questions()
        
        complexity = complexity.lower()
        
        if complexity == 'simple':
            return [{'question': q, 'complexity': 'simple', 'expected_tokens': 'short'} 
                   for q in cls.SIMPLE_QUESTIONS]
        elif complexity == 'medium':
            return [{'question': q, 'complexity': 'medium', 'expected_tokens': 'medium'} 
                   for q in cls.MEDIUM_QUESTIONS]
        elif complexity == 'complex':
            return [{'question': q, 'complexity': 'complex', 'expected_tokens': 'long'} 
                   for q in cls.COMPLEX_QUESTIONS]
        else:
            raise ValueError(f"Invalid complexity: {complexity}. Must be 'simple', 'medium', or 'complex'")
    
    @classmethod
    def get_question_count(cls, complexity: Optional[str] = None) -> int:
        """Get count of questions by complexity"""
        if complexity is None:
            return len(cls.SIMPLE_QUESTIONS) + len(cls.MEDIUM_QUESTIONS) + len(cls.COMPLEX_QUESTIONS)
        
        complexity = complexity.lower()
        if complexity == 'simple':
            return len(cls.SIMPLE_QUESTIONS)
        elif complexity == 'medium':
            return len(cls.MEDIUM_QUESTIONS)
        elif complexity == 'complex':
            return len(cls.COMPLEX_QUESTIONS)
        else:
            return 0
