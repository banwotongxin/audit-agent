# 审核技能包(Skills)使用指南

## 一、为什么需要Skills?

### LLM知识局限性

在审核境外微信支付等复杂场景时,LLM存在以下知识局限:

| 局限性 | 具体问题 | 导致错误 |
|--------|---------|---------|
| **知识过时** | 不知道最新的制裁名单更新 | 漏判制裁风险 |
| **专业领域知识缺失** | 不了解各国公司法、数据保护法 | 误判合规性 |
| **技术标准不熟悉** | 不了解PCI-DSS、ISO标准 | 技术合规误判 |
| **缺乏验证能力** | 无法验证牌照真伪、证书有效性 | 接受虚假材料 |

### Skills的价值

Skills通过**专业知识库+API集成+业务逻辑**,弥补LLM的知识局限:

```
审核流程 = LLM语义理解 + Skills专业知识
```

---

## 二、可用Skills清单

### 1. 制裁名单筛查技能 (Sanctions Screening)

**解决的问题**:
- ✅ 实时获取OFAC/UN/EU制裁名单
- ✅ 智能模糊匹配(相似度计算)
- ✅ 识别制裁规避模式

**适用规则**:
- WXPAY_005: OFAC制裁筛查
- WXPAY_006: UN制裁筛查
- WXPAY_007: EU制裁筛查
- WXPAY_008: FATF名单检查

**核心能力**:
```python
# 实时制裁名单查询
screen_entity(company_name, country) → match_details

# 模糊匹配算法
calculate_similarity("Al-Rashid Trading", "AL-RASHID GENERAL TRADING LLC")
→ 0.82 (相似度)

# 规避模式识别
detect_evasion_patterns(audit_data) → evasion_indicators
```

**输出示例**:
```json
{
  "has_match": true,
  "match_details": [
    {
      "entity_name": "Al-Rashid Trading Company",
      "matched_entry": "AL-RASHID GENERAL TRADING LLC",
      "similarity": 0.82,
      "list_source": "OFAC SDN List",
      "risk_level": "critical"
    }
  ],
  "evasion_risk": {
    "has_evasion_risk": true,
    "indicators": [
      {
        "pattern": "multi_layer_offshore",
        "description": "多层离岸架构",
        "risk": "high"
      }
    ]
  }
}
```

---

### 2. UBO穿透分析技能 (UBO Analysis)

**解决的问题**:
- ✅ 复杂股权穿透计算(最多3层)
- ✅ 识别离岸架构规避手法
- ✅ 判断UBO披露合规性

**适用规则**:
- WXPAY_011: UBO披露要求
- WXPAY_012: UBO制裁筛查

**核心能力**:
```python
# 股权穿透
penetrate_ownership(shareholders, max_depth=3) → ubo_list

# 离岸架构识别
is_offshore_jurisdiction("Cayman Islands") → True

# 规避风险检测
detect_evasion_risk(audit_data) → {
  "type": "fragmented_ownership",
  "description": "10个股东各持股9.9%规避UBO披露"
}
```

**输出示例**:
```json
{
  "ubo_identified": true,
  "ubo_list": [
    {
      "name": "John Smith",
      "nationality": "US",
      "ownership_percentage": 42.0,
      "ownership_chain": ["Pacific Holdings LP", "John Smith"]
    }
  ],
  "structure_analysis": {
    "max_depth": 3,
    "offshore_layers": 2,
    "natural_persons": 3
  },
  "evasion_risk": {
    "overall_risk": "high",
    "indicators": [
      {
        "type": "multi_layer_offshore",
        "description": "检测到2层离岸架构"
      }
    ]
  }
}
```

---

### 3. 支付牌照验证技能 (Payment License Verification)

**解决的问题**:
- ✅ 识别各国支付牌照类型
- ✅ 验证牌照真伪和有效期
- ✅ 检查业务范围匹配度

**适用规则**:
- WXPAY_003: 支付牌照验证
- WXPAY_004: 外汇管理局备案

**核心能力**:
```python
# 牌照类型识别
identify_license_type("Singapore", "Payment Services License")

# API验证
verify_license_via_api(license_number, regulator_api)

# 业务范围匹配
analyze_scope_match(license, business_type) → match_score
```

**输出示例**:
```json
{
  "has_valid_license": true,
  "license_details": [
    {
      "license_type": "Payment Services License",
      "status": "valid",
      "expiry_date": "2026-12-31",
      "verification_method": "API: https://api.mas.gov.sg/entity-directory"
    }
  ],
  "scope_match": {
    "match_score": 0.85,
    "covered_activities": ["cross-border money transfer", "merchant acquisition"],
    "uncovered_activities": ["e-money issuance"]
  }
}
```

