"""
字段验证工具 - LangChain Tool
"""

import re
from typing import Any, Dict, Optional
from langchain.tools import Tool


def validate_field_func(field_name: str,
                       field_value: Any,
                       rule: Dict[str, Any]) -> Dict[str, Any]:
    """
    验证字段值是否符合规则
    
    Args:
        field_name: 字段名称
        field_value: 字段值
        rule: 审核规则
        
    Returns:
        验证结果字典
    """
    result: Dict[str, Any] = {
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
        if not _validate_pattern(field_value, pattern):
            result['valid'] = False
            result['error_message'] = rule.get('error_message', '格式不正确')
            result['details']['pattern_mismatch'] = True
            return result
    
    # 3. 长度检查
    min_length = validation.get('min_length')
    max_length = validation.get('max_length')
    
    if min_length is not None or max_length is not None:
        length_check = _validate_length(field_value, min_length, max_length)
        if not length_check['valid']:
            result['valid'] = False
            result['error_message'] = length_check['error']
            return result
    
    # 4. 特殊项目检查（如经营范围）
    special_items = validation.get('special_items')
    if special_items and isinstance(field_value, list):
        warnings = _check_special_items(field_value, special_items)
        result['warnings'].extend(warnings)
    
    # 5. 数量检查（如经营范围项目数量）
    min_items = validation.get('min_items')
    max_items = validation.get('max_items')
    
    if (min_items is not None or max_items is not None) and isinstance(field_value, list):
        items_check = _validate_items(field_value, min_items, max_items)
        if not items_check['valid']:
            result['valid'] = False
            result['error_message'] = items_check['error']
            return result
    
    return result


def _validate_pattern(value: Any, pattern: str) -> bool:
    """验证模式匹配"""
    try:
        if not isinstance(value, str):
            value = str(value)
        return bool(re.match(pattern, value))
    except Exception:
        return False


def _validate_length(value: Any, min_length: Optional[int], max_length: Optional[int]) -> Dict[str, Any]:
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


def _validate_items(items: list, min_items: Optional[int], max_items: Optional[int]) -> Dict[str, Any]:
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


def _check_special_items(items: list, special_items: Dict[str, str]) -> list:
    """检查特殊项目"""
    warnings = []
    for item in items:
        if item in special_items:
            warnings.append(f"{item}: {special_items[item]}")
    return warnings


# 创建LangChain Tool
validate_tool = Tool(
    name="validate_field",
    description="验证字段值是否符合规则",
    func=lambda **kwargs: validate_field_func(**kwargs)
)
