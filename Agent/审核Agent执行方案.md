# 审核Agent执行方案

## 一、项目概述

### 1.1 项目目标
构建一个智能审核Agent系统，用于自动化审核商户提交的信息，通过知识库规则匹配和智能推理，实现高效、准确的审核流程。

### 1.2 核心特性
- **知识库驱动**: 审核规则存储在知识库中，支持动态更新
- **MCP集成**: 通过MCP协议调用商户审核信息接口
- **智能推理**: 采用COT(思维链)和Thinking and Self-Reflection(思考与自我反思)模式进行审核决策
- **Few-shot学习**: 通过少量示例快速适应新的审核场景

---

## 二、技术架构设计

### 2.1 整体架构图
```
┌─────────────────────────────────────────────────────────┐
│                   审核Agent系统                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐      ┌──────────────┐               │
│  │   Skill层    │──────│   Rule层     │               │
│  │  (审核技能)   │      │  (审核规则)   │               │
│  └──────────────┘      └──────────────┘               │
│         │                      │                        │
│         └──────────┬───────────┘                        │
│                    │                                    │
│           ┌────────▼────────┐                          │
│           │   Agent核心引擎  │                          │
│           │  (推理引擎)      │                          │
│           └────────┬────────┘                          │
│                    │                                    │
│     ┌──────────────┼──────────────┐                    │
│     │              │              │                     │
│  ┌──▼───┐    ┌────▼────┐   ┌────▼─────┐              │
│  │ 知识库│    │   MCP   │   │  Memory  │              │
│  │(规则) │    │ (接口)  │   │  (记忆)  │              │
│  └──────┘    └─────────┘   └──────────┘              │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 2.2 核心组件

#### 2.2.1 Skill层（技能层）
- **职责**: 定义具体的审核技能和操作
- **技能类型**:
  - `fetch_merchant_info`: 获取商户审核信息
  - `query_audit_rule`: 查询审核规则
  - `validate_field`: 验证审核字段
  - `generate_report`: 生成审核报告

#### 2.2.2 Rule层（规则层）
- **职责**: 存储和管理审核规则
- **规则类型**:
  - **字段级规则**: 针对单个字段的验证规则
  - **业务级规则**: 多字段关联的业务逻辑规则
  - **风控规则**: 风险评估相关规则

#### 2.2.3 Agent核心引擎
- **COT推理**: 链式思考，逐步推理审核结果
- **Thinking & Self-Reflection**: 思考与自我反思循环，持续优化审核决策
- **Few-shot学习**: 通过示例学习审核模式

---

## 三、数据流程设计

### 3.1 主流程图
```
开始
  │
  ├──► [1] 初始化Agent和知识库
  │
  ├──► [2] 通过MCP获取商户审核信息
  │        └─► 返回: {审核字段列表, 审核信息数据}
  │
  ├──► [3] 解析审核字段和审核信息
  │        ├─► 审核字段: [field_1, field_2, ..., field_n]
  │        └─► 审核信息: {field: value}
  │
  ├──► [4] 循环处理每个审核字段
  │        │
  │        ├─► [4.1] 从知识库查询字段对应的审核规则
  │        │         └─► 调用Skill: query_audit_rule(field_name)
  │        │
  │        ├─► [4.2] 使用Thinking & Self-Reflection审核
  │        │         ├─► Thinking: 分析规则和字段值
  │        │         ├─► Self-Reflection: 检查审核过程
  │        │         └─► 调用工具: 验证并记录结果
  │        │
  │        ├─► [4.3] 记录审核结果到Memory
  │        │
  │        └─► [4.4] 判断是否继续
  │                  ├─► 是: 继续下一个字段
  │                  └─► 否: 进入步骤[5]
  │
  ├──► [5] 汇总所有字段的审核结果
  │
  ├──► [6] 生成审核报告
  │        └─► 调用Skill: generate_report()
  │
  └──► 结束: 返回审核结果
