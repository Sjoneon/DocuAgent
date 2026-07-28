"""
DocuAgent Agent B: Validation & Audit Agent
============================================
Agent A가 추출한 JSON 정형 데이터를 검증하는 모듈.
VAL-RULE-01(대금 오차), VAL-RULE-02(본문 vs 부록 DB 스펙 상충), VAL-RULE-03(사업 기간 vs 정산일 일정 불일치) 교차 검증을 전담합니다.
"""

import json
import re
from typing import Dict, Any
from prompts.agent_b_prompt import get_validation_prompt
from .llm_client import get_llm_client

class AgentBValidation:
    """
    Agent B (논리 교차 검사관) 비즈니스 로직 클래스.
    """
    def __init__(self, temperature: float = 0.1):
        """
        AgentBValidation 초기화 메서드.
        
        Args:
            temperature (float): 일관성 높은 논리 감사 판단을 위해 낮은 온도(0.1) 적용
        """
        self.prompt = get_validation_prompt()
        self.llm = get_llm_client(temperature=temperature)

    def _clean_json_response(self, text: Any) -> str:
        """
        LLM 응답 텍스트에서 마크다운 코드블록을 제거하여 순수 JSON 문자열로 정제합니다.
        
        Args:
            text (Any): LLM 추론 반환 결과
            
        Returns:
            str: 정제된 순수 JSON 문자열
        """
        text_str = str(text) if not isinstance(text, str) else text
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text_str, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        start_idx = text_str.find('{')
        end_idx = text_str.rfind('}')
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            return text_str[start_idx:end_idx + 1].strip()
        return text_str.strip()

    def run(self, extracted_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent A의 추출 결과(extracted_json)를 전달받아 규칙 기반 교차 모순 검증을 수행합니다.
        
        Args:
            extracted_json (Dict[str, Any]): Agent A가 생성한 정형 지표 딕셔너리
            
        Returns:
            Dict[str, Any]: {
                "validation_status": "PASS | WARNING | FAIL",
                "issues_found": [
                    {"rule_id": 규칙ID, "severity": 심각도, "description": 설명, "evidence": 증거}
                ]
            } 형태의 검증 로그 딕셔너리
        """
        # 입력 JSON을 보기 좋은 문자열로 직렬화
        json_str = json.dumps(extracted_json, ensure_ascii=False, indent=2)
        chain = self.prompt | self.llm
        raw_response = chain.invoke({"extracted_json": json_str})
        
        raw_content = raw_response.content if hasattr(raw_response, 'content') else raw_response
        content: str = str(raw_content) if not isinstance(raw_content, str) else raw_content
        
        cleaned = self._clean_json_response(content)
        try:
            parsed_json = json.loads(cleaned)
            return parsed_json
        except Exception as e:
            # 예외 발생 시 안전 Fallback 응답 구조 반환
            return {
                "validation_status": "WARNING",
                "issues_found": [
                    {
                        "rule_id": "VAL-FALLBACK-01",
                        "severity": "MID",
                        "description": f"검증 로그 JSON 파싱 예외 발생: {str(e)}",
                        "evidence": content[:200]
                    }
                ]
            }
