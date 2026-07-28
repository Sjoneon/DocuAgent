"""
DocuAgent vLLM Client Module
============================
Colab ngrok vLLM 엔드포인트 연동 ChatOpenAI 인스턴스 생성 모듈.
vLLM 서빙 모델(max_model_len=4096)의 컨텍스트 한도를 초과하지 않도록 토큰 수와 추론 온도를 조절합니다.
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI  # type: ignore

# 환경 변수 로드 (.env 파일 참조)
load_dotenv()

# 환경 변수 기본값 정의 (ngrok vLLM 서버 API 기본값)
VLLM_API_BASE = os.getenv("VLLM_API_BASE", "https://bobbed-friend-jacket.ngrok-free.dev/v1")
VLLM_API_KEY = os.getenv("VLLM_API_KEY", "EMPTY")
VLLM_MODEL = os.getenv("VLLM_MODEL", "Qwen/Qwen2.5-7B-Instruct-AWQ")

def get_llm_client(temperature: float = 0.1, max_tokens: int = 1024) -> ChatOpenAI:
    """
    Colab ngrok vLLM 서버에 요청을 전달하는 LangChain ChatOpenAI 객체를 생성하여 반환합니다.
    
    [주요 파라미터 설명]
    - temperature: 추론의 일관성을 결정합니다.
      * 0.0 ~ 0.2 (low): Agent A(팩트 추출), Agent B(논리 검증) 등 엄격한 정형 응답에 적용
      * 0.3 ~ 0.5 (mid): Agent C(경영진 보고서 생성) 등 문장 구성력이 필요한 영역에 적용
    - max_tokens: vLLM 서빙 모델(max_model_len=4096)의 토큰 오버플로우(400 BadRequestError) 방지를 위해 기본값 1024 설정.
    
    Args:
        temperature (float): 추론 일관성 조절 파라미터 (기본 0.1)
        max_tokens (int): 최대 생성 토큰 수 (기본 1024)
        
    Returns:
        ChatOpenAI: vLLM 서버와 통신하는 LangChain LLM 객체
    """
    return ChatOpenAI(
        model=VLLM_MODEL,
        openai_api_base=VLLM_API_BASE,
        openai_api_key=VLLM_API_KEY,
        temperature=temperature,
        max_tokens=max_tokens,
    )
