"""
业务级规则 - 多字段关联的业务逻辑规则
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from .rule_base import RuleBase, RuleType, RulePriority


@dataclass
class BusinessRule(RuleBase):
    """业务级规则"""
    
    def __init__(self,
                 rule_id: str,
                 field_name: str,
                 validation: Dict[str, Any],
                 error_message: str,
                 priority: RulePriority = RulePriority.MEDIUM,
                 description: str = "",
                 enabled: bool = True,
                 related_fields: List[str] = None):
        """
        初始化业务规则
        
        Args:
            rule_id: 规则ID
            field_name: 主要字段名称
            validation: 验证规则字典
            error_message: 错误消息
            priority: 优先级
            description: 描述
            enabled: 是否启用
            related_fields: 相关字段列表
        """
        super().__init__(
            rule_id=rule_id,
            field_name=field_name,
            rule_type=RuleType.BUSINESS,
            validation=validation,
            error_message=error_message,
            priority=priority,
            description=description,
            enabled=enabled
        )
        self.related_fields = related_fields or []
    
    def validate(self, value: Any, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        验证业务规则
        
        Args:
            value: 字段值
            context: 上下文信息（包含其他相关字段的值）
            
        Returns:
            验证结果字典
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        context = context or {}
        
        # 检查项目数量
        if 'min_items' in self.validation or 'max_items' in self.validation:
            if isinstance(value, list):
                count = len(value)
                if 'min_items' in self.validation and count < self.validation['min_items']:
                    result['valid'] = False
                    result['errors'].append(f"项目数量不足，最少需要{self.validation['min_items']}项")
                if 'max_items' in self.validation and count > self.validation['max_items']:
                    result['valid'] = False
                    result['errors'].append(f"项目数量超出，最多允许{self.validation['max_items']}项")
        
        # 检查特殊项目
        if 'special_items' in self.validation and isinstance(value, list):
            special_items = self.validation['special_items']
            for item in value:
                if item in special_items:
                    result['warnings'].append(f"{item}: {special_items[item]}")
        
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data['related_fields'] = self.related_fields
        return data
