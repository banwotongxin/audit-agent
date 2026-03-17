"""
审核Agent - 快速启动脚本
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audit_agent import AuditAgent


def main():
    """主函数 - 快速演示审核Agent"""
    print("\n" + "="*80)
    print("审核Agent系统 - 快速启动")
    print("="*80 + "\n")
    
    # 创建审核Agent
    print("正在创建审核Agent...")
    agent = AuditAgent(
        agent_id="demo_agent",
        knowledge_base_path=None  # 使用默认规则
    )
    print(f"Agent创建成功: {agent}\n")
    
    # 执行审核
    merchant_id = "M12345"
    print(f"开始审核商户: {merchant_id}\n")
    
    report = agent.audit(merchant_id)
    
    # 显示审核结果
    print("\n" + "="*80)
    print("审核报告")
    print("="*80)
    print(f"\n报告ID: {report.get('report_id')}")
    print(f"商户ID: {report.get('merchant_id')}")
    print(f"审核时间: {report.get('audit_time')}")
    print(f"总体结果: {report.get('overall_result')}")
    
    summary = report.get('summary', {})
    print(f"\n审核摘要:")
    print(f"  - 总字段数: {summary.get('total_fields')}")
    print(f"  - 通过: {summary.get('passed')}")
    print(f"  - 不通过: {summary.get('failed')}")
    print(f"  - 需补充材料: {summary.get('need_supplement')}")
    
    risk = report.get('risk_assessment', {})
    print(f"\n风险评估:")
    print(f"  - 风险等级: {risk.get('risk_level')}")
    if risk.get('risk_points'):
        print(f"  - 风险点: {', '.join(risk.get('risk_points', []))}")
    
    if report.get('recommendations'):
        print(f"\n建议:")
        for idx, rec in enumerate(report.get('recommendations', []), 1):
            print(f"  {idx}. {rec}")
    
    # 显示字段审核详情
    print(f"\n" + "="*80)
    print("字段审核详情")
    print("="*80)
    for field_result in report.get('field_results', []):
        print(f"\n字段: {field_result.get('field_name')}")
        print(f"  状态: {field_result.get('status')}")
        print(f"  说明: {field_result.get('reasoning')}")
        print(f"  置信度: {field_result.get('confidence')}")
        if field_result.get('warnings'):
            print(f"  警告: {', '.join(field_result.get('warnings', []))}")
    
    # 显示统计信息
    print(f"\n" + "="*80)
    print("Agent统计信息")
    print("="*80)
    stats = agent.get_stats()
    print(f"总审核数: {stats['total_audits']}")
    print(f"通过: {stats['passed']}")
    print(f"不通过: {stats['failed']}")
    print(f"需补充材料: {stats['need_supplement']}")
    
    print("\n" + "="*80)
    print("审核完成!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
