"""
审核Agent配置文件
"""

from typing import Dict, Any

class AuditConfig:
    """审核Agent配置类"""
    
    # Agent配置
    AGENT_CONFIG: dict[str, int | float] = {
        "max_memories": 500,  # 最大记忆数量
        "thinking_max_iterations": 5,  # Thinking & Self-Reflection最大迭代次数
        "confidence_threshold": 0.85,  # 置信度阈值
    }
    
    # 知识库配置
    KNOWLEDGE_BASE_CONFIG = {
        "rules_file": "audit_rules.json",
        "cache_size": 100,
        "enable_auto_update": True
    }
    
    # MCP配置
    MCP_CONFIG: dict[str, str | int] = {
        "server_url": "http://localhost:8080/mcp",
        "timeout": 30,
        "retry_times": 3,
        "retry_delay": 1
    }
    
    # 审核状态
    AUDIT_STATUS = {
        "PASS": "通过",
        "FAIL": "不通过",
        "NEED_SUPPLEMENT": "需补充材料",
        "PENDING": "待审核",
        "ERROR": "审核异常"
    }
    
    # 风险等级
    RISK_LEVELS = {
        "low": "低风险",
        "medium": "中风险",
        "high": "高风险",
        "critical": "极高风险"
    }
    
    # 字段优先级
    FIELD_PRIORITY = {
        "high": 1,
        "medium": 2,
        "low": 3
    }
    
    # LLM配置
    LLM_CONFIG = {
        "default_provider": "mock",  # 默认使用mock提供者（用于测试）
        "openai": {
            "model": "gpt-4-turbo-preview",
            "temperature": 0.0,
            "max_tokens": 2000
        },
        "anthropic": {
            "model": "claude-3-opus-20240229",
            "temperature": 0.0
        },
        "fallback_provider": "anthropic",
        "cache_enabled": True,
        "cache_ttl": 3600
    }
    
    # 混合决策配置
    HYBRID_DECISION_CONFIG = {
        "rule_weight": 0.6,           # 规则权重
        "llm_weight": 0.4,            # LLM权重
        "confidence_threshold": 0.85,  # 置信度阈值
        "enable_llm_fallback": True    # 启用LLM回退
    }
    
    # 并行处理配置
    PARALLEL_CONFIG = {
        "max_workers": 4,             # 最大并行工作线程数
        "batch_size": 10,             # 批量处理大小
        "timeout": 30,                # 超时时间（秒）
        "retry_times": 2,             # 重试次数
        "enable_parallel_fields": True  # 启用字段级别并行
    }
    
    @classmethod
    def get_config(cls, key: str, default: Any = None) -> Any:
        """获取配置项"""
        for config_dict in [
            cls.AGENT_CONFIG, 
            cls.KNOWLEDGE_BASE_CONFIG, 
            cls.MCP_CONFIG,
            cls.LLM_CONFIG,
            cls.HYBRID_DECISION_CONFIG,
            cls.PARALLEL_CONFIG
        ]:
            if key in config_dict:
                return config_dict[key]
        return default
