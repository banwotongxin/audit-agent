"""
生成审核报告工具 - LangChain Tool
"""

from typing import Any, Dict, List
from datetime import datetime
from langchain.tools import Tool


def generate_report_func(merchant_id: str,
                        audit_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    汇总审核结果并生成完整报告
    
    Args:
        merchant_id: 商户ID
        audit_results: 审核结果列表
        
    Returns:
        审核报告字典
    """
    # 统计审核结果
    total_fields = len(audit_results)
    passed = sum(1 for r in audit_results if r.get('status') == '通过')
    failed = sum(1 for r in audit_results if r.get('status') == '不通过')
    need_supplement = sum(1 for r in audit_results if r.get('status') == '需补充材料')
    
    # 判断总体结果
    if failed > 0:
        overall_result = "不通过"
    elif need_supplement > 0:
        overall_result = "需补充材料"
    else:
        overall_result = "通过"
    
    # 评估风险等级
    risk_level = _assess_risk(audit_results)
    
    # 生成建议
    recommendations = _generate_recommendations(audit_results)
    
    # 构建报告
    report: Dict[str, Any] = {
        "report_id": f"AUDIT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{merchant_id}",
        "merchant_id": merchant_id,
        "audit_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "overall_result": overall_result,
        "summary": {
            "total_fields": total_fields,
            "passed": passed,
            "failed": failed,
            "need_supplement": need_supplement
        },
        "field_results": audit_results,
        "risk_assessment": {
            "risk_level": risk_level,
            "risk_points": [r.get('reasoning', '') for r in audit_results if r.get('status') != '通过']
        },
        "recommendations": recommendations
    }
    
    return report


def _assess_risk(audit_results: List[Dict[str, Any]]) -> str:
    """
    评估风险等级
    
    Args:
        audit_results: 审核结果列表
        
    Returns:
        风险等级
    """
    high_priority_failed = sum(
        1 for r in audit_results
        if r.get('status') != '通过' and r.get('priority') == 'high'
    )
    
    total_failed = sum(1 for r in audit_results if r.get('status') != '通过')
    
    if high_priority_failed > 0:
        return "high"
    elif total_failed > 3:
        return "medium"
    elif total_failed > 0:
        return "low"
    else:
        return "low"


def _generate_recommendations(audit_results: List[Dict[str, Any]]) -> List[str]:
    """
    生成建议
    
    Args:
        audit_results: 审核结果列表
        
    Returns:
        建议列表
    """
    recommendations = []
    
    for result in audit_results:
        if result.get('status') == '需补充材料':
            required_docs = result.get('required_documents', [])
            for doc in required_docs:
                recommendations.append(f"请补充{doc}")
        
        if result.get('warnings'):
            recommendations.extend(result.get('warnings', []))
    
    # 去重
    recommendations = list(set(recommendations))
    
    return recommendations


# 创建LangChain Tool
report_tool = Tool(
    name="generate_report",
    description="汇总审核结果并生成完整报告",
    func=lambda **kwargs: generate_report_func(**kwargs)
)
