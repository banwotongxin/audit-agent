"""
审核Agent配置文件
"""

from typing import Dict, Any

class AuditConfig:
    """审核Agent配置类"""
    
    # Agent配置
    AGENT_CONFIG = {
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
    MCP_CONFIG = {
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
    
    @classmethod
    def get_config(cls, key: str, default: Any = None) -> Any:
        """获取配置项"""
        for config_dict in [cls.AGENT_CONFIG, cls.KNOWLEDGE_BASE_CONFIG, cls.MCP_CONFIG]:
            if key in config_dict:
                return config_dict[key]
        return default