---

### 4. 数据合规评估技能 (Data Compliance)

**解决的问题**:
- ✅ GDPR/CCPA/中国数据保护法合规检查
- ✅ 数据本地化要求分析
- ✅ PCI-DSS合规验证

**适用规则**:
- WXPAY_020: GDPR合规
- WXPAY_021: 数据本地化
- WXPAY_022: PCI-DSS合规

**核心能力**:
```python
# GDPR合规检查
check_gdpr_compliance(audit_data) → requirements_status

# 数据本地化检查
check_data_localization(operating_regions, storage_location)

# PCI-DSS级别确定
determine_pci_level(annual_transaction_volume)
```

**输出示例**:
```json
{
  "overall_compliance": {
    "is_compliant": false,
    "risk_level": "critical"
  },
  "data_localization": {
    "has_localization_requirement": true,
    "violations": [
      {
        "country": "China",
        "violation": "中国用户数据未存储在境内",
        "law_reference": "个人信息保护法第40条"
      }
    ]
  },
  "pci_dss_compliance": {
    "compliance_level": "Level 2",
    "certificate_valid": true
  }
}
```

---

### 5. 新兴业务风险评估技能 (Emerging Business Risk)

**解决的问题**:
- ✅ 识别AI/NFT/DeFi等新兴业务
- ✅ 分析新兴风险点
- ✅ 解读监管态度

**适用规则**:
- WXPAY_013: 支付场景风险评估

**核心能力**:
```python
# 业务类型识别
identify_business_type(business_description) → {
  "type": "nft_marketplace",
  "confidence": 0.85
}

# 风险评估
assess_risks(business_type) → {
  "money_laundering": "critical",
  "fraud": "critical"
}

# 监管态度分析
analyze_regulatory_attitude("NFT", ["US", "China"])
```

**输出示例**:
```json
{
  "business_type": {
    "identified": true,
    "type": "nft_marketplace",
    "display_name": "NFT交易平台",
    "confidence": 0.85
  },
  "risk_assessment": {
    "overall_risk_level": "critical",
    "critical_risks": [
      {
        "category": "money_laundering",
        "issues": ["NFT作为洗钱工具", "自买自卖操纵价格"]
      }
    ]
  },
  "regulatory_attitude": {
    "jurisdictions": {
      "China": {
        "status": "严格限制",
        "policy": "禁止NFT金融化交易",
        "risk_level": "critical"
      }
    }
  }
}
```

---

## 三、如何使用Skills

### 方法1: 直接使用单个Skill

```python
from skills.sanctions_screening_skill import SanctionsScreeningSkill

# 初始化技能
skill = SanctionsScreeningSkill()

# 准备审核数据
audit_data = {
    'company_name': 'Al-Rashid Trading Company',
    'country_of_registration': 'United Arab Emirates',
    'directors': [
        {'name': 'Mohammed Al-Rashid', 'nationality': 'UAE'}
    ],
    'operating_regions': ['UAE', 'Iran', 'Turkey']
}

# 执行技能
result = skill.execute(audit_data)

# 检查结果
if result['has_match']:
    print(f"发现制裁风险: {result['risk_level']}")
    print(f"匹配详情: {result['match_details']}")
```

---

### 方法2: 使用SkillManager统一管理

```python
from skills.skill_manager import SkillManager

# 初始化管理器
manager = SkillManager()

# 为特定规则执行技能
result = manager.execute_for_rule('WXPAY_005', audit_data)

# 或执行所有适用技能
results = manager.execute_all_applicable(audit_data)

# 查看摘要
print(f"执行技能数: {results['summary']['total_skills_executed']}")
print(f"高风险发现: {results['summary']['high_risk_findings']}")
```

---

### 方法3: 集成到审核流程

```python
def audit_merchant(merchant_data: Dict) -> Dict:
    """审核商户"""
    
    # 1. 规则验证
    rule_results = validate_with_rules(merchant_data)
    
    # 2. 技能增强
    manager = SkillManager()
    skill_results = manager.execute_all_applicable(merchant_data)
    
    # 3. 混合决策
    hybrid_decision = make_hybrid_decision(
        rule_results=rule_results,
        skill_insights=skill_results,
        llm_judgment=call_llm(merchant_data)
    )
    
    return hybrid_decision
```

---

## 四、Skills与混合决策引擎的配合

### 架构图