```

### 3.2 Thinking and Self-Reflection循环详解
每个字段的审核过程采用Thinking and Self-Reflection模式:

```
Thinking (思考): 
  "需要验证字段[营业执照号],该字段需要符合工商注册规范"
  
  分析步骤:
  1. 查询规则: query_audit_rule("营业执照号")
  2. 返回规则: {pattern: "^[0-9A-Z]{18}$", required: true}
  3. 获取字段值: merchant_info["营业执照号"] = "91110000MA001234XX"
  4. 执行验证: pattern_match(value, rule.pattern)
  
Self-Reflection (自我反思):
  "检查思考过程是否合理?"
  
  反思要点:
  1. 规则是否完整? ✓ 已获取完整规则
  2. 验证方法是否正确? ✓ 使用正则匹配验证格式
  3. 是否遗漏风险点? ✓ 检查了长度、格式、字符类型
  4. 结果是否可信? ✓ 字段值格式正确,长度为18位
  
Thinking (继续思考): 
  "经过反思,审核过程完整可靠,可以得出结论"
  
  结论:
  - 审核结果: 通过
  - 记录结果: add_memory("营业执照号审核通过")
```

---

## 四、核心代码结构

### 4.1 目录结构
```
audit_agent/
├── __init__.py
├── agent.py              # Agent核心实现
├── skills/               # Skill技能模块
│   ├── __init__.py
│   ├── base_skill.py     # Skill基类
│   ├── fetch_merchant_skill.py
│   ├── query_rule_skill.py
│   ├── validate_skill.py
│   └── report_skill.py
├── rules/                # Rule规则模块
│   ├── __init__.py
│   ├── rule_base.py      # Rule基类
│   ├── field_rules.py    # 字段级规则
│   ├── business_rules.py # 业务级规则
│   └── risk_rules.py     # 风控规则
├── knowledge_base/       # 知识库
│   ├── __init__.py
│   ├── kb_manager.py     # 知识库管理器
│   └── audit_rules.json  # 审核规则数据
├── mcp_client/           # MCP客户端
│   ├── __init__.py
│   └── merchant_mcp.py   # 商户信息MCP接口
├── prompts/              # 提示词模板
│   ├── cot_template.py   # COT提示词模板
│   ├── thinking_reflection_template.py # Thinking & Self-Reflection提示词模板
│   └── few_shot_examples.py # Few-shot示例
├── memory.py             # 记忆系统
└── config.py             # 配置文件
```

### 4.2 Agent核心类设计

```python
class AuditAgent:
    """审核Agent核心类"""
    
    def __init__(self, agent_id: str):
        self.id = agent_id
        self.knowledge_base = KnowledgeBaseManager()
        self.mcp_client = MerchantMCPClient()
        self.memory = Memory()
        self.skills = self._init_skills()
        
    def _init_skills(self) -> Dict[str, Skill]:
        """初始化技能"""
        return {
            "fetch_merchant": FetchMerchantSkill(),
            "query_rule": QueryRuleSkill(self.knowledge_base),
            "validate": ValidateSkill(),
            "report": ReportSkill()
        }
    
    def audit(self, merchant_id: str) -> AuditResult:
        """执行审核流程"""
        # 1. 获取商户信息
        merchant_info = self._fetch_merchant_info(merchant_id)
        
        # 2. 提取审核字段和信息
        audit_fields = merchant_info['audit_fields']
        audit_data = merchant_info['audit_data']
        
        # 3. 循环审核每个字段
        results = []
        for field in audit_fields:
            result = self._audit_field(field, audit_data[field])
            results.append(result)
        
        # 4. 生成审核报告
        report = self._generate_report(results)
        
        return report
    
    def _audit_field(self, field_name: str, field_value: Any) -> FieldAuditResult:
        """审核单个字段 (使用Thinking and Self-Reflection模式)"""
        pass
```

---

## 五、提示词工程设计

### 5.1 Few-shot示例设计

#### 示例1: 营业执照号审核
```
输入:
  字段: 营业执照号
  值: 91110000MA001234XX
  
思考过程:
  1. 查询规则: 营业执照号需要18位统一社会信用代码
  2. 验证格式: ^[0-9A-Z]{18}$
  3. 检查长度: 长度=18 ✓
  4. 检查字符: 数字和大写字母组成 ✓
  
输出:
  审核结果: 通过
  说明: 营业执照号格式正确,符合工商注册规范
