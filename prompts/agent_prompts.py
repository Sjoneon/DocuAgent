"""
DocuAgent Prompt Wrapper (Legacy Compatibility)
모듈 분리된 agent_a_prompt, agent_b_prompt, agent_c_prompt 재내보내기
"""

from .agent_a_prompt import get_extraction_prompt
from .agent_b_prompt import get_validation_prompt
from .agent_c_prompt import get_report_prompt

__all__ = [
    "get_extraction_prompt",
    "get_validation_prompt",
    "get_report_prompt",
]
