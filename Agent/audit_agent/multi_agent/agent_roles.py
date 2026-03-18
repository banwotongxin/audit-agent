"""
Agent角色定义

定义多Agent协作中的不同角色和能力。
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


class AgentRole(Enum):
    """Agent角色枚举"""
    COORDINATOR = "coordinator"              # 协调者
    FIELD_AUDITOR = "field_auditor"          # 字段审核员
    BUSINESS_AUDITOR = "business_auditor"    # 业务审核员
    RISK_AUDITOR = "risk_auditor"            # 风控审核员
    DOCUMENT_AUDITOR = "document_auditor"    # 文档审核员


@dataclass
class AgentCapability:
    """
    Agent能力定义
    
    定义每个Agent角色的专业能力、可用工具和负责规则。
    """
    role: AgentRole
    specializations: List[str]  # 专业领域
    tools: List[str]            # 可用工具
    rules: List[str]            # 负责规则
    priority: int               # 优先级（数字越小优先级越高）
    description: str = ""       # 角色描述


# 角色配置
ROLE_CAPABILITIES = {
    AgentRole.COORDINATOR: AgentCapability(
        role=AgentRole.COORDINATOR,
        specializations=["任务分配", "冲突解决", "结果汇总"],
        tools=["task_allocator", "result_aggregator", "conflict_resolver"],
        rules=[],
        priority=0,
        description="协调者Agent - 负责任务分配、结果汇总和冲突解决"
    ),
    
    AgentRole.FIELD_AUDITOR: AgentCapability(
        role=AgentRole.FIELD_AUDITOR,
        specializations=["字段验证", "格式检查", "基本规则审核"],
        tools=["query_rule", "validate_field", "format_checker"],
        rules=["field_level_rules"],
        priority=1,
        description="字段审核员 - 负责字段级别的验证和格式检查"
    ),
    
    AgentRole.BUSINESS_AUDITOR: AgentCapability(
        role=AgentRole.BUSINESS_AUDITOR,
        specializations=["业务逻辑验证", "跨字段验证", "业务规则审核"],
        tools=["query_business_rule", "validate_business", "cross_field_validator"],
        rules=["business_level_rules"],
        priority=2,
        description="业务审核员 - 负责业务逻辑和跨字段验证"
    ),
    
    AgentRole.RISK_AUDITOR: AgentCapability(
        role=AgentRole.RISK_AUDITOR,
        specializations=["风险评估", "黑名单检查", "风险规则审核"],
        tools=["query_risk_rule", "check_blacklist", "risk_assessment"],
        rules=["risk_level_rules"],
        priority=3,
        description="风控审核员 - 负责风险评估和安全检查"
    ),
    
    AgentRole.DOCUMENT_AUDITOR: AgentCapability(
        role=AgentRole.DOCUMENT_AUDITOR,
        specializations=["文档验证", "完整性检查", "材料审核"],
        tools=["check_document", "validate_completeness", "document_verifier"],
        rules=["document_rules"],
        priority=4,
        description="文档审核员 - 负责文档验证和材料完整性检查"
    )
}


def get_role_description(role: AgentRole) -> str:
    """
    获取角色描述
    
    Args:
        role: Agent角色
        
    Returns:
        角色描述字符串
    """
    capability = ROLE_CAPABILITIES.get(role)
    return capability.description if capability else "未知角色"


def get_role_tools(role: AgentRole) -> List[str]:
    """
    获取角色可用工具
    
    Args:
        role: Agent角色
        
    Returns:
        工具列表
    """
    capability = ROLE_CAPABILITIES.get(role)
    return capability.tools if capability else []


def get_role_priority(role: AgentRole) -> int:
    """
    获取角色优先级
    
    Args:
        role: Agent角色
        
    Returns:
        优先级数值
    """
    capability = ROLE_CAPABILITIES.get(role)
    return capability.priority if capability else 999


def is_coordinator(role: AgentRole) -> bool:
    """
    判断是否为协调者角色
    
    Args:
        role: Agent角色
        
    Returns:
        是否为协调者
    """
    return role == AgentRole.COORDINATOR


def get_all_worker_roles() -> List[AgentRole]:
    """
    获取所有工作Agent角色
    
    Returns:
        工作Agent角色列表
    """
    return [
        AgentRole.FIELD_AUDITOR,
        AgentRole.BUSINESS_AUDITOR,
        AgentRole.RISK_AUDITOR,
        AgentRole.DOCUMENT_AUDITOR
    ]
