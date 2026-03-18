"""
审核状态定义 - LangGraph State
"""

from typing import TypedDict, List, Dict, Any, Optional


class AuditState(TypedDict):
    """
    审核状态 - 贯穿整个审核流程
    
    这个状态对象会在所有节点之间传递，每个节点都可以读取和修改状态。
    使用 TypedDict 确保类型安全和代码补全支持。
    """
    
    # ==================== 商户信息 ====================
    merchant_id: str
    """商户ID"""
    
    merchant_info: Dict[str, Any]
    """商户完整信息，包含 audit_fields 和 audit_data"""
    
    # ==================== 审核字段管理 ====================
    audit_fields: List[str]
    """需要审核的字段列表"""
    
    current_field: Optional[str]
    """当前正在审核的字段名"""
    
    current_field_value: Any
    """当前字段的值"""
    
    field_index: int
    """当前审核字段索引（用于循环控制）"""
    
    # ==================== 审核结果收集 ====================
    field_results: List[Dict[str, Any]]
    """所有字段的审核结果列表"""
    
    # ==================== Thinking & Self-Reflection ====================
    thinking_process: List[str]
    """思考过程记录（Thinking steps）"""
    
    reflections: List[str]
    """反思过程记录（Self-Reflection）"""
    
    # ==================== 规则和验证 ====================
    current_rule: Optional[Dict[str, Any]]
    """当前字段的审核规则"""
    
    validation_result: Optional[Dict[str, Any]]
    """当前字段的验证结果"""
    
    # ==================== 最终报告 ====================
    report: Optional[Dict[str, Any]]
    """最终生成的审核报告"""
    
    # ==================== 错误处理 ====================
    errors: List[str]
    """错误信息列表"""
    
    # ==================== 元数据 ====================
    metadata: Dict[str, Any]
    """其他元数据（如审核时间、Agent ID等）"""


def create_initial_state(merchant_id: str) -> AuditState:
    """
    创建初始审核状态
    
    Args:
        merchant_id: 商户ID
        
    Returns:
        初始化的审核状态对象
    """
    from datetime import datetime
    
    return AuditState(
        merchant_id=merchant_id,
        merchant_info={},
        audit_fields=[],
        current_field=None,
        current_field_value=None,
        field_index=0,
        field_results=[],
        thinking_process=[],
        reflections=[],
        current_rule=None,
        validation_result=None,
        report=None,
        errors=[],
        metadata={
            'start_time': datetime.now().isoformat(),
            'agent_id': f'audit_agent_{merchant_id}'
        }
    )
