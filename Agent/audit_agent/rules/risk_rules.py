"""
风控规则 - 风险评估相关规则
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from .rule_base import RuleBase, RuleType, RulePriority


@dataclass
class RiskRule(RuleBase):
    """风控规则"""
    
    def __init__(self,
                 rule_id: str,
                 field_name: str,
                 validation: Dict[str, Any],
                 error_message: str,
                 priority: RulePriority = RulePriority.HIGH,
                 description: str = "",
                 enabled: bool = True,
                 risk_score: float = 0.5,
                 risk_indicators: List[str] = None):
        """
        初始化风控规则
        
        Args:
            rule_id: 规则ID
            field_name: 字段名称
            validation: 验证规则字典
            error_message: 错误消息
            priority: 优先级
            description: 描述
            enabled: 是否启用
            risk_score: 风险分数 (0-1)
            risk_indicators: 风险指标列表
        """
        super().__init__(
            rule_id=rule_id,
            field_name=field_name,
            rule_type=RuleType.RISK,
            validation=validation,
            error_message=error_message,
            priority=priority,
            description=description,
            enabled=enabled
        )
        self.risk_score = risk_score
        self.risk_indicators = risk_indicators or []
    
    def validate(self, value: Any, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        验证风控规则
        
        Args:
            value: 字段值
            context: 上下文信息
            
        Returns:
            验证结果字典
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "risk_score": 0.0,
            "risk_indicators": []
        }
        
        context = context or {}
        
        # 检查黑名单
        if 'blacklist' in self.validation:
            if value in self.validation['blacklist']:
                result['valid'] = False
                result['errors'].append(self.error_message)
                result['risk_score'] = self.risk_score
                result['risk_indicators'].append(f"在黑名单中: {value}")
        
        # 检查关键词
        if 'keywords' in self.validation and isinstance(value, str):
            for keyword in self.validation['keywords']:
                if keyword in value:
                    result['warnings'].append(f"包含风险关键词: {keyword}")
                    result['risk_score'] = max(result['risk_score'], self.risk_score * 0.5)
        
        # 检查异常模式
        if 'anomaly_patterns' in self.validation and isinstance(value, str):
            import re
            for pattern in self.validation['anomaly_patterns']:
                if re.search(pattern, value):
                    result['warnings'].append(f"匹配异常模式")
                    result['risk_indicators'].append(f"异常模式: {pattern}")
        
        return result
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = super().to_dict()
        data['risk_score'] = self.risk_score
        data['risk_indicators'] = self.risk_indicators
        return data
