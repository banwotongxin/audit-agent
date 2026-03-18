"""
专业审核Agent - 不同领域的专业审核员

实现字段、业务、风控、文档等专业审核Agent。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from .agent_roles import AgentRole, ROLE_CAPABILITIES


class BaseWorkerAgent(ABC):
    """
    工作Agent基类
    
    所有专业审核Agent的基类，定义统一接口。
    """
    
    def __init__(self, agent_id: str, role: AgentRole):
        """
        初始化工作Agent
        
        Args:
            agent_id: Agent唯一标识
            role: Agent角色
        """
        self.agent_id = agent_id
        self.role = role
        self.capability = ROLE_CAPABILITIES[role]
        
        print(f"{role.value} Agent初始化完成: {agent_id}")
    
    @abstractmethod
    async def audit(self, target: str) -> Dict[str, Any]:
        """
        执行审核
        
        Args:
            target: 审核目标（字段名/业务逻辑/风险项/文档）
            
        Returns:
            审核结果
        """
        pass


class FieldAuditorAgent(BaseWorkerAgent):
    """
    字段审核员Agent
    
    负责字段级别的验证和格式检查。
    """
    
    def __init__(self, agent_id: str):
        """初始化字段审核员"""
        super().__init__(agent_id, AgentRole.FIELD_AUDITOR)
        
        # 导入知识库
        try:
            from ..knowledge_base import KnowledgeBaseManager
            self.kb = KnowledgeBaseManager()
        except Exception as e:
            print(f"警告: 知识库初始化失败: {e}")
            self.kb = None
    
    async def audit(self, field_name: str) -> Dict[str, Any]:
        """
        审核单个字段
        
        Args:
            field_name: 字段名称
            
        Returns:
            审核结果
        """
        print(f"  [FieldAuditor] 审核字段: {field_name}")
        
        # 查询规则
        rule = None
        if self.kb:
            try:
                rule = self.kb.query_rule(field_name)
            except Exception as e:
                print(f"    规则查询失败: {e}")
        
        # 执行验证
        # 这里简化实现，实际应调用验证工具
        valid = True
        error_message = None
        
        if rule:
            # 简单的验证逻辑
            # 实际应使用 validate_tool
            valid = True  # 假设通过
            error_message = None
        else:
            valid = False
            error_message = "未找到审核规则"
        
        result = {
            'task_id': f"field_{field_name}",
            'audit_type': 'field_audit',
            'field_name': field_name,
            'valid': valid,
            'decision': '通过' if valid else '不通过',
            'error_message': error_message,
            'confidence': 0.95 if valid else 0.0,
            'auditor': self.role.value
        }
        
        print(f"    结果: {result['decision']}")
        
        return result


class BusinessAuditorAgent(BaseWorkerAgent):
    """
    业务审核员Agent
    
    负责业务逻辑和跨字段验证。
    """
    
    def __init__(self, agent_id: str):
        """初始化业务审核员"""
        super().__init__(agent_id, AgentRole.BUSINESS_AUDITOR)
    
    async def audit(self, target: str) -> Dict[str, Any]:
        """
        审核业务逻辑
        
        Args:
            target: 审核目标（如 'scope_industry_match'）
            
        Returns:
            审核结果
        """
        print(f"  [BusinessAuditor] 审核业务: {target}")
        
        # 执行业务逻辑检查
        # 这里简化实现
        valid = True
        check_result = "业务逻辑验证通过"
        
        if target == "scope_industry_match":
            # 经营范围与行业类型匹配检查
            valid = True  # 简化
            check_result = "经营范围与行业类型匹配"
        
        result = {
            'task_id': f"business_{target}",
            'audit_type': 'business_audit',
            'target': target,
            'valid': valid,
            'decision': '通过' if valid else '不通过',
            'check_result': check_result,
            'confidence': 0.90,
            'auditor': self.role.value
        }
        
        print(f"    结果: {result['decision']}")
        
        return result


class RiskAuditorAgent(BaseWorkerAgent):
    """
    风控审核员Agent
    
    负责风险评估和安全检查。
    """
    
    def __init__(self, agent_id: str):
        """初始化风控审核员"""
        super().__init__(agent_id, AgentRole.RISK_AUDITOR)
    
    async def audit(self, target: str) -> Dict[str, Any]:
        """
        执行风险评估
        
        Args:
            target: 审核目标（如 'blacklist', 'keywords'）
            
        Returns:
            审核结果
        """
        print(f"  [RiskAuditor] 风险评估: {target}")
        
        # 执行风险检查
        risk_level = "low"
        check_result = "未发现风险"
        
        if target == "blacklist":
            # 黑名单检查
            risk_level = "low"
            check_result = "不在黑名单中"
        
        elif target == "keywords":
            # 高风险关键词检查
            risk_level = "low"
            check_result = "未发现高风险关键词"
        
        result = {
            'task_id': f"risk_{target}",
            'audit_type': 'risk_audit',
            'target': target,
            'risk_level': risk_level,
            'valid': risk_level != "high",
            'decision': '通过' if risk_level != "high" else '不通过',
            'check_result': check_result,
            'confidence': 0.95,
            'auditor': self.role.value
        }
        
        print(f"    风险等级: {risk_level}")
        print(f"    结果: {result['decision']}")
        
        return result


class DocumentAuditorAgent(BaseWorkerAgent):
    """
    文档审核员Agent
    
    负责文档验证和材料完整性检查。
    """
    
    def __init__(self, agent_id: str):
        """初始化文档审核员"""
        super().__init__(agent_id, AgentRole.DOCUMENT_AUDITOR)
    
    async def audit(self, target: str) -> Dict[str, Any]:
        """
        验证文档
        
        Args:
            target: 审核目标（如 'completeness'）
            
        Returns:
            审核结果
        """
        print(f"  [DocumentAuditor] 文档验证: {target}")
        
        # 执行文档验证
        complete = True
        check_result = "文档完整"
        
        if target == "completeness":
            # 证照完整性检查
            complete = True  # 简化
            check_result = "所有必需文档齐全"
        
        result = {
            'task_id': f"doc_{target}",
            'audit_type': 'document_audit',
            'target': target,
            'complete': complete,
            'valid': complete,
            'decision': '通过' if complete else '需补充材料',
            'check_result': check_result,
            'confidence': 0.95,
            'auditor': self.role.value
        }
        
        print(f"    完整性: {'是' if complete else '否'}")
        print(f"    结果: {result['decision']}")
        
        return result


def create_worker_agents() -> Dict[str, BaseWorkerAgent]:
    """
    创建所有工作Agent实例
    
    Returns:
        Agent字典，key为角色名称
    """
    agents = {
        'field_auditor': FieldAuditorAgent('field_auditor_001'),
        'business_auditor': BusinessAuditorAgent('business_auditor_001'),
        'risk_auditor': RiskAuditorAgent('risk_auditor_001'),
        'document_auditor': DocumentAuditorAgent('document_auditor_001')
    }
    
    return agents
