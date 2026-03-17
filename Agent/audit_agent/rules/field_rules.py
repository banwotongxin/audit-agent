"""
字段级规则 - 针对单个字段的验证规则
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from .rule_base import RuleBase, RuleType, RulePriority


@dataclass
class FieldRule(RuleBase):
    """字段级规则"""
    
    def __init__(self,
                 rule_id: str,
                 field_name: str,
                 validation: Dict[str, Any],
                 error_message: str,
                 priority: RulePriority = RulePriority.MEDIUM,
                 description: str = "",
                 enabled: bool = True):
        """
        初始化字段规则
        
        Args:
            rule_id: 规则ID
            field_name: 字段名称
            validation: 验证规则字典，包含pattern、required、min_length、max_length等
            error_message: 错误消息
            priority: 优先级
            description: 描述
            enabled: 是否启用
        """
        super().__init__(
            rule_id=rule_id,
            field_name=field_name,
            rule_type=RuleType.FIELD,
            validation=validation,
            error_message=error_message,
            priority=priority,
            description=description,
            enabled=enabled
        )
    
    def validate(self, value: Any) -> Dict[str, Any]:
        """
        验证字段值
        
        Args:
            value: 字段值
            
        Returns:
            验证结果字典
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # 检查必填
        if self.validation.get('required', False):
            if value is None or value == '':
                result['valid'] = False
                result['errors'].append(self.error_message)
                return result
        
        # 如果值为空且非必填，返回成功
        if value is None or value == '':
            return result
        
        # 检查格式
        if 'pattern' in self.validation:
            import re
            if not re.match(self.validation['pattern'], str(value)):
                result['valid'] = False
                result['errors'].append(self.error_message)
        
        # 检查长度
        if 'min_length' in self.validation or 'max_length' in self.validation:
            length = len(str(value))
            if 'min_length' in self.validation and length < self.validation['min_length']:
                result['valid'] = False
                result['errors'].append(f"长度不足，最少需要{self.validation['min_length']}个字符")
            if 'max_length' in self.validation and length > self.validation['max_length']:
                result['valid'] = False
                result['errors'].append(f"长度超出，最多允许{self.validation['max_length']}个字符")
        
        return result
