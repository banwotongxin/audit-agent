"""
查询审核规则技能
"""

from typing import Any, Optional
from .base_skill import BaseSkill, SkillResult, SkillStatus

# 使用 TYPE_CHECKING 避免循环导入
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..knowledge_base import KnowledgeBaseManager


class QueryRuleSkill(BaseSkill):
    """查询审核规则技能"""
    
    def __init__(self, knowledge_base: Optional["KnowledgeBaseManager"] = None):
        """
        初始化技能
        
        Args:
            knowledge_base: 知识库管理器实例
        """
        super().__init__(
            name="query_audit_rule",
            description="从知识库查询字段的审核规则"
        )
        self.knowledge_base = knowledge_base
    
    def execute(self, field_name: str, *args, **kwargs) -> SkillResult:
        """
        执行查询审核规则
        
        Args:
            field_name: 字段名称
            **kwargs: 其他参数
            
        Returns:
            审核规则
        """
        try:
            if self.knowledge_base:
                # 从知识库查询规则
                rule = self.knowledge_base.query_rule(field_name)
                
                if rule:
                    return SkillResult(
                        status=SkillStatus.SUCCESS,
                        data=rule,
                        message=f"成功获取字段 {field_name} 的审核规则"
                    )
                else:
                    return SkillResult(
                        status=SkillStatus.FAILED,
                        data=None,
                        message=f"未找到字段 {field_name} 的审核规则",
                        error="Rule not found"
                    )
            else:
                # Mock数据（用于测试）
                mock_rule = self._get_mock_rule(field_name)
                
                return SkillResult(
                    status=SkillStatus.SUCCESS,
                    data=mock_rule,
                    message=f"成功获取字段 {field_name} 的审核规则(Mock)"
                )
        except Exception as e:
            return SkillResult(
                status=SkillStatus.FAILED,
                data=None,
                message=f"查询审核规则失败",
                error=str(e)
            )
    
    def _get_mock_rule(self, field_name: str) -> dict[str, Any]:
        """获取Mock规则（用于测试）"""
        mock_rules: dict[str, dict[str, Any]] = {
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
    
    def validate_params(self, field_name: str, *args, **kwargs) -> bool:
        """验证参数"""
        return field_name is not None and len(field_name) > 0
