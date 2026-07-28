import os
import sys

# 프로젝트 루트 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from modules.pipeline import DocuAgentPipeline

def test_pipeline_execution():
    print("==================================================")
    print("DocuAgent End-to-End Pipeline Integration Test")
    print("==================================================")

    # 1. 테스트용 샘플 문서 파일 생성
    sample_file_path = os.path.join(os.path.dirname(__file__), "sample_doc.txt")
    sample_content = """
    [DocuAgent 차세대 문서 자동 검증 시스템 제안서]
    - 문서 작성일: 2026년 7월 27일
    - 개발 상태: 1단계 RAG 및 2단계 Multi-Agent 구축 진행
    - 개발 시작일: 2026년 7월 27일
    - 개발 완료 예정일: 미정
    - 목표 GPU 인프라: Colab vLLM ngrok (Qwen/Qwen2.5-7B-Instruct-AWQ)
    - 주요 검증 모듈:
      1. Agent A: 문서 검색 결과 기반 정형 데이터(JSON) 추출
      2. Agent B: 추출 수치 간 논리적 오류 및 계약 조건 위반 감지 (Severity: HIGH/MID/LOW)
      3. Agent C: 경영진 종합 분석 Markdown 보고서 생성
    - 핵심 요구사항: 엄격한 JSON 규격 준수, Hallucination 방지, Streamlit Web UI 연동
    """

    with open(sample_file_path, "w", encoding="utf-8") as f:
        f.write(sample_content.strip())

    print(f"📄 샘플 테스트 문서 생성 완료: {sample_file_path}\n")

    # 2. 파이프라인 인스턴스 초기화 및 콜백 정의
    pipeline = DocuAgentPipeline(persist_directory="./chroma_db_test")

    def print_status(status_msg: str, progress: float):
        print(f"[{int(progress * 100):3d}%] {status_msg}")

    # 3. 파이프라인 실행
    results = pipeline.run_pipeline(
        file_path=sample_file_path,
        query_hint="DocuAgent 개발 기간, GPU 인프라, Agent 구성 요소 및 요구사항",
        status_callback=print_status
    )

    print("\n" + "="*50)
    print("[Agent A: Extracted JSON Result]")
    print("="*50)
    print(results["agent_a_output"])

    print("\n" + "="*50)
    print("[Agent B: Validation Log Result]")
    print("="*50)
    print(results["agent_b_output"])

    print("\n" + "="*50)
    print("[Agent C: Generated Executive Markdown Report]")
    print("="*50)
    print(results["agent_c_output"])

    print("\n✅ DocuAgent End-to-End Integration Test Completed Successfully!")

if __name__ == "__main__":
    test_pipeline_execution()
