"""
选择审核字段节点
"""

from ..state import AuditState


def select_field_node(state: AuditState) -> dict:
    """
    选择当前审核字段节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    field_index = state['field_index']
    audit_fields = state['audit_fields']
    
    # 检查是否所有字段都已审核
    if field_index >= len(audit_fields):
        print(f"\n[步骤3] 所有字段审核完成")
        return {}  # 返回空字典表示不更新状态
    
    # 选择当前字段
    current_field = audit_fields[field_index]
    merchant_info = state['merchant_info']
    audit_data = merchant_info.get('audit_data', {})
    current_field_value = audit_data.get(current_field)
    
    print(f"\n  [{field_index + 1}/{len(audit_fields)}] 审核字段: {current_field}")
    
    # 返回状态更新
    return {
        'current_field': current_field,
        'current_field_value': current_field_value
    }
