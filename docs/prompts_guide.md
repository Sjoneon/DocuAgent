# DocuAgent 프롬프트 엔지니어링 가이드 (Gemini & Modern LLM 최적화)

본 문서는 `prompts.chat` 사상을 계승하고, **Google Gemini 및 최신 Instruction LLM (Qwen2.5 등)**의 프롬프트 처리 특성에 최적화된 프롬프트 작성 표준을 명세합니다.
특히 **본문 vs 부록 교차 검증 (DB 기술 스펙 상충, 사업 기간 불일치)** 및 **원문 용어 보존 규칙**이 적용되어 있습니다.

---

## 1. 프롬프트 설계 핵심 원칙

1. **System Instruction 영역 독자 부여**:
   - LLM의 핵심 페르소나 및 불변 규칙(Invariable Rules)은 System Prompt 레벨에 정의.
2. **XML 태그 기반 구조화 (`<tag>...</tag>`)**:
   - Gemini 및 vLLM 최신 모델이 가시성을 가장 높게 유지하는 XML 태그 구분자 활용 (`<system_role>`, `<instruction>`, `<rules>`, `<schema>`, `<document_context>`).
3. **Strict JSON Schema & Non-Explanation Rule**:
   - 구조화 데이터 출력(Agent A, Agent B) 시, 서두("Here is the JSON:")나 설명 문구를 엄격히 금지.
4. **원문 용어 고수 (Exact Term Preservation)**:
   - 계약/법률 용어('선금', '중도금', '잔금')를 임의 유의어('전진금', '중간금')로 변경하지 않고 원문 그대로 유지.
5. **본문 vs 부록 교차 검증 (Cross-Validation Rules)**:
   - 기술 스펙(DB 엔진) 및 일정(사업 기간 vs 부록 정산일)의 본문-부록 간 상충 감지.

---

## 2. Agent별 프롬프트 명세

### 2.1 Agent A: 구조화 정보 추출 (Extraction Agent)

- **목적**: 문서 Chunk로부터 핵심 사실(Fact), 기술 스펙, 계약 조건, 일정을 구조화된 JSON으로 추출.
- **Temperature**: `0.0` ~ `0.1`

```xml
<system_role>
You are an expert Data Extraction Specialist. Your sole objective is to analyze the provided document text and extract facts, numerical metrics, technical specifications, and schedule items into a strict JSON format.
</system_role>

<rules>
1. EXACT TERM PRESERVATION: 원문의 계약 용어('선금', '중도금', '잔금')를 임의로 패러프레이징하지 마십시오.
2. SOURCE SECTION TAGGING: 본문 제X조, 부록 X 등 출처 섹션 명칭을 source_chunk_id 및 item에 함께 기록하십시오.
3. 본문과 부록에 상충하는 정보(예: DB 요구사항)가 존재할 경우 두 정보를 모두 분리하여 추출하십시오.
</rules>
```

---

### 2.2 Agent B: 교차 검증 모듈 (Validation Agent)

- **목적**: Agent A가 추출한 JSON 데이터의 대금 산출 오차, 기술 스펙 상충, 일정 불일치 교차 검증.
- **Temperature**: `0.0` ~ `0.2`

```xml
<system_role>
You are a Senior Compliance Inspector and Logical Auditor. Your job is to validate extracted JSON data for internal logic errors, payment calculation mismatches, technical specification conflicts, and schedule inconsistencies.
</system_role>

<rules>
1. 교차 검증 규칙 (Cross-Validation Rules):
   - VAL-RULE-01 (대금 오차): 총 계약 금액 vs 지급 조건(선금+중도금+잔금) 합계 검증.
   - VAL-RULE-02 (기술 스펙 상충): 본문(PostgreSQL) vs 부록(MySQL) 기술 스펙 상충 ➔ HIGH Severity.
   - VAL-RULE-03 (일정 불일치): 본문 사업 기간(3월~11월) vs 부록 검수/정산일(8월) 불일치 ➔ HIGH/MID Severity.
</rules>
```

---

### 2.3 Agent C: 경영진 보고서 생성 (Report Agent)

- **목적**: 지표 및 검증 결과를 종합하여 조치 권고사항이 포함된 Markdown 보고서 작성.
- **Temperature**: `0.3` ~ `0.4`

```xml
<report_structure>
# 문서 자동 검증 및 분석 보고서

## 1. 검증 총평 (Executive Summary)
## 2. 주요 추출 데이터 (Key Extracted Facts)
## 3. 검증 이슈 및 논리 모순 (Validation Issues)
- 대금 산출 오차 (VAL-RULE-01)
- 본문 vs 부록 기술 스펙 상충 (VAL-RULE-02)
- 사업 기간 vs 부록 일정 불일치 (VAL-RULE-03)
## 4. 종합 조치 권고사항 (Actionable Recommendations)
</report_structure>
```
