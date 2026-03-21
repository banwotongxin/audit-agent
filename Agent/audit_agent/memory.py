"""
审核Agent记忆系统 - 继承并扩展cyber_town的Memory系统
"""

import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict, field


@dataclass
class AuditMemoryItem:
    """审核记忆项数据结构"""
    content: str  # 记忆内容
    timestamp: float  # 时间戳
    field_name: Optional[str] = None  # 审核字段
    audit_result: Optional[str] = None  # 审核结果
    importance: float = 0.5  # 重要性评分 (0-1)
    thinking_process: List[str] = field(default_factory=list)  # 思考过程
    reflections: List[str] = field(default_factory=list)  # 反思过程
    metadata: Dict[str, Any] = field(default_factory=dict)  # 额外元数据

    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'AuditMemoryItem':
        """从字典创建"""
        return cls(**data)


class AuditMemory:
    """审核Agent记忆系统"""

    def __init__(self, max_memories: int = 500) -> None:
        """
        初始化记忆系统

        Args:
            max_memories: 最大记忆数量
        """
        self.memories: List[AuditMemoryItem] = []
        self.max_memories = max_memories

    def add_memory(self,
                   content: str,
                   field_name: Optional[str] = None,
                   audit_result: Optional[str] = None,
                   importance: float = 0.5,
                   thinking_process: List[str] = None,
                   reflections: List[str] = None,
                   metadata: Dict[str, Any] = None) -> AuditMemoryItem:
        """
        添加审核记忆

        Args:
            content: 记忆内容
            field_name: 审核字段
            audit_result: 审核结果
            importance: 重要性评分
            thinking_process: 思考过程
            reflections: 反思过程
            metadata: 额外元数据

        Returns:
            创建的记忆项
        """
        if thinking_process is None:
            thinking_process = []
        if reflections is None:
            reflections = []
        if metadata is None:
            metadata = {}

        memory = AuditMemoryItem(
            content=content,
            timestamp=time.time(),
            field_name=field_name,
            audit_result=audit_result,
            importance=importance,
            thinking_process=thinking_process,
            reflections=reflections,
            metadata=metadata
        )

        self.memories.append(memory)

        # 如果超过最大记忆数量,移除最不重要或最旧的记忆
        if len(self.memories) > self.max_memories:
            self._cleanup_memories()

        return memory

    def _cleanup_memories(self):
        """清理记忆,保留重要的"""
        # 按重要性和时间排序
        self.memories.sort(
            key=lambda m: (m.importance, m.timestamp),
            reverse=True
        )
        # 保留最重要的记忆
        self.memories = self.memories[:self.max_memories]

    def get_recent_memories(self, n: int = 10) -> List[AuditMemoryItem]:
        """获取最近的记忆"""
        return self.memories[-n:] if self.memories else []

    def get_important_memories(self, threshold: float = 0.7) -> List[AuditMemoryItem]:
        """获取重要的记忆"""
        return [m for m in self.memories if m.importance >= threshold]

    def get_memories_by_field(self, field_name: str) -> List[AuditMemoryItem]:
        """获取指定字段的审核记忆"""
        return [m for m in self.memories if m.field_name == field_name]

    def get_memories_by_result(self, audit_result: str) -> List[AuditMemoryItem]:
        """获取特定审核结果的记忆"""
        return [m for m in self.memories if m.audit_result == audit_result]

    def search_memories(self, query: str) -> List[AuditMemoryItem]:
        """搜索记忆"""
        query_lower = query.lower()
        return [
            m for m in self.memories
            if query_lower in m.content.lower()
        ]

    def get_memory_summary(self, n: int = 5) -> str:
        """获取记忆摘要"""
        important = self.get_important_memories()
        if len(important) >= n:
            selected = important[:n]
        else:
            # 补充最近的记忆
            recent = self.get_recent_memories(n - len(important))
            selected = important + recent

        summary = "\n".join([
            f"- [{m.field_name}] {m.content} (结果: {m.audit_result}, 重要性: {m.importance:.2f})"
            for m in selected
        ])
        return summary

    def reflect_on_audit_history(self) -> str:
        """反思审核历史,生成高层次推论"""
        important_memories = self.get_important_memories(0.6)

        if len(important_memories) < 3:
            return "审核经验还不够丰富,无法进行深入反思。"

        # 分析审核结果分布
        results = [m.audit_result for m in important_memories if m.audit_result]
        result_count = {}
        for result in results:
            result_count[result] = result_count.get(result, 0) + 1

        # 分析常见问题字段
        fields = [m.field_name for m in important_memories if m.field_name]
        field_count = {}
        for field in fields:
            field_count[field] = field_count.get(field, 0) + 1

        reflection_parts = []

        if result_count:
            dominant_result = max(result_count, key=result_count.get)
            reflection_parts.append(f"最常见的审核结果是{dominant_result}")

        if field_count:
            frequent_field = max(field_count, key=field_count.get)
            reflection_parts.append(f"最常审核的字段是{frequent_field}")

        if len(important_memories) > 5:
            reflection_parts.append("积累了丰富的审核经验")

        return "。".join(reflection_parts) + "。"

    def clear(self):
        """清空记忆"""
        self.memories.clear()

    def save_to_file(self, filepath: str):
        """保存记忆到文件"""
        data = [m.to_dict() for m in self.memories]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, filepath: str):
        """从文件加载记忆"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.memories = [AuditMemoryItem.from_dict(item) for item in data]

    def __len__(self) -> int:
        """记忆数量"""
        return len(self.memories)

    def __repr__(self) -> str:
        return f"AuditMemory({len(self.memories)} items)"
