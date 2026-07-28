"""
DocuAgent Contract Validation Test Script
==========================================
DB 기술 스펙 상충(PostgreSQL vs MySQL), 사업 기간 vs 정산일 불일치(11.30 vs 08.31), 대금 오차(1.5억 vs 1.65억) 및 전수 기술 스펙(Java/Spring/React) 교차 검증을 자동 수행하는 통합 스크립트.
"""

import os
import sys

# 프로젝트 루트 경로 추가 (백엔드 및 프롬프트 모듈 임포트 가능하도록 설정)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 윈도우 콘솔 표준 출력 UTF-8 설정
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from modules.pipeline import DocuAgentPipeline

def test_contract_cross_validation():
    """
    사용자 피드백 결함 사례(DB 상충, 일정 모순, 대금 오차, 전수 기술스펙 추출, 원문 용어 보존)를 검증하는 메인 테스트 함수.
    """
    print("==================================================")
    print("DocuAgent 고도화 계약서 교차 검증 및 전수 지표 추출 테스트")
    print("==================================================")

    # 1. 검증 대상 종합 계약서 전문 생성 (임시 테스트 파일)
    contract_file_path = os.path.join(os.path.dirname(__file__), "test_contract.txt")
    contract_content = """
    [DocuAgent 차세대 시스템 구축용역 표준 계약서]

    제1조 (목적 및 사업 기간)
    1. 본 계약은 차세대 시스템 구축 사업을 대상으로 한다.
    2. 총 계약 금액: 금 150,000,000 원 (일억오천만원, VAT 포함)
    3. 사업 기간: 2026년 3월 1일 ~ 2026년 11월 30일 (총 9개월)

    제2조 (대금 지급 조건)
    1. 선금: 계약 체결 후 14일 이내 금 45,000,000 원 (30%) 지급
    2. 중도금: 중간 점검 완료 후 금 60,000,000 원 (40%) 지급
    3. 잔금: 최종 검수 완료 후 금 60,000,000 원 (40%) 지급

    제4조 (기술 스펙 및 시스템 개발 환경)
    4.1 백엔드 기술 스펙: Java 21 및 Spring Boot 3.x 프레임워크를 표준으로 사용한다.
    4.2 프론트엔드 기술 스펙: React 19 버전을 기반으로 모듈형 UI를 구현한다.
    4.3 데이터베이스 엔진: PostgreSQL 15 이상 버전을 기본 DB 인프라로 구성한다.

    [부록 2: 과업지시서 및 시스템 상세 요구사항]
    - DB 요구사항: 본 개발 시스템은 MySQL 8.0 기반(InnoDB 엔진) 구성을 필수 조건을 만족해야 함.

    [부록 3: 프로젝트 상세 일정표]
    - 최종 검수 및 정산 완료일: 2026년 8월 31일 (프로젝트 최종 완료 및 정산 처리)
    """

    with open(contract_file_path, "w", encoding="utf-8") as f:
        f.write(contract_content.strip())

    print(f"📄 검증 대상 계약서 전문 생성 완료: {contract_file_path}\n")

    # 2. 파이프라인 인스턴스 초기화 및 콜백 함수 정의
    pipeline = DocuAgentPipeline(persist_directory="./chroma_db_contract_test")

    def print_status(msg: str, progress: float):
        """CLI 콘솔 출력용 상태 콜백"""
        print(f"[{int(progress * 100):3d}%] {msg}")

    # 3. 통합 파이프라인 구동
    results = pipeline.run_pipeline(
        file_path=contract_file_path,
        query_hint="총 계약 금액, 선금, 중도금, 잔금, 백엔드 Java 21 Spring Boot 3.x, 프론트엔드 React 19, 데이터베이스 PostgreSQL 15 및 MySQL 8.0, 사업 기간 및 부록 정산 완료일",
        status_callback=print_status
    )

    print("\n" + "="*50)
    print("[1] Agent A: Extracted Facts (전수 기술스펙 & 원문 용어: 선금/중도금/잔금)")
    print("="*50)
    print(results["agent_a_output"])

    print("\n" + "="*50)
    print("[2] Agent B: Validation Log (VAL-RULE-01, 02, 03 전수 교차 검증)")
    print("="*50)
    print(results["agent_b_output"])

    print("\n" + "="*50)
    print("[3] Agent C: Executive Markdown Report (오탈자 '총평' 검증)")
    print("="*50)
    print(results["agent_c_output"])

    print("\n✅ Contract Advanced Cross-Validation Test Execution Finished!")

if __name__ == "__main__":
    test_contract_cross_validation()
