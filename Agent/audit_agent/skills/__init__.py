"""
审核技能包 - 解决复杂审核规则的LLM知识局限性

针对境外支付审核中的高风险、复杂规则,提供专业的技能支持
"""

from typing import Dict, Any, List
from abc import ABC, abstractmethod


class AuditSkill(ABC):
    """审核技能基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.knowledge_base = {}
        self.api_connectors = {}
    
    @abstractmethod
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行技能"""
        pass
    
    @abstractmethod
    def load_knowledge_base(self):
        """加载知识库"""
        pass
    
    def validate_input(self, audit_data: Dict[str, Any], required_fields: List[str]) -> bool:
        """验证输入数据完整性"""
        return all(field in audit_data for field in required_fields)


# 导出所有技能
__all__ = [
    'AuditSkill',
    'SanctionsScreeningSkill',
    'UBOAnalysisSkill',
    'PaymentLicenseVerificationSkill',
    'DataComplianceSkill',
    'PEPIdentificationSkill',
    'IndustryRiskSkill',
    'EmergingBusinessRiskSkill'
]
