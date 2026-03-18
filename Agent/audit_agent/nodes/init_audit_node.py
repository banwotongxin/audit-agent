"""
初始化审核节点
"""

from ..state import AuditState


def init_audit_node(state: AuditState) -> dict:
    """
    初始化审核状态节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    print(f"[步骤2] 初始化审核状态...")
    
    # 返回初始化状态
    return {
        'field_index': 0,
        'field_results': [],
        'thinking_process': [],
        'reflections': [],
        'errors': [],
        'current_field': None,
        'current_field_value': None,
        'current_rule': None,
        'validation_result': None
    }
