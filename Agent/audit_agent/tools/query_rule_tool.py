"""
查询审核规则工具 - LangChain Tool
"""

from typing import Dict, Any, Optional
from langchain.tools import Tool
from ..knowledge_base import KnowledgeBaseManager


def query_rule_func(field_name: str,
                    knowledge_base: Optional[KnowledgeBaseManager] = None) -> Dict[str, Any]:
    """
    查询字段的审核规则
    
    Args:
        field_name: 字段名称
        knowledge_base: 知识库管理器实例（可选）
        
    Returns:
        审核规则字典
    """
    # 如果有知识库，从知识库查询
    if knowledge_base:
        rule = knowledge_base.query_rule(field_name)
        if rule:
            return rule
    
    # 否则返回Mock规则
    mock_rules: Dict[str, Dict[str, Any]] = {
        "营业执照号": {
            "rule_id": "RULE_001",
            "field_name": "营业执照号",
            "rule_type": "field",
            "validation": {
                "pattern": "^[0-9A-Z]{18}$",
                "required": True,
                "description": "统一社会信用代码,18位"
            },
            "error_message": "营业执照号格式不正确",
            "priority": "high"
        },
        "法人姓名": {
            "rule_id": "RULE_002",
            "field_name": "法人姓名",
            "rule_type": "field",
            "validation": {
                "min_length": 2,
                "max_length": 50,
                "required": True,
                "pattern": "^[\\u4e00-\\u9fa5a-zA-Z·.]+$"
            },
            "error_message": "法人姓名格式不正确",
            "priority": "high"
        },
        "经营范围": {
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
        },
        "注册地址": {
            "rule_id": "RULE_004",
            "field_name": "注册地址",
            "rule_type": "field",
            "validation": {
                "min_length": 10,
                "max_length": 200,
                "required": True
            },
            "error_message": "注册地址格式不正确",
            "priority": "high"
        },
        "联系电话": {
            "rule_id": "RULE_005",
            "field_name": "联系电话",
            "rule_type": "field",
            "validation": {
                "pattern": "^1[3-9]\\d{9}$",
                "required": True
            },
            "error_message": "联系电话格式不正确",
            "priority": "high"
        }
    }
    
    return mock_rules.get(field_name, {
        "rule_id": "RULE_DEFAULT",
        "field_name": field_name,
        "rule_type": "field",
        "validation": {
            "required": True
        },
        "error_message": "默认验证规则",
        "priority": "low"
    })


# 创建全局知识库
_knowledge_base: Optional[KnowledgeBaseManager] = None


def set_knowledge_base(kb: Optional[KnowledgeBaseManager]):
    """设置全局知识库"""
    global _knowledge_base
    _knowledge_base = kb


def _query_rule_wrapper(field_name: str) -> Dict[str, Any]:
    """包装函数，使用全局知识库"""
    return query_rule_func(field_name, _knowledge_base)


# 创建LangChain Tool
query_rule_tool = Tool(
    name="query_audit_rule",
    description="从知识库查询字段的审核规则",
    func=_query_rule_wrapper
)
