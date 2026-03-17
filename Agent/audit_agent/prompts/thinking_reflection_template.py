"""
Thinking and Self-Reflection 提示词模板
"""

THINKING_REFLECTION_TEMPLATE = """
你是一个使用Thinking and Self-Reflection模式的审核Agent。

可用工具:
1. query_rule(field_name): 查询字段审核规则
2. validate_format(value, pattern): 验证格式
3. check_database(field, value): 数据库核验
4. add_memory(content): 记录审核信息

当前状态:
- 待审核字段: {field_name}
- 字段值: {field_value}
- 已知信息: {known_info}

请按以下格式进行思考和自我反思:

Thinking: [你的思考和分析过程]
- 分析字段特征和审核要求
- 制定审核策略
- 执行验证操作

Self-Reflection: [自我反思和验证]
- 检查思考过程是否完整
- 验证是否存在遗漏或错误
- 评估结论的可靠性
- 识别潜在风险点

... (可以重复Thinking和Self-Reflection直到得出可靠结论)

Final Answer: [最终审核结论,包含审核结果和详细说明]

开始审核:
"""

# Thinking步骤提示词
THINKING_PROMPTS = {
    "analyze": """
Thinking (分析):
需要审核字段 [{field_name}], 值是 {field_value}

分析步骤:
1. 字段类型: {field_type}
2. 验证规则: {validation_rules}
3. 风险等级: {risk_level}

开始执行验证操作...
""",
    
    "validate": """
Thinking (验证):
正在验证字段值是否符合规则...

验证步骤:
{validation_steps}

验证结果: {validation_result}
""",
    
    "conclude": """
Thinking (总结):
综合所有检查结果,得出结论

结论:
- 审核结果: {audit_status}
- 置信度: {confidence}
- 说明: {explanation}
"""
}

# Self-Reflection步骤提示词
REFLECTION_PROMPTS = {
    "check_completeness": """
Self-Reflection (完整性检查):
检查思考过程是否完整?

检查项:
1. 规则是否获取完整? {rule_complete}
2. 验证方法是否正确? {validation_correct}
3. 是否存在遗漏? {has_missing}
4. 结论是否可信? {conclusion_reliable}

反思结论: {reflection_conclusion}
""",
    
    "identify_risks": """
Self-Reflection (风险识别):
识别潜在风险点...

风险检查:
{risk_checks}

风险等级: {risk_level}
风险点: {risk_points}
""",
    
    "verify_logic": """
Self-Reflection (逻辑验证):
验证审核逻辑是否合理?

验证项:
1. 前提条件是否满足? {preconditions_met}
2. 推理过程是否合理? {reasoning_valid}
3. 结论是否符合预期? {conclusion_matches}

验证结论: {verification_conclusion}
"""
}

# 循环控制提示词
LOOP_CONTROL_PROMPTS = {
    "continue_thinking": """
继续思考和验证...

当前状态:
- 迭代次数: {iteration}/{max_iterations}
- 当前置信度: {current_confidence}
- 目标置信度: {target_confidence}

需要继续迭代? {need_continue}
""",
    
    "stop_iteration": """
已达到置信度要求,停止迭代。

最终结果:
- 审核结果: {final_result}
- 置信度: {final_confidence}
- 完整说明: {final_explanation}
"""
}
