"""
LLM增强的Thinking思考节点

使用LLM增强思考节点的推理能力，提供更智能的审核分析。
"""

from typing import Dict, Any
from ..state import AuditState
from ..llm_provider import LLMManager


def llm_thinking_node_1(state: AuditState) -> dict:
    """
    LLM增强的思考节点1：分析审核需求
    
    使用LLM分析字段验证的复杂性和策略
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    current_value = state['current_field_value']
    
    # 获取LLM提供者
    llm = LLMManager().get_provider()
    
    # 构建提示词
    system_prompt = """你是一个专业的商户信息审核专家。
你的任务是分析审核字段，制定验证策略。
请根据字段名和字段值，判断：
1. 该字段的重要性和复杂度
2. 需要应用的验证策略
3. 潜在的风险点

请简洁地回答，不要超过100字。"""
    
    prompt = f"""
字段名称: {current_field}
字段值: {current_value}

请分析该字段并制定验证策略。
"""
    
    # 调用LLM
    analysis = llm.invoke(prompt, system_prompt)
    
    # 解析LLM输出
    thinking = f"Thinking 1: 分析审核需求 (LLM增强)\n- 字段: {current_field}\n- 值: {current_value}\n- LLM分析: {analysis}"
    
    print(thinking)
    
    return {
        'thinking_process': state['thinking_process'] + [thinking]
    }


def llm_thinking_node_2(state: AuditState) -> dict:
    """
    LLM增强的思考节点2：执行验证
    
    使用LLM辅助复杂验证
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    current_value = state['current_field_value']
    current_rule = state['current_rule']
    validation_result = state['validation_result']
    
    # 如果规则验证通过，不需要LLM二次判断
    if validation_result and validation_result.get('valid'):
        thinking = f"""
Thinking 2: 执行验证
- 规则验证已通过，无需LLM二次判断
- 规则ID: {current_rule.get('rule_id', 'unknown')}
- 验证结果: 通过
"""
        print(thinking)
        return {
            'thinking_process': state['thinking_process'] + [thinking.strip()]
        }
    
    # 规则验证未通过，使用LLM判断是否为误判
    llm = LLMManager().get_provider()
    
    system_prompt = """你是一个商户信息审核专家。
现有规则验证未通过，请判断这是否为误判或特殊情况。
考虑：
1. 是否存在合理的特殊情况？
2. 字段值是否有其他合理的解释？
3. 是否需要补充材料？

请简洁地回答，给出你的判断和建议。"""
    
    prompt = f"""
字段: {current_field}
值: {current_value}
规则: {current_rule.get('rule_id', 'unknown')}
验证结果: 未通过 - {validation_result.get('error_message', '未知错误')}

请判断这是否为误判或特殊情况。
"""
    
    llm_judgment = llm.invoke(prompt, system_prompt)
    
    thinking = f"""Thinking 2: 执行验证 (LLM增强)
- 规则验证未通过
- 规则ID: {current_rule.get('rule_id', 'unknown')}
- LLM二次判断: {llm_judgment}
"""
    
    print(thinking)
    
    # 更新验证结果，添加LLM判断
    updated_validation = {
        **validation_result,
        'llm_judgment': llm_judgment
    }
    
    return {
        'thinking_process': state['thinking_process'] + [thinking.strip()],
        'validation_result': updated_validation
    }


def llm_thinking_node_3(state: AuditState) -> dict:
    """
    LLM增强的思考节点3：得出结论
    
    使用LLM生成更自然的审核结论
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    validation_result = state['validation_result']
    
    # 如果验证结果没有LLM判断，使用规则判断
    if not validation_result.get('llm_judgment'):
        # 规则判断
        if validation_result['valid']:
            if validation_result.get('warnings'):
                status = "需补充材料"
                confidence = 0.90
            else:
                status = "通过"
                confidence = 0.95
        else:
            status = "不通过"
            confidence = 0.95
        
        thinking = f"""Thinking 3: 得出结论
- 审核过程完整可靠
- 审核结果: {status}
- 置信度: {confidence}
"""
        print(thinking)
        return {
            'thinking_process': state['thinking_process'] + [thinking.strip()]
        }
    
    # 有LLM判断，让LLM生成结论
    llm = LLMManager().get_provider()
    
    system_prompt = """你是一个商户信息审核专家。
请根据验证结果生成简洁、专业的审核结论。
结论应该：
1. 清晰说明通过/不通过/需补充材料的原因
2. 提供友好的改进建议（如果不通过）
3. 指出需要补充的材料（如果需要）

请简洁地回答，直接给出结论。"""
    
    prompt = f"""
字段: {current_field}
验证结果: {'通过' if validation_result.get('valid') else '未通过'}
错误信息: {validation_result.get('error_message', '无')}
LLM判断: {validation_result.get('llm_judgment', '无')}

请生成审核结论。
"""
    
    conclusion = llm.invoke(prompt, system_prompt)
    
    thinking = f"""Thinking 3: 得出结论 (LLM增强)
- 字段: {current_field}
- LLM结论: {conclusion}
"""
    
    print(thinking)
    
    # 更新验证结果
    updated_validation = {
        **validation_result,
        'llm_conclusion': conclusion
    }
    
    return {
        'thinking_process': state['thinking_process'] + [thinking.strip()],
        'validation_result': updated_validation
    }
