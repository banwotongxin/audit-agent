"""
字段验证技能
"""

import re
from typing import Any, Optional
from .base_skill import BaseSkill, SkillResult, SkillStatus


class ValidateSkill(BaseSkill):
    """字段验证技能"""
    
    def __init__(self):
        """初始化技能"""
        super().__init__(
            name="validate_field",
            description="验证字段值是否符合规则"
        )
    
    def execute(self,
                field_name: str,
                field_value: Any,
                rule: dict[str, Any],
                *args,
                **kwargs) -> SkillResult:
        """
        执行字段验证
        
        Args:
            field_name: 字段名称
            field_value: 字段值
            rule: 审核规则
            **kwargs: 其他参数
            
        Returns:
            验证结果
        """
        try:
            validation_result = self._validate(field_name, field_value, rule)
            
            if validation_result['valid']:
                return SkillResult(
                    status=SkillStatus.SUCCESS,
                    data=validation_result,
                    message=f"字段 {field_name} 验证通过"
                )
            else:
                return SkillResult(
                    status=SkillStatus.FAILED,
                    data=validation_result,
                    message=f"字段 {field_name} 验证失败",
                    error=validation_result.get('error_message', '未知错误')
                )
        except Exception as e:
            return SkillResult(
                status=SkillStatus.FAILED,
                data=None,
                message=f"验证过程发生异常",
                error=str(e)
            )
    
    def _validate(self, field_name: str, field_value: Any, rule: dict[str, Any]) -> dict[str, Any]:
        """
        执行验证逻辑
        
        Args:
            field_name: 字段名称
            field_value: 字段值
            rule: 审核规则
            
        Returns:
            验证结果字典
        """
        result: dict[str, Any] = {
            "valid": True,
            "field_name": field_name,
            "field_value": field_value,
            "rule_id": rule.get('rule_id'),
            "error_message": None,
            "warnings": [],
            "details": {}
        }
        
        validation = rule.get('validation', {})
        
        # 1. 检查必填
        if validation.get('required', False):
            if field_value is None or field_value == '':
                result['valid'] = False
                result['error_message'] = f"{field_name}为必填字段"
                return result
        
        # 如果字段为空且非必填，直接返回成功
        if field_value is None or field_value == '':
            return result
        
        # 2. 模式匹配（正则）
        pattern = validation.get('pattern')
        if pattern:
            if not self._validate_pattern(field_value, pattern):
                result['valid'] = False
                result['error_message'] = rule.get('error_message', '格式不正确')
                result['details']['pattern_mismatch'] = True
                return result
        
        # 3. 长度检查
        min_length = validation.get('min_length')
        max_length = validation.get('max_length')
        
        if min_length is not None or max_length is not None:
            length_check = self._validate_length(field_value, min_length, max_length)
            if not length_check['valid']:
                result['valid'] = False
                result['error_message'] = length_check['error']
                return result
        
        # 4. 特殊项目检查（如经营范围）
        special_items = validation.get('special_items')
        if special_items and isinstance(field_value, list):
            warnings = self._check_special_items(field_value, special_items)
            result['warnings'].extend(warnings)
        
        # 5. 数量检查（如经营范围项目数量）
        min_items = validation.get('min_items')
        max_items = validation.get('max_items')
        
        if (min_items is not None or max_items is not None) and isinstance(field_value, list):
            items_check = self._validate_items(field_value, min_items, max_items)
            if not items_check['valid']:
                result['valid'] = False
                result['error_message'] = items_check['error']
                return result
        
        return result
    
    def _validate_pattern(self, value: Any, pattern: str) -> bool:
        """验证模式匹配"""
        try:
            if not isinstance(value, str):
                value = str(value)
            return bool(re.match(pattern, value))
        except Exception:
            return False
    
    def _validate_length(self, value: Any, min_length: Optional[int], max_length: Optional[int]) -> dict[str, Any]:
        """验证长度"""
        if not isinstance(value, str):
            value = str(value)
        
        length = len(value)
        
        if min_length is not None and length < min_length:
            return {
                "valid": False,
                "error": f"长度不足,最少需要{min_length}个字符"
            }
        
        if max_length is not None and length > max_length:
            return {
                "valid": False,
                "error": f"长度超出,最多允许{max_length}个字符"
            }
        
        return {"valid": True}
    
    def _validate_items(self, items: list, min_items: Optional[int], max_items: Optional[int]) -> dict[str, Any]:
        """验证项目数量"""
        count = len(items)
        
        if min_items is not None and count < min_items:
            return {
                "valid": False,
                "error": f"项目数量不足,最少需要{min_items}项"
            }
        
        if max_items is not None and count > max_items:
            return {
                "valid": False,
                "error": f"项目数量超出,最多允许{max_items}项"
            }
        
        return {"valid": True}
    
    def _check_special_items(self, items: list, special_items: dict[str, str]) -> list[str]:
        """检查特殊项目"""
        warnings: list[str] = []
        for item in items:
            if item in special_items:
                warnings.append(f"{item}: {special_items[item]}")
        return warnings
    
    def validate_params(self, field_name: str, field_value: Any, rule: dict[str, Any], *args, **kwargs) -> bool:
        """验证参数"""
        return field_name is not None and rule is not None
