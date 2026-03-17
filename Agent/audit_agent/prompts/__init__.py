"""
Prompts提示词模板模块
"""

from .cot_template import COT_TEMPLATE
from .thinking_reflection_template import THINKING_REFLECTION_TEMPLATE
from .few_shot_examples import FEW_SHOT_EXAMPLES

__all__ = [
    "COT_TEMPLATE",
    "THINKING_REFLECTION_TEMPLATE",
    "FEW_SHOT_EXAMPLES"
]