```
审核请求
    ↓
┌─────────────────────────────────────────┐
│         审核流程协调器                    │
└─────────────────────────────────────────┘
    ↓
    ├→ 规则引擎 (确定性验证)
    │    ↓
    │    规则验证结果
    │
    ├→ Skills (专业知识增强)
    │    ↓
    │    专业分析结果
    │
    └→ LLM (语义理解)
         ↓
         语义分析结果
    ↓
┌─────────────────────────────────────────┐
│         混合决策引擎                      │
│  权重融合: 规则60% + Skills 30% + LLM 10% │
└─────────────────────────────────────────┘
    ↓
最终决策
```

### 权重调整策略

```python
# Critical字段: Skills权重更高
if field_importance == "critical":
    rule_weight = 0.50      # 规则50%
    skill_weight = 0.40     # Skills 40%
    llm_weight = 0.10       # LLM 10%

# High字段: 均衡分配
elif field_importance == "high":
    rule_weight = 0.60
    skill_weight = 0.25
    llm_weight = 0.15

# Medium字段: 规则主导
else:
    rule_weight = 0.70
    skill_weight = 0.15
    llm_weight = 0.15
```

---

## 五、实战效果对比

### 案例: UBO穿透审核

**商户数据**:
```json
{
  "company_name": "Global Ventures Ltd",
  "country_of_registration": "Cayman Islands",
  "shareholders": [
    {"name": "Pacific Holdings LP", "ownership": 60, "country": "Bermuda"},
    {"name": "Atlantic Investments Trust", "ownership": 40, "country": "Jersey"}
  ]
}
```

**纯LLM判断**:
```
"公司注册在开曼群岛,股东为百慕大和泽西岛实体,
这些是知名离岸中心。需要补充UBO信息。"
置信度: 0.68
风险判断: 不确定
```

**Skills增强**:
```json
{
  "ubo_list": [],  // 未识别到UBO
  "evasion_risk": {
    "overall_risk": "critical",
    "indicators": [
      {
        "type": "multi_layer_offshore",
        "description": "检测到2层离岸架构,高概率用于隐藏UBO"
      },
      {
        "type": "unpenetrated_entities",
        "description": "2个法人实体未能穿透至自然人"
      }
    ]
  },
  "recommendations": [
    "要求提供穿透至自然人的股权结构图",
    "披露持股≥25%的所有最终受益人",
    "说明设立离岸架构的合法商业目的"
  ]
}
```

**混合决策**:
```
规则: 不通过(缺UBO信息) - 置信度0.95
Skills: 不通过(高规避风险) - 置信度0.92
LLM: 不通过(需补充信息) - 置信度0.68

权重融合: 0.95×0.5 + 0.92×0.4 + 0.68×0.1 = 0.901
最终决策: 不通过(置信度0.90)
```

---

## 六、最佳实践

### 1. 何时使用Skills?

| 场景 | 是否使用Skills | 理由 |
|-----|--------------|------|
| 制裁名单筛查 | ✅ 必须 | LLM无最新名单 |
| UBO穿透分析 | ✅ 必须 | 需要复杂计算 |
| 支付牌照验证 | ✅ 必须 | 需要API验证 |
| 数据合规检查 | ✅ 必须 | 需要法律知识 |
| 新兴业务风险 | ✅ 推荐 | LLM知识不足 |
| 简单格式验证 | ❌ 不需要 | 规则足够 |

### 2. Skills维护建议

```python
# 定期更新知识库
skill.update_knowledge_base()

# 定期校准阈值
skill.calibrate_thresholds(historical_cases)

# 监控Skill性能
skill_monitor.track_accuracy(skill_name)
```

### 3. 回退机制

```python
def execute_with_fallback(skill_name, audit_data):
    """带回退的技能执行"""
    try:
        result = skill.execute(audit_data)
        
        if result.get('error'):
            # 回退到规则验证
            return fallback_to_rules(audit_data)
        
        return result
    except Exception as e:
        # 记录错误并回退
        log_error(e)
        return fallback_to_rules(audit_data)
```

---

## 七、扩展指南

### 添加新Skill

```python
from skills import AuditSkill

class MyNewSkill(AuditSkill):
    def __init__(self):
        super().__init__(
            name="My New Skill",
            description="描述该技能的功能"
        )
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        # 加载专业知识库
        self.knowledge_base = {}
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        # 实现核心逻辑
        return {
            'risk_level': 'low',
            'recommendations': []
        }
```

### 注册到SkillManager

```python
# 在skill_manager.py中
from .my_new_skill import MyNewSkill

def _register_skills(self):
    skills = [
        SanctionsScreeningSkill(),
        UBOAnalysisSkill(),
        PaymentLicenseVerificationSkill(),
        DataComplianceSkill(),
        EmergingBusinessRiskSkill(),
        MyNewSkill()  # 添加新技能
    ]
```

---

**文档版本**: v1.0  
**更新日期**: 2026-03-21
