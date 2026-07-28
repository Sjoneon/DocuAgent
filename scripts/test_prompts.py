"""
DocuAgent Prompt Formatting Test Script
========================================
Agent A, B, C 프롬프트 템플릿의 문자열 인스턴스화 및 변수 바인딩 포맷팅을 검증하는 단체 테스트 스크립트.
"""

import os
import sys

# 프로젝트 루트 경로 추가 (프롬프트 모듈 임포트 가능하도록 설정)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 윈도우 콘솔 표준 출력 UTF-8 설정
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from prompts.agent_prompts import (
    get_extraction_prompt,
    get_validation_prompt,
    get_report_prompt,
)

def test_prompt_formatting():
    """
    각 Agent별 프롬프트 템플릿의 문자열 바인딩 및 XML 구문 인스턴스화를 테스트하는 함수.
    """
    print("==================================================")
    print("[1] Agent A (Extraction) Prompt Formatting Test")
    print("==================================================")
    sample_doc = """
    [테스트용 샘플 문서: DocuAgent 시스템 구성안]
    - 개발 시작일: 2026년 7월 27일
    - 개발 종료일: 미정
    - 시스템 목표: RAG 및 Multi-Agent 기반 자동 문서 검증 및 보고서 생성
    - 백엔드 모델: Qwen/Qwen2.5-7B-Instruct-AWQ (vLLM 서버 연동)
    - 주요 모듈: Agent A (정보 추출), Agent B (논리 검증), Agent C (보고서 생성)
    - 입력 문서 포맷: PDF, TXT
    """
    ext_prompt = get_extraction_prompt()
    formatted_ext = ext_prompt.format(document_context=sample_doc)
    print(formatted_ext)
    print("\n" + "="*50 + "\n")

    print("==================================================")
    print("[2] Agent B (Validation) Prompt Formatting Test")
    print("==================================================")
    sample_ext_json = """{
      "document_title": "DocuAgent 시스템 구성안",
      "extracted_facts": [
        {"category": "Schedule", "item": "개발 시작일", "value": "2026년 7월 27일", "source_chunk_id": "chunk_0"},
        {"category": "Schedule", "item": "개발 종료일", "value": "미정", "source_chunk_id": "chunk_0"},
        {"category": "System", "item": "시스템 목표", "value": "RAG 및 Multi-Agent 기반 자동 문서 검증", "source_chunk_id": "chunk_0"},
        {"category": "Model", "item": "백엔드 모델", "value": "Qwen/Qwen2.5-7B-Instruct-AWQ", "source_chunk_id": "chunk_0"}
      ]
    }"""
    val_prompt = get_validation_prompt()
    formatted_val = val_prompt.format(extracted_json=sample_ext_json)
    print(formatted_val)
    print("\n" + "="*50 + "\n")

    print("==================================================")
    print("[3] Agent C (Report) Prompt Formatting Test")
    print("==================================================")
    sample_val_json = """{
      "validation_status": "WARNING",
      "issues_found": [
        {
          "rule_id": "VAL-RULE-02",
          "severity": "MID",
          "description": "손해배상 조항 정보가 누락되어 있습니다 (UNKNOWN).",
          "evidence": "category: Legal, item: 손해배상 조항"
        }
      ]
    }"""
    rep_prompt = get_report_prompt()
    formatted_rep = rep_prompt.format(
        extracted_json=sample_ext_json,
        validation_json=sample_val_json
    )
    print(formatted_rep)
    print("\n" + "="*50 + "\n")
    print("✅ All Prompt Templates Formatted Successfully!")

if __name__ == "__main__":
    test_prompt_formatting()
