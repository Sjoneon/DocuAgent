"""
DocuAgent Agent A: Data Extraction Agent
===========================================
문서 RAG 문맥으로부터 정형 지표, 전수 기술 스펙(백엔드/프론트엔드/DB) 및 팩트 데이터를 추출하는 모듈.
LLM 응답이 JSON Object({}) 또는 JSON List([]) 형태인 경우 모두 유연하게 처리하는 안전장치가 내장되어 있습니다.
"""

import json
import re
from typing import Dict, Any
from prompts.agent_a_prompt import get_extraction_prompt
from .llm_client import get_llm_client

class AgentAExtraction:
    """
    Agent A (구조화 데이터 추출가) 비즈니스 로직 클래스.
    """
    def __init__(self, temperature: float = 0.1):
        """
        AgentAExtraction 초기화 메서드.
        
        Args:
            temperature (float): 추론 온도로 정밀한 데이터 추출을 위해 낮은 온도(0.1) 적용
        """
        self.prompt = get_extraction_prompt()
        self.llm = get_llm_client(temperature=temperature)

    def _clean_json_response(self, text: Any) -> str:
        """
        LLM 응답 텍스트에서 마크다운 코드블록(```json ... ```) 및 부수적인 인사말을 정제하여 순수 JSON 문자열만 추출합니다.
        JSON Object({})와 JSON List([]) 형식을 모두 유연하게 지원합니다.
        
        Args:
            text (Any): LLM 추론 반환 결과 (문자열 또는 리스트 등)
            
        Returns:
            str: 정제된 순수 JSON 문자열
        """
        text_str = str(text) if not isinstance(text, str) else text
        
        # 1. 마크다운 코드블록 정규식 탐색
        match = re.search(r"```(?:json)?\s*([\[\{].*?[\]\}])\s*```", text_str, re.DOTALL)
        if match:
            return match.group(1).strip()
        
        # 2. 코드블록이 없을 경우 첫 번째 시작 괄호({ 또는 [)부터 마지막 닫는 괄호(} 또는 ])까지 슬라이싱
        dict_start = text_str.find('{')
        list_start = text_str.find('[')
        
        if dict_start != -1 and (list_start == -1 or dict_start < list_start):
            end_idx = text_str.rfind('}')
            if end_idx > dict_start:
                return text_str[dict_start:end_idx + 1].strip()
        elif list_start != -1:
            end_idx = text_str.rfind(']')
            if end_idx > list_start:
                return text_str[list_start:end_idx + 1].strip()
                
        return text_str.strip()

    def run(self, document_context: str) -> Dict[str, Any]:
        """
        입력받은 문서 RAG 문맥(document_context)을 바탕으로 정형 팩트 및 전수 기술 스펙 데이터를 추출합니다.
        
        Args:
            document_context (str): RAG 검색을 통해 수집된 문서 청크 텍스트
            
        Returns:
            Dict[str, Any]: {
                "document_title": 문서 제목,
                "extracted_facts": [
                    {"category": 카테고리, "item": 항목명, "value": 값, "source_chunk_id": 출처}
                ]
            } 형태의 딕셔너리
        """
        # LangChain 체인 구성 (프롬프트 | LLM)
        chain = self.prompt | self.llm
        raw_response = chain.invoke({"document_context": document_context})
        
        # 응답 타입 안전성 확보
        raw_content = raw_response.content if hasattr(raw_response, 'content') else raw_response
        content: str = str(raw_content) if not isinstance(raw_content, str) else raw_content
        
        cleaned = self._clean_json_response(content)
        try:
            parsed = json.loads(cleaned)
            # LLM이 JSON List([]) 형태로 바로 응답했을 경우 스키마 딕셔너리({})로 자동 랩핑
            if isinstance(parsed, list):
                return {
                    "document_title": "문서 분석 결과",
                    "extracted_facts": parsed
                }
            return parsed
        except Exception as e:
            # 예외 발생 시 파싱 에러를 포함한 Fallback 딕셔너리 반환
            return {
                "document_title": "문서 분석 완료 (JSON 파싱 예외 복구)",
                "extracted_facts": [],
                "parse_error": str(e),
                "raw_response": content
            }