```

#### 示例2: 经营范围审核
```
输入:
  字段: 经营范围
  值: ["餐饮服务", "食品销售", "烟草制品零售"]
  
思考过程:
  1. 查询规则: 经营范围需包含许可经营项目
  2. 检查项目: 餐饮服务(需许可证) ✓
  3. 检查项目: 食品销售(需许可证) ✓
  4. 检查项目: 烟草制品零售(需专项许可) ⚠️
  
输出:
  审核结果: 需补充材料
  说明: 烟草制品零售需要提供烟草专卖零售许可证
```

### 5.2 COT提示词模板

```python
COT_PROMPT_TEMPLATE = """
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
```

### 5.3 Thinking and Self-Reflection提示词模板

```python
THINKING_REFLECTION_PROMPT_TEMPLATE = """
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
```

---

## 六、知识库设计

### 6.1 审核规则数据结构

```json
{
  "rules": [
    {
      "rule_id": "RULE_001",
      "field_name": "营业执照号",
      "rule_type": "field",
      "validation": {
        "pattern": "^[0-9A-Z]{18}$",
        "required": true,
        "description": "统一社会信用代码,18位"
      },
      "error_message": "营业执照号格式不正确",
      "priority": "high"
    },
    {
      "rule_id": "RULE_002",
      "field_name": "法人姓名",
      "rule_type": "field",
      "validation": {
        "min_length": 2,
        "max_length": 50,
        "required": true,
        "pattern": "^[\\u4e00-\\u9fa5a-zA-Z·.]+$"
      },
      "error_message": "法人姓名格式不正确",
      "priority": "high"
    },
    {
      "rule_id": "RULE_003",
      "field_name": "经营范围",
      "rule_type": "business",
      "validation": {
        "min_items": 1,
        "max_items": 20,
        "special_items": {
          "烟草制品零售": "需要烟草专卖零售许可证",
          "药品零售": "需要药品经营许可证",
          "食品销售": "需要食品经营许可证"
        }
      },
      "error_message": "经营范围不符合要求",
      "priority": "medium"
    }
  ]
}
```

### 6.2 知识库管理接口

```python
class KnowledgeBaseManager:
    """知识库管理器"""
    
    def query_rule(self, field_name: str) -> Optional[Dict]:
        """查询字段的审核规则"""
        pass
    
    def add_rule(self, rule: Dict) -> bool:
        """添加新规则"""
        pass
    
    def update_rule(self, rule_id: str, rule: Dict) -> bool:
        """更新规则"""
        pass
    
    def delete_rule(self, rule_id: str) -> bool:
        """删除规则"""
        pass
    
    def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        pass
```

---

## 七、MCP接口集成

### 7.1 商户审核信息MCP接口

```python
class MerchantMCPClient:
    """商户审核信息MCP客户端"""
    
    def __init__(self, mcp_server: str):
        self.server = mcp_server
        
    def get_merchant_audit_info(self, merchant_id: str) -> Dict:
        """
        获取商户审核信息
        
        Args:
            merchant_id: 商户ID
            
        Returns:
            {
                "merchant_id": "M12345",
                "audit_fields": ["营业执照号", "法人姓名", "经营范围", ...],
                "audit_data": {
                    "营业执照号": "91110000MA001234XX",
                    "法人姓名": "张三",
                    "经营范围": ["餐饮服务", "食品销售"],
                    ...
                },
                "metadata": {
                    "submit_time": "2024-01-15 10:30:00",
                    "merchant_type": "企业"
                }
            }
        """
        pass
    
    def submit_audit_result(self, merchant_id: str, result: AuditResult) -> bool:
        """提交审核结果"""
        pass
```

---

## 八、审核流程详细步骤

### 8.1 步骤1: 初始化阶段
```python
# 1. 创建审核Agent
audit_agent = AuditAgent(agent_id="audit_001")

# 2. 加载知识库规则
audit_agent.knowledge_base.load_rules("audit_rules.json")

# 3. 连接MCP服务
audit_agent.mcp_client.connect(MCP_SERVER_URL)

# 4. 初始化Memory
audit_agent.memory.clear()
```

### 8.2 步骤2: 获取商户信息
```python
# 通过MCP获取商户审核信息
merchant_info = audit_agent.mcp_client.get_merchant_audit_info(
    merchant_id="M12345"
)

