"""
记录审核结果节点
"""

from ..state import AuditState


def record_result_node(state: AuditState) -> dict:
    """
    记录字段审核结果节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    current_field_value = state['current_field_value']
    current_rule = state['current_rule']
    validation_result = state['validation_result']
    
    # 确定审核状态
    if not validation_result['valid']:
        status = "不通过"
        reasoning = validation_result.get('error_message', '验证失败')
        confidence = 0.95
    elif validation_result.get('warnings'):
        status = "需补充材料"
        reasoning = f"{current_field}验证通过,但需要补充材料: {', '.join(validation_result['warnings'])}"
        confidence = 0.90
    else:
        status = "通过"
        reasoning = f"{current_field}格式正确,符合要求"
        confidence = 0.95
    
    # 生成字段审核结果
    field_result = {
        'field_name': current_field,
        'status': status,
        'reasoning': reasoning,
        'confidence': confidence,
        'thinking_process': state['thinking_process'][-3:] if len(state['thinking_process']) >= 3 else state['thinking_process'],
        'reflections': state['reflections'][-1:] if state['reflections'] else [],
        'validations': [validation_result],
        'warnings': validation_result.get('warnings', []),
        'required_documents': validation_result.get('warnings', []) if status == "需补充材料" else [],
        'priority': current_rule.get('priority', 'medium') if current_rule else 'medium'
    }
    
    # 添加到结果列表
    field_results = state['field_results'] + [field_result]
    
    # 更新字段索引
    field_index = state['field_index'] + 1
    
    print(f"  ✓ 字段审核结果: {status}")
    
    # 返回状态更新
    return {
        'field_results': field_results,
        'field_index': field_index
    }
