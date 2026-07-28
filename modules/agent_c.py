"""
DocuAgent Agent C: Executive Technical Report Agent
===================================================
Agent A의 팩트 데이터와 Agent B의 검증 로그를 수신하여 최종 경영진 보고용 Markdown 보고서를 생성하는 모듈.
'검증 총평' 등의 헤더에 오탈자가 발생하지 않도록 자동 교정 핫픽스가 내장되어 있습니다.
"""

import json
from typing import Dict, Any
from prompts.agent_c_prompt import get_report_prompt
from .llm_client import get_llm_client

class AgentCReport:
    """
    Agent C (테크니컬 라이터) 비즈니스 로직 클래스.
    """
    def __init__(self, temperature: float = 0.3):
        """
        AgentCReport 초기화 메서드.
        
        Args:
            temperature (float): 정형 검증 결과에 보고서용 자연어 표현을 결합하기 위해 적정 온도(0.3) 적용
        """
        self.prompt = get_report_prompt()
        self.llm = get_llm_client(temperature=temperature)

    def run(self, extracted_json: Dict[str, Any], validation_json: Dict[str, Any]) -> str:
        """
        Agent A의 팩트 데이터와 Agent B의 검증 로그를 조합하여 Markdown 형식 보고서를 생성합니다.
        
        Args:
            extracted_json (Dict[str, Any]): Agent A의 팩트 추출 결과
            validation_json (Dict[str, Any]): Agent B의 논리/교차 검증 로그
            
        Returns:
            str: 렌더링 준비가 완료된 Markdown 문자열 보고서
        """
        ext_str = json.dumps(extracted_json, ensure_ascii=False, indent=2)
        val_str = json.dumps(validation_json, ensure_ascii=False, indent=2)
        
        chain = self.prompt | self.llm
        raw_response = chain.invoke({
            "extracted_json": ext_str,
            "validation_json": val_str
        })
        
        raw_content = raw_response.content if hasattr(raw_response, 'content') else raw_response
        content: str = str(raw_content) if not isinstance(raw_content, str) else raw_content
        
        # 헤더 오탈자('검증 촡평' 등) 안전 교정 적용
        fixed_content = content.replace("1. 검증 촡평", "1. 검증 총평").strip()
        return fixed_content
