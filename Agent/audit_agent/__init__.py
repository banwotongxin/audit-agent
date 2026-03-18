"""
审核Agent系统 - 基于LangGraph的智能审核系统

提供多个版本的Agent:
1. AuditAgent (原版): 基于传统方法的审核Agent
2. AuditAgentLangGraph (新版): 基于LangGraph的审核Agent (推荐)
3. AuditAgentLLM (优化版): LLM增强的审核Agent (最新)

新版本特性:
- 使用LangGraph StateGraph构建工作流
- 类型安全的状态管理
- 可视化的审核流程
- 内置记忆系统支持
- LLM推理能力集成
- 并行处理优化
- 多Agent协作支持
"""

# 导入原版Agent（向后兼容）
from .agent import AuditAgent as AuditAgentLegacy
from .config import AuditConfig

# 导入LangGraph版本
from .agent_langgraph import AuditAgent as AuditAgentLangGraph

# 导入LLM增强版本
from .agent_llm import AuditAgentLLM

# 状态管理
from .state import AuditState, create_initial_state

# LLM相关
from .llm_provider import (
    LLMProvider,
    LLMManager,
    LLMConfig,
    create_llm_provider
)

# 决策引擎
from .engines import HybridDecisionEngine, DecisionSource

# 版本信息
__version__ = "2.1.0"
__author__ = "AUDIT_AGENT Team"

# 默认导出LangGraph版本
AuditAgent = AuditAgentLangGraph

__all__ = [
    # 主要导出
    "AuditAgent",  # 默认使用LangGraph版本
    "AuditAgentLangGraph",  # 明确指定LangGraph版本
    "AuditAgentLLM",  # LLM增强版本
    "AuditAgentLegacy",  # 原版，向后兼容
    
    # 配置
    "AuditConfig",
    
    # 状态管理
    "AuditState",
    "create_initial_state",
    
    # LLM相关
    "LLMProvider",
    "LLMManager",
    "LLMConfig",
    "create_llm_provider",
    
    # 决策引擎
    "HybridDecisionEngine",
    "DecisionSource",
]

# 使用提示
print(f"""
审核Agent系统 v{__version__} 已加载
- 默认使用LangGraph版本（推荐）
- 使用 AuditAgentLLM 启用LLM增强功能
- 使用 AuditAgentLegacy 访问原版
- 使用 AuditAgentLangGraph 显式使用LangGraph版本

优化功能:
✓ LLM推理集成
✓ 并行处理优化
✓ 多Agent协作
✓ 混合决策引擎
""")
