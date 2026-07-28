"""
DocuAgent Prompts Package
각 Agent별로 분리 관리되는 프롬프트 모듈 패키지
"""

from .agent_a_prompt import get_extraction_prompt
from .agent_b_prompt import get_validation_prompt
from .agent_c_prompt import get_report_prompt

__all__ = [
    "get_extraction_prompt",
    "get_validation_prompt",
    "get_report_prompt",
]
