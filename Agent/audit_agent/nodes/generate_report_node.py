"""
生成审核报告节点
"""

from typing import Any


from ..state import AuditState
from ..tools import report_tool


def generate_report_node(state: AuditState) -> dict:
    """
    生成审核报告节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    print(f"\n[步骤4] 生成审核报告...")
    
    # 调用工具生成报告
    report: Any = report_tool.invoke(
        merchant_id=state['merchant_id'],
        audit_results=state['field_results']
    )
    
    # 打印报告摘要
    print(f"\n{'='*60}")
    print(f"审核完成!")
    print(f"总体结果: {report['overall_result']}")
    print(f"{'='*60}\n")
    
    # 返回状态更新
    return {
        'report': report
    }
