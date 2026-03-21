"""
Thinking 思考节点集合
"""

from ..state import AuditState


def thinking_node_1(state: AuditState) -> dict:
    """
    Thinking 1: 分析审核需求
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    current_field_value = state['current_field_value']
    
    thinking = f"""
Thinking 1: 分析审核需求
- 需要审核字段[{current_field}],值是{current_field_value}
- 开始查询审核规则...
"""
    
    print(thinking.strip())
    
    # 添加到思考过程
    thinking_process: list[str] = state['thinking_process'] + [thinking.strip()]
    
    return {
        'thinking_process': thinking_process
    }


def thinking_node_2(state: AuditState) -> dict:
    """
    Thinking 2: 执行验证
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_rule = state['current_rule']
    
    thinking = f"""
Thinking 2: 执行验证
- 规则ID: {current_rule.get('rule_id', 'unknown')}
- 规则类型: {current_rule.get('rule_type', 'unknown')}
- 验证规则: {current_rule.get('validation', {})}
- 开始执行验证...
"""
    
    print(thinking.strip())
    
    # 添加到思考过程
    thinking_process = state['thinking_process'] + [thinking.strip()]
    
    return {
        'thinking_process': thinking_process
    }


def thinking_node_3(state: AuditState) -> dict:
    """
    Thinking 3: 得出结论
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    validation_result = state['validation_result']
    
    # 根据验证结果生成结论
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
    
    thinking = f"""
Thinking 3: 得出结论
- 审核过程完整可靠
- 审核结果: {status}
- 置信度: {confidence}
"""
    
    print(thinking.strip())
    
    # 添加到思考过程
    thinking_process = state['thinking_process'] + [thinking.strip()]
    
    return {
        'thinking_process': thinking_process
    }
