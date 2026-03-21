"""
获取商户信息节点
"""

from typing import Any


from ..state import AuditState
from ..tools import fetch_merchant_tool


def fetch_merchant_node(state: AuditState) -> dict:
    """
    获取商户审核信息节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    merchant_id = state['merchant_id']
    
    print(f"\n{'='*60}")
    print(f"开始审核商户: {merchant_id}")
    print(f"{'='*60}\n")
    
    print(f"[步骤1] 获取商户审核信息...")
    
    # 调用工具获取商户信息
    merchant_info: Any = fetch_merchant_tool.invoke(merchant_id)
    
    # 打印信息
    audit_fields: Any = merchant_info.get('audit_fields', [])
    print(f"  - 审核字段数量: {len(audit_fields)}")
    print(f"  - 审核字段: {', '.join(audit_fields)}\n")
    
    # 返回状态更新
    return {
        'merchant_info': merchant_info,
        'audit_fields': audit_fields
    }
