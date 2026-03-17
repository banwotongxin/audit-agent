"""
审核Agent示例 - 展示如何使用审核Agent系统
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audit_agent import AuditAgent


def example_basic_audit():
    """基本审核示例"""
    print("\n" + "="*80)
    print("示例1: 基本审核流程")
    print("="*80 + "\n")
    
    # 创建审核Agent
    agent = AuditAgent(
        agent_id="audit_agent_001",
        knowledge_base_path=None  # 使用默认规则
    )
    
    # 执行审核
    merchant_id = "M12345"
    report = agent.audit(merchant_id)
    
    # 打印报告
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
    
    # 打印统计信息
    print(f"\n" + "="*80)
    print("Agent统计信息")
    print("="*80)
    stats = agent.get_stats()
    print(f"总审核数: {stats['total_audits']}")
    print(f"通过: {stats['passed']}")
    print(f"不通过: {stats['failed']}")
    print(f"需补充材料: {stats['need_supplement']}")


def example_multiple_merchants():
    """批量审核示例"""
    print("\n" + "="*80)
    print("示例2: 批量审核多个商户")
    print("="*80 + "\n")
    
    # 创建审核Agent
    agent = AuditAgent(agent_id="audit_agent_batch")
    
    # 批量审核
    merchant_ids = ["M001", "M002", "M003"]
    
    for merchant_id in merchant_ids:
        print(f"\n{'='*60}")
        print(f"审核商户: {merchant_id}")
        print(f"{'='*60}")
        
        report = agent.audit(merchant_id)
        print(f"审核结果: {report.get('overall_result')}")
    
    # 打印总体统计
    print("\n" + "="*80)
    print("批量审核统计")
    print("="*80)
    stats = agent.get_stats()
    print(f"总审核数: {stats['total_audits']}")
    print(f"通过: {stats['passed']}")
    print(f"不通过: {stats['failed']}")
    print(f"需补充材料: {stats['need_supplement']}")


def example_with_memory():
    """带记忆系统的审核示例"""
    print("\n" + "="*80)
    print("示例3: 使用记忆系统的审核")
    print("="*80 + "\n")
    
    # 创建审核Agent
    agent = AuditAgent(agent_id="audit_agent_memory")
    
    # 执行审核
    agent.audit("M12345")
    
    # 查看记忆
    print("\n" + "="*80)
    print("审核记忆")
    print("="*80)
    print(agent.get_memory_summary())
    
    # 保存记忆
    memory_file = "audit_memory.json"
    agent.save_memory(memory_file)
    
    # 反思审核历史
    print("\n" + "="*80)
    print("审核历史反思")
    print("="*80)
    reflection = agent.memory.reflect_on_audit_history()
    print(reflection)


def example_query_knowledge_base():
    """查询知识库示例"""
    print("\n" + "="*80)
    print("示例4: 查询知识库规则")
    print("="*80 + "\n")
    
    # 创建Agent以访问知识库
    agent = AuditAgent(agent_id="audit_agent_kb")
    
    # 查询所有规则
    print("所有审核规则:")
    print("-" * 60)
    all_rules = agent.knowledge_base.get_all_rules()
    
    for rule in all_rules[:5]:  # 只显示前5条
        print(f"\n规则ID: {rule.get('rule_id')}")
        print(f"字段名称: {rule.get('field_name')}")
        print(f"规则类型: {rule.get('rule_type')}")
        print(f"优先级: {rule.get('priority')}")
        print(f"描述: {rule.get('description', '无')}")
    
    # 按类型查询
    print("\n" + "="*80)
    print("字段级规则:")
    print("-" * 60)
    field_rules = agent.knowledge_base.get_rules_by_type('field')
    print(f"共 {len(field_rules)} 条字段级规则")
    
    # 搜索规则
    print("\n" + "="*80)
    print("搜索规则（关键词: '风险'）:")
    print("-" * 60)
    results = agent.knowledge_base.search_rules('风险')
    for rule in results:
        print(f"- {rule.get('field_name')}: {rule.get('description')}")


def main():
    """主函数"""
    print("\n" + "="*80)
    print("审核Agent系统 - 示例演示")
    print("="*80)
    
    # 运行示例
    example_basic_audit()
    # example_multiple_merchants()  # 可选：批量审核
    # example_with_memory()  # 可选：记忆系统
    # example_query_knowledge_base()  # 可选：知识库查询
    
    print("\n" + "="*80)
    print("示例演示完成!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
