# 审核Agent系统

基于知识库和智能推理的自动化审核Agent系统

## 项目概述

审核Agent系统是一个智能化的商户信息审核系统，通过知识库规则匹配和智能推理，实现高效、准确的审核流程。

### 核心特性

- **知识库驱动**: 审核规则存储在知识库中，支持动态更新
- **MCP集成**: 通过MCP协议调用商户审核信息接口
- **智能推理**: 采用Thinking and Self-Reflection模式进行审核决策
- **Few-shot学习**: 通过少量示例快速适应新的审核场景

## 项目结构

```
audit_agent/
├── __init__.py              # 包初始化
├── agent.py                 # Agent核心实现
├── config.py                # 配置文件
├── memory.py                # 记忆系统
├── skills/                  # Skill技能模块
│   ├── __init__.py
│   ├── base_skill.py        # Skill基类
│   ├── fetch_merchant_skill.py    # 获取商户信息技能
│   ├── query_rule_skill.py        # 查询规则技能
│   ├── validate_skill.py          # 验证技能
│   └── report_skill.py            # 报告生成技能
├── rules/                   # Rule规则模块
│   ├── __init__.py
│   ├── rule_base.py         # Rule基类
│   ├── field_rules.py       # 字段级规则
│   ├── business_rules.py    # 业务级规则
│   └── risk_rules.py        # 风控规则
├── knowledge_base/          # 知识库
│   ├── __init__.py
│   ├── kb_manager.py        # 知识库管理器
│   └── audit_rules.json     # 审核规则数据
├── mcp_client/              # MCP客户端
│   ├── __init__.py
│   └── merchant_mcp.py      # 商户信息MCP接口
├── prompts/                 # 提示词模板
│   ├── __init__.py
│   ├── cot_template.py      # COT提示词模板
│   ├── thinking_reflection_template.py  # Thinking & Self-Reflection模板
│   └── few_shot_examples.py # Few-shot示例
├── examples.py              # 使用示例
├── test_audit_agent.py      # 单元测试
└── README.md                # 说明文档
```

## 快速开始

### 1. 基本使用

```python
from audit_agent import AuditAgent

# 创建审核Agent
agent = AuditAgent(
    agent_id="audit_001",
    knowledge_base_path=None  # 使用默认规则
)

# 执行审核
merchant_id = "M12345"
report = agent.audit(merchant_id)

# 查看审核结果
print(f"审核结果: {report['overall_result']}")
print(f"审核摘要: {report['summary']}")
```

### 2. 查看审核报告

```python
# 执行审核
report = agent.audit("M12345")

# 查看详细信息
print(f"报告ID: {report['report_id']}")
print(f"商户ID: {report['merchant_id']}")
print(f"审核时间: {report['audit_time']}")
print(f"总体结果: {report['overall_result']}")

# 查看摘要
summary = report['summary']
print(f"总字段数: {summary['total_fields']}")
print(f"通过: {summary['passed']}")
print(f"不通过: {summary['failed']}")
print(f"需补充材料: {summary['need_supplement']}")

# 查看风险评估
risk = report['risk_assessment']
print(f"风险等级: {risk['risk_level']}")
print(f"风险点: {risk['risk_points']}")
```

### 3. 使用记忆系统

```python
# 执行审核
agent.audit("M001")
agent.audit("M002")

# 查看记忆摘要
print(agent.get_memory_summary())

# 保存记忆
agent.save_memory("audit_memory.json")

# 加载记忆
agent.load_memory("audit_memory.json")
```

### 4. 知识库管理

```python
# 添加新规则
new_rule = {
    "rule_id": "CUSTOM_001",
    "field_name": "自定义字段",
    "rule_type": "field",
    "validation": {"required": True, "pattern": "^[A-Z]+$"},
    "error_message": "格式不正确",
    "priority": "high"
}

agent.knowledge_base.add_rule(new_rule)

# 查询规则
rule = agent.knowledge_base.query_rule("营业执照号")
print(rule)

# 搜索规则
results = agent.knowledge_base.search_rules("风险")
print(results)
```

## 核心组件说明

### 1. Agent核心引擎

Agent采用Thinking and Self-Reflection模式进行审核：

- **Thinking**: 思考和分析过程，包括需求分析、规则查询、验证执行
- **Self-Reflection**: 自我反思和验证，检查思考过程的完整性和可靠性

### 2. Skill技能模块

提供4个核心技能：

- `fetch_merchant_info`: 获取商户审核信息
- `query_audit_rule`: 查询审核规则
- `validate_field`: 验证审核字段
- `generate_report`: 生成审核报告

### 3. Rule规则模块

支持三种规则类型：

- **字段级规则**: 针对单个字段的验证规则
- **业务级规则**: 多字段关联的业务逻辑规则
- **风控规则**: 风险评估相关规则

### 4. 知识库

管理审核规则，支持：

- 规则的增删改查
- 规则搜索和筛选
- 规则导入导出

### 5. MCP客户端

通过MCP协议与商户审核系统交互，支持：

- 获取商户审核信息
- 提交审核结果

### 6. 提示词模板

提供三种提示词模板：

- **COT模板**: 链式思考推理
- **Thinking & Self-Reflection模板**: 思考与自我反思
- **Few-shot示例**: 少样本学习示例

## 运行示例

```bash
# 运行基本示例
python audit_agent/examples.py

# 运行单元测试
python audit_agent/test_audit_agent.py
```

## 配置说明

在`config.py`中可以配置：

- Agent参数（最大记忆数、最大迭代次数等）
- 知识库参数（规则文件路径、缓存大小等）
- MCP参数（服务器地址、超时时间等）

## 审核状态

- **通过**: 所有字段验证通过
- **不通过**: 存在验证失败的字段
- **需补充材料**: 字段验证通过但需要补充材料

## 风险等级

- **low**: 低风险
- **medium**: 中风险
- **high**: 高风险
- **critical**: 极高风险

## 扩展开发

### 添加新技能

```python
from audit_agent.skills.base_skill import BaseSkill, SkillResult, SkillStatus

class CustomSkill(BaseSkill):
    def __init__(self):
        super().__init__("custom_skill", "自定义技能描述")
    
    def execute(self, **kwargs) -> SkillResult:
        # 实现技能逻辑
        return SkillResult(
            status=SkillStatus.SUCCESS,
            data={},
            message="执行成功"
        )
```

### 添加新规则

在`knowledge_base/audit_rules.json`中添加新规则：

```json
{
  "rule_id": "NEW_RULE_001",
  "field_name": "新字段",
  "rule_type": "field",
  "validation": {
    "required": true,
    "pattern": "正则表达式"
  },
  "error_message": "错误提示",
  "priority": "high"
}
```

## 注意事项

1. MCP客户端目前使用Mock数据，实际使用时需要实现真实的MCP协议
2. 知识库规则文件路径需要正确配置
3. 记忆系统会自动清理超过最大数量的记忆

## 后续优化方向

1. 集成真实的MCP协议实现
2. 添加向量数据库支持，提升规则检索准确性
3. 支持多模态审核（图片、文档等）
4. 引入多Agent协作机制
5. 添加审核质量监控和优化

## 技术栈

- **语言**: Python 3.8+
- **框架**: 基于cyber_town框架扩展
- **协议**: MCP (Model Context Protocol)

## 许可证

MIT License
