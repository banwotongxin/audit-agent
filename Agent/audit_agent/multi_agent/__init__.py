"""
多Agent协作模块

提供多Agent协作审核能力，支持不同专业领域的Agent协同工作。
"""

from .agent_roles import (
    AgentRole,
    AgentCapability,
    ROLE_CAPABILITIES
)
from .coordinator_agent import CoordinatorAgent
from .worker_agents import (
    BaseWorkerAgent,
    FieldAuditorAgent,
    BusinessAuditorAgent,
    RiskAuditorAgent,
    DocumentAuditorAgent
)
from .consensus_engine import ConsensusEngine, ConsensusStrategy

__all__ = [
    # 角色
    'AgentRole',
    'AgentCapability',
    'ROLE_CAPABILITIES',
    
    # 协调者
    'CoordinatorAgent',
    
    # 工作Agent
    'BaseWorkerAgent',
    'FieldAuditorAgent',
    'BusinessAuditorAgent',
    'RiskAuditorAgent',
    'DocumentAuditorAgent',
    
    # 共识引擎
    'ConsensusEngine',
    'ConsensusStrategy'
]
