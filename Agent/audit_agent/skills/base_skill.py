"""
Skill基类 - 定义审核技能的基接口
"""

from abc import ABC, abstractmethod
from typing import Any, Optional
from dataclasses import dataclass
from enum import Enum


class SkillStatus(Enum):
    """技能执行状态"""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"


@dataclass
class SkillResult:
    """技能执行结果"""
    status: SkillStatus
    data: Any
    message: str = ""
    error: Optional[str] = None
    
    def is_success(self) -> bool:
        """是否成功"""
        return self.status == SkillStatus.SUCCESS
    
    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return {
            "status": self.status.value,
            "data": self.data,
            "message": self.message,
            "error": self.error
        }


class BaseSkill(ABC):
    """技能基类"""
    
    def __init__(self, name: str, description: str = ""):
        """
        初始化技能
        
        Args:
            name: 技能名称
            description: 技能描述
        """
        self.name = name
        self.description = description
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> SkillResult:
        """
        执行技能
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            技能执行结果
        """
        pass
    
    def validate_params(self, *args, **kwargs) -> bool:
        """
        验证参数
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            参数是否有效
        """
        return True
    
    def get_info(self) -> dict[str, str]:
        """获取技能信息"""
        return {
            "name": self.name,
            "description": self.description
        }
    
    def __repr__(self) -> str:
        return f"Skill({self.name})"
