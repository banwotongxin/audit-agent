"""
Rule基类 - 定义审核规则的基础接口
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class RuleType(Enum):
    """规则类型枚举"""
    FIELD = "field"  # 字段级规则
    BUSINESS = "business"  # 业务级规则
    RISK = "risk"  # 风控规则


class RulePriority(Enum):
    """规则优先级枚举"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class RuleBase:
    """规则基类"""
    rule_id: str
    field_name: str
    rule_type: RuleType
    validation: Dict[str, Any]
    error_message: str
    priority: RulePriority = RulePriority.MEDIUM
    description: str = ""
    enabled: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "rule_id": self.rule_id,
            "field_name": self.field_name,
            "rule_type": self.rule_type.value,
            "validation": self.validation,
            "error_message": self.error_message,
            "priority": self.priority.value,
            "description": self.description,
            "enabled": self.enabled
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RuleBase':
        """从字典创建"""
        data['rule_type'] = RuleType(data['rule_type'])
        data['priority'] = RulePriority(data['priority'])
        return cls(**data)
    
    def is_enabled(self) -> bool:
        """规则是否启用"""
        return self.enabled
    
    def __repr__(self) -> str:
        return f"Rule({self.rule_id}: {self.field_name}, {self.rule_type.value})"