# 解析审核字段和数据
audit_fields = merchant_info['audit_fields']
audit_data = merchant_info['audit_data']
```

### 8.3 步骤3: 循环审核字段
```python
audit_results = []

for field_name in audit_fields:
    # 3.1 从知识库查询规则
    rule = audit_agent.knowledge_base.query_rule(field_name)
    
    # 3.2 获取字段值
    field_value = audit_data[field_name]
    
    # 3.3 执行Thinking and Self-Reflection审核
    result = audit_agent._audit_field_with_thinking_reflection(
        field_name=field_name,
        field_value=field_value,
        rule=rule
    )
    
    # 3.4 记录到Memory
    audit_agent.memory.add_memory(
        content=f"字段[{field_name}]审核结果: {result.status}",
        importance=0.8,
        metadata=result.to_dict()
    )
    
    audit_results.append(result)
```

### 8.4 步骤4: Thinking and Self-Reflection审核详细流程
```python
def _audit_field_with_thinking_reflection(self, field_name, field_value, rule):
    """使用Thinking and Self-Reflection模式审核字段"""
    
    # Thinking 1: 分析审核需求
    thinking_1 = f"""
    需要审核字段[{field_name}],值是{field_value}
    分析步骤:
    1. 字段类型: {rule.get('field_type', 'unknown')}
    2. 验证规则: {rule['validation']}
    3. 风险等级: {rule.get('priority', 'medium')}
    """
    
    # 执行验证操作
    validation_result = self.skills['validate'].execute(
        value=field_value,
        pattern=rule['validation'].get('pattern')
    )
    
    # Self-Reflection 1: 检查思考过程
    reflection_1 = f"""
    自我反思:
    1. 规则是否获取完整? ✓ 已获取完整规则
    2. 验证方法是否正确? ✓ 使用了pattern验证
    3. 是否存在遗漏? {self._check_missing_points(rule)}
    4. 验证结果: {validation_result['valid']}
    """
    
    # Thinking 2: 根据验证结果继续分析
    if validation_result['valid']:
        thinking_2 = f"格式验证通过,开始深入检查"
        
        # 如需要,进行数据库核验
        if rule.get('need_db_check'):
            db_result = self.skills['query'].execute(
                field=field_name,
                value=field_value
            )
            
            # Self-Reflection 2: 综合反思
            reflection_2 = f"""
            深入反思:
            1. 数据库查询结果: {db_result}
            2. 是否存在异常记录: {db_result.get('has_anomaly', False)}
            3. 结论可靠性: 高
            """
            
            # Thinking 3: 最终结论
            thinking_3 = "综合所有检查,审核通过"
            
            return FieldAuditResult(
                field_name=field_name,
                status="通过",
                thinking_process=[thinking_1, thinking_2, thinking_3],
                reflections=[reflection_1, reflection_2],
                validations=[validation_result, db_result]
            )
        else:
            # Self-Reflection 2: 简单反思
            reflection_2 = """
            反思检查:
            1. 格式验证通过 ✓
            2. 无需数据库核验 ✓
            3. 可以得出结论 ✓
            """
            
            return FieldAuditResult(
                field_name=field_name,
                status="通过",
                thinking_process=[thinking_1, thinking_2],
                reflections=[reflection_1, reflection_2],
                validations=[validation_result]
            )
    else:
        # Self-Reflection for failure case
        reflection_failed = f"""
        失败反思:
        1. 验证失败原因: {validation_result['error_message']}
        2. 是否需要人工复核: {rule.get('priority') == 'high'}
        3. 建议措施: 退回修改
        """
        
        return FieldAuditResult(
            field_name=field_name,
            status="不通过",
            reason=validation_result['error_message'],
            thinking_process=[thinking_1],
            reflections=[reflection_1, reflection_failed],
            validations=[validation_result]
        )
```

### 8.5 步骤5: 生成审核报告
```python
# 汇总所有审核结果
report = audit_agent.skills['report'].execute(
    merchant_id="M12345",
    audit_results=audit_results
)

