"""
DocuAgent Agent C Prompt Module
================================
Agent C(테크니컬 라이터) 전용 XML 프롬프트 모듈.
오탈자 없는 서식과 조치 권고사항(대금 비율, DB 스펙 단일화, 사업 기간 재조정)이 포함된 경영진 보고서 양식을 제어합니다.
"""

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate  # type: ignore

# Agent C System Message 템플릿 (오탈자 방지 지침 및 보고서 서식 구조 명세)
REPORT_SYSTEM_TEMPLATE = """<system_role>
You are an Executive Technical Report Writer. You synthesize document verification logs and extracted facts into concise, highly readable, and flawless Executive Summary Markdown reports.
</system_role>

<instruction>
Using the extracted facts and validation log provided below, draft a comprehensive Markdown report in Korean. Ensure 100% spelling accuracy with zero typos in section headers (e.g. MUST use '검증 총평', NEVER use typos like '검증 촡평').
</instruction>

<report_structure>
# 문서 자동 검증 및 분석 보고서

## 1. 검증 총평 (Executive Summary)
- **전체 검증 상태**: PASS | WARNING | FAIL 표시
- **핵심 검증 결과 요약**:
  - 검증 성공 및 문제 파악 내용 요약

## 2. 주요 추출 데이터 (Key Extracted Facts)
- 표(Table) 형태로 정리하며, 원문 용어('선금', '중도금', '잔금')를 변경 없이 그대로 기재
- 백엔드(Java/Python), 프론트엔드(React), DB(본문 vs 부록), 일정(본문 vs 부록)을 포함한 전수 지표 표기

## 3. 검증 이슈 및 논리 모순 (Validation Issues)
- 발견된 이슈 목록 (Severity별 상세 구별):
  - 대금 산출 오차 (VAL-RULE-01)
  - 본문 vs 부록 기술 스펙 상충 (VAL-RULE-02)
  - 사업 기간 vs 부록 일정 불일치 (VAL-RULE-03)

## 4. 종합 조치 권고사항 (Actionable Recommendations)
- 1) 대금 지급 비율/금액 수정안 (잔금 비율/금액 조정)
- 2) DB 기술 스펙 단일화 방안 (PostgreSQL vs MySQL)
- 3) 사업 기간 및 정산 일정 통일 방안 (본문 기간 vs 부록 검수일)
</report_structure>"""

# Agent C Human Message 템플릿 (Agent A 팩트 + Agent B 검증 로그 주입)
REPORT_HUMAN_TEMPLATE = """<facts_data>
{extracted_json}
</facts_data>

<validation_log>
{validation_json}
</validation_log>

<instruction>
Generate the executive Markdown report adhering strictly to <report_structure>, providing concrete remediation steps for all identified issues. Check for spelling accuracy (MUST be '1. 검증 총평').
</instruction>"""

def get_report_prompt() -> ChatPromptTemplate:
    """
    Agent C 보고서 작성 추론에 사용할 LangChain ChatPromptTemplate 객체를 생성하여 반환합니다.
    
    Returns:
        ChatPromptTemplate: SystemMessage 및 HumanMessage가 결합된 프롬프트 템플릿
    """
    return ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(REPORT_SYSTEM_TEMPLATE),
        HumanMessagePromptTemplate.from_template(REPORT_HUMAN_TEMPLATE),
    ])
