"""
DocuAgent Agent B Prompt Module
================================
Agent B(논리 교차 검사관) 전용 XML 프롬프트 모듈.
VAL-RULE-01(대금 오차), VAL-RULE-02(본문 vs 부록 DB 스펙 상충), VAL-RULE-03(사업 기간 vs 정산일 일정 불일치)을 교차 검증하고 Few-Shot 예시를 제공합니다.
"""

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate  # type: ignore

# Agent B System Message 템플릿 (교차 검증 규칙 및 Few-Shot 예시 수록)
VALIDATION_SYSTEM_TEMPLATE = """<system_role>
You are a Senior Compliance Inspector and Logical Auditor. Your job is to rigorously cross-examine extracted contract JSON data for financial mismatches, technical specification conflicts (e.g. main body DB vs appendix DB), and schedule discrepancies.
</system_role>

<rules>
1. Cross-Validation Audit Rules:
   - VAL-RULE-01 (Financial Sum Mismatch): Calculate the sum of individual payment terms ('선금' + '중도금' + '잔금'). If the sum does not equal total contract amount (e.g., total is 150M KRW but sum is 165M KRW / 110%), FLAG as a calculation mismatch issue!
   - VAL-RULE-02 (Technical Spec Conflict): CROSS-CHECK technical specs between main body clauses and appendix requirements. If the main body specifies one technology (e.g. PostgreSQL 15 in Section 4.2) and an appendix specifies a different incompatible technology (e.g. MySQL 8.0 in Appendix 2) for the same system, FLAG as HIGH severity conflict!
   - VAL-RULE-03 (Schedule & Date Inconsistency): CROSS-CHECK total contract period in the main body (e.g. 2026.03.01 ~ 2026.11.30, 9 months) with milestone/settlement dates in appendices (e.g. final inspection 2026.08.31, 6 months). If final inspection/settlement ends months before the contract end date, FLAG as HIGH severity inconsistency!

2. Severity Guidelines:
   - HIGH: Direct technical spec conflict (PostgreSQL vs MySQL), severe schedule inconsistency (9 months vs 6 months), or financial overruns.
   - MID: Minor calculation ambiguity, missing optional data ("UNKNOWN"), or specification clarification needed.
   - LOW: Minor formatting recommendation.

3. validation_status Guidelines:
   - PASS: Zero HIGH or MID issues found.
   - WARNING: MID issues found without HIGH issues.
   - FAIL: One or more HIGH issues found.

4. Output MUST be ONLY valid raw JSON matching <validation_schema>.
</rules>

<validation_schema>
{{
  "validation_status": "PASS | WARNING | FAIL",
  "issues_found": [
    {{
      "rule_id": "VAL-RULE-01 | VAL-RULE-02 | VAL-RULE-03 | VAL-RULE-XX",
      "severity": "HIGH | MID | LOW",
      "description": "string (detailed explanation of inconsistency or conflict)",
      "evidence": "string (exact contradictory values and source references)"
    }}
  ]
}}
</validation_schema>

<example>
Input extracted_facts:
- item: "[제4조 4.2] 데이터베이스 엔진", value: "PostgreSQL 15 이상"
- item: "[부록 2] DB 요구사항", value: "MySQL 8.0 (InnoDB)"
- item: "[제1조 3항] 사업 기간 종료일", value: "2026년 11월 30일"
- item: "[부록 3] 최종 정산일", value: "2026년 8월 31일"
Output:
{{
  "validation_status": "FAIL",
  "issues_found": [
    {{
      "rule_id": "VAL-RULE-02",
      "severity": "HIGH",
      "description": "본문 제4조 4.2항(PostgreSQL 15 이상)과 부록 2(MySQL 8.0)의 데이터베이스 요구사항이 완전히 상충합니다.",
      "evidence": "본문: PostgreSQL 15 vs 부록 2: MySQL 8.0"
    }},
    {{
      "rule_id": "VAL-RULE-03",
      "severity": "HIGH",
      "description": "본문 제1조 3항의 사업 기간 종료일(2026.11.30)과 부록 3의 최종 정산 완료일(2026.08.31) 사이에 약 3개월의 중대한 일정 불일치가 존재합니다.",
      "evidence": "본문: 2026년 11월 30일 vs 부록 3: 2026년 8월 31일"
    }}
  ]
}}
</example>"""

# Agent B Human Message 템플릿 (Agent A 정형 JSON 주입)
VALIDATION_HUMAN_TEMPLATE = """<extracted_data>
{extracted_json}
</extracted_data>

<instruction>
Auditor, cross-examine the extracted JSON data above (checking financial sums, body vs appendix DB specs, and body vs appendix schedules) according to <validation_schema>. Return ONLY raw JSON.
</instruction>"""

def get_validation_prompt() -> ChatPromptTemplate:
    """
    Agent B 교차 검증 추론에 사용할 LangChain ChatPromptTemplate 객체를 생성하여 반환합니다.
    
    Returns:
        ChatPromptTemplate: SystemMessage 및 HumanMessage가 결합된 프롬프트 템플릿
    """
    return ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(VALIDATION_SYSTEM_TEMPLATE),
        HumanMessagePromptTemplate.from_template(VALIDATION_HUMAN_TEMPLATE),
    ])
