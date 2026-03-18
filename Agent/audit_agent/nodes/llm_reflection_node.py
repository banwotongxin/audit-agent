"""
LLM增强的Self-Reflection反思节点

使用LLM进行更深层次的反思和合理性检查。
"""

from typing import Dict, Any
from ..state import AuditState
from ..llm_provider import LLMManager


def llm_reflection_node(state: AuditState) -> dict:
    """
    LLM增强的自我反思节点
    
    使用LLM进行更深层次的反思和合理性检查
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    validation_result = state['validation_result']
    thinking_process = state['thinking_process']
    current_rule = state['current_rule']
    
    # 获取LLM提供者
    llm = LLMManager().get_provider()
    
    system_prompt = """你是一个商户信息审核的质量控制专家。
请对审核过程进行反思，检查：
1. 验证过程是否完整？
2. 是否有遗漏的检查点？
3. 结论是否合理？
4. 是否存在潜在的误判风险？

请简洁地回答，不要超过100字。"""
    
    # 提取最近的思考过程
    recent_thinking = '; '.join(thinking_process[-3:]) if thinking_process else '无'
    
    prompt = f"""
字段: {current_field}
验证结果: {'通过' if validation_result.get('valid') else '未通过'}
错误信息: {validation_result.get('error_message', '无')}
LLM判断: {validation_result.get('llm_judgment', '无')}
最近思考: {recent_thinking}

请对审核过程进行反思。
"""
    
    reflection = llm.invoke(prompt, system_prompt)
    
    # 构建反思内容
    reflection_content = f"""Self-Reflection: 自我反思 (LLM增强)
- 字段: {current_field}
- 规则ID: {current_rule.get('rule_id', 'unknown') if current_rule else '无'}
- 验证结果: {'通过' if validation_result.get('valid') else '未通过'}
- LLM反思: {reflection}
"""
    
    # 如果有警告，添加警告分析
    if validation_result and validation_result.get('warnings'):
        warnings = validation_result['warnings']
        reflection_content += f"""
- 警告项: {len(warnings)}项
- 警告内容: {warnings}
- 建议: 需要补充材料或提供证明
"""
    
    print(reflection_content)
    
    return {
        'reflections': state['reflections'] + [reflection_content.strip()]
    }
