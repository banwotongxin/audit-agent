"""
字段验证节点
"""

from ..state import AuditState
from ..tools import validate_tool


def validate_field_node(state: AuditState) -> dict:
    """
    验证字段节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    current_field_value = state['current_field_value']
    current_rule = state['current_rule']
    
    # 如果没有规则，返回失败
    if not current_rule:
        validation_result = {
            'valid': False,
            'field_name': current_field,
            'field_value': current_field_value,
            'error_message': '未找到审核规则',
            'warnings': []
        }
        return {
            'validation_result': validation_result
        }
    
    # 调用工具验证字段
    validation_result = validate_tool.invoke(
        field_name=current_field,
        field_value=current_field_value,
        rule=current_rule
    )
    
    # 返回状态更新
    return {
        'validation_result': validation_result
    }
