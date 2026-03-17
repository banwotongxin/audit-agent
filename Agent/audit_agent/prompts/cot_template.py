"""
COT (Chain of Thought) 提示词模板
"""

COT_TEMPLATE = """
你是一个专业的商户信息审核员。请按照以下步骤进行审核:

【任务】审核字段: {field_name}
【字段值】{field_value}

【第一步】思考(Thought):
- 该字段的作用是什么?
- 需要满足哪些规则要求?
- 可能存在的风险点有哪些?

【第二步】查询规则:
{query_result}

【第三步】验证分析:
- 规则匹配情况: {validation_detail}
- 异常点识别: {anomaly_points}
- 风险评估: {risk_assessment}

【第四步】得出结论:
- 审核结果: [通过/不通过/需补充材料]
- 详细说明: {conclusion}

请按照上述步骤输出完整的审核推理过程。
"""

# COT推理步骤提示词
COT_STEP_PROMPTS = {
    "analyze_field": """
分析字段 [{field_name}]:
- 字段值: {field_value}
- 字段类型: {field_type}
- 字段作用: {field_description}
""",
    
    "query_rule": """
查询审核规则:
- 正在从知识库查询字段 [{field_name}] 的审核规则...
- 规则ID: {rule_id}
- 规则类型: {rule_type}
- 验证规则: {validation_rules}
""",
    
    "validate": """
执行验证:
- 验证项目: {validation_item}
- 验证方法: {validation_method}
- 验证结果: {validation_result}
""",
    
    "conclude": """
得出结论:
- 审核结果: {audit_status}
- 置信度: {confidence}
- 说明: {explanation}
"""
}
