"""
查询审核规则节点
"""

from ..state import AuditState
from ..tools import query_rule_tool


def query_rule_node(state: AuditState) -> dict:
    """
    查询审核规则节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    current_field = state['current_field']
    
    # 调用工具查询规则
    rule = query_rule_tool.invoke(current_field)
    
    # 如果未找到规则
    if not rule:
        error_msg = f"未找到字段 {current_field} 的审核规则"
        errors = state['errors'] + [error_msg]
        print(f"  ⚠️  {error_msg}")
        return {
            'errors': errors,
            'current_rule': None
        }
    
    # 返回状态更新
    return {
        'current_rule': rule
    }