# 提交审核结果到MCP
audit_agent.mcp_client.submit_audit_result(
    merchant_id="M12345",
    result=report
)
```

---

## 九、审核报告格式

```json
{
  "report_id": "AUDIT_20240115_001",
  "merchant_id": "M12345",
  "audit_time": "2024-01-15 14:30:00",
  "overall_result": "需补充材料",
  "summary": {
    "total_fields": 10,
    "passed": 8,
    "failed": 1,
    "need_supplement": 1
  },
  "field_results": [
    {
      "field_name": "营业执照号",
      "status": "通过",
      "reasoning": "格式正确,18位统一社会信用代码",
      "confidence": 0.95
    },
    {
      "field_name": "经营范围",
      "status": "需补充材料",
      "reasoning": "烟草制品零售需要提供烟草专卖零售许可证",
      "confidence": 0.90,
      "required_documents": ["烟草专卖零售许可证"]
    }
  ],
  "risk_assessment": {
    "risk_level": "medium",
    "risk_points": ["经营范围包含烟草销售"]
  },
  "recommendations": [
    "请补充烟草专卖零售许可证",
    "建议核实经营范围与实际经营地址的一致性"
  ]
}
```

---

## 十、实施计划

### 10.1 开发阶段划分

#### 阶段一: 基础框架搭建 (3-5天)
- [ ] 搭建项目目录结构
- [ ] 实现Agent基类和核心引擎
- [ ] 实现Memory记忆系统
- [ ] 实现知识库管理器

#### 阶段二: Skill和Rule实现 (5-7天)
- [ ] 实现Skill基类和4个核心技能
- [ ] 实现Rule基类和规则管理
- [ ] 编写审核规则数据
- [ ] 单元测试

#### 阶段三: MCP集成 (3-4天)
- [ ] 实现MCP客户端
- [ ] 对接商户审核信息接口
- [ ] 测试数据交互

#### 阶段四: 提示词工程 (4-5天)
- [ ] 设计Few-shot示例库
- [ ] 编写COT提示词模板
- [ ] 编写Thinking & Self-Reflection提示词模板
- [ ] 提示词优化和测试

#### 阶段五: 集成测试 (3-4天)
- [ ] 端到端流程测试
- [ ] 性能优化
- [ ] 异常处理完善
- [ ] 文档编写

### 10.2 技术栈选择
- **语言**: Python 3.8+
- **框架**: 基于cyber_town框架扩展
- **LLM**: 支持OpenAI/Claude等主流模型
- **向量数据库**: Chroma/Pinecone (用于知识库检索)
- **MCP协议**: Model Context Protocol标准实现

---

## 十一、风险控制

### 11.1 技术风险
- **LLM幻觉问题**: 通过规则约束和Few-shot降低幻觉
- **知识库检索准确性**: 使用向量检索+关键词检索混合策略
- **MCP接口稳定性**: 实现重试机制和降级方案

### 11.2 业务风险
- **规则覆盖不全**: 建立规则补充机制,持续优化知识库
- **审核误判**: 引入人工复核环节,高风险案例人工介入
- **数据安全**: 敏感信息脱敏处理,符合数据保护法规

---

## 十二、后续优化方向

1. **多模态审核**: 支持图片、文档等附件审核
2. **智能风控**: 基于历史数据训练风险评估模型
3. **规则自学习**: 从审核结果中自动学习新规则
4. **多Agent协作**: 引入多个专业Agent协同审核
5. **实时监控**: 建立审核质量监控仪表盘

---

## 十三、附录

### 13.1 关键技术术语
- **MCP (Model Context Protocol)**: 模型上下文协议,用于Agent与外部系统交互
- **COT (Chain of Thought)**: 思维链,通过逐步推理得出结论
- **Thinking & Self-Reflection**: 思考与自我反思,通过思考分析和自我验证优化决策
- **Few-shot Learning**: 少样本学习,通过少量示例快速学习新任务

### 13.2 参考资源
- cyber_town项目文档
- LangChain Agent设计模式
- Self-Reflection论文: "Reflexion: Language Agents with Verbal Reinforcement Learning"

---

**文档版本**: v1.1  
**更新时间**: 2026-03-17  
**作者**: AI审核Agent设计团队  
**更新说明**: 将ReAct模式升级为Thinking and Self-Reflection模式
