"""
记忆系统 - 智能体的记忆管理模块
"""

import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict


@dataclass
class MemoryItem:
    """记忆项数据结构"""
    content: str  # 记忆内容
    timestamp: float  # 时间戳
    location: Optional[str] = None  # 发生地点
    importance: float = 0.5  # 重要性评分 (0-1)
    emotion: Optional[str] = None  # 相关情感
    related_agents: List[str] = None  # 相关智能体ID列表

    def __post_init__(self):
        if self.related_agents is None:
            self.related_agents = []

    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'MemoryItem':
        """从字典创建"""
        return cls(**data)


class Memory:
    """智能体记忆系统"""

    def __init__(self, max_memories: int = 1000):
        """
        初始化记忆系统

        Args:
            max_memories: 最大记忆数量
        """
        self.memories: List[MemoryItem] = []
        self.max_memories = max_memories

    def add_memory(self,
                   content: str,
                   location: Optional[str] = None,
                   importance: float = 0.5,
                   emotion: Optional[str] = None,
                   related_agents: List[str] = None) -> MemoryItem:
        """
        添加记忆

        Args:
            content: 记忆内容
            location: 发生地点
            importance: 重要性评分
            emotion: 相关情感
            related_agents: 相关智能体ID

        Returns:
            创建的记忆项
        """
        if related_agents is None:
            related_agents = []

        memory = MemoryItem(
            content=content,
            timestamp=time.time(),
            location=location,
            importance=importance,
            emotion=emotion,
            related_agents=related_agents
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

    def get_recent_memories(self, n: int = 10) -> List[MemoryItem]:
        """获取最近的记忆"""
        return self.memories[-n:] if self.memories else []

    def get_important_memories(self, threshold: float = 0.7) -> List[MemoryItem]:
        """获取重要的记忆"""
        return [m for m in self.memories if m.importance >= threshold]

    def get_memories_by_location(self, location: str) -> List[MemoryItem]:
        """获取指定地点的记忆"""
        return [m for m in self.memories if m.location == location]

    def get_memories_by_agent(self, agent_id: str) -> List[MemoryItem]:
        """获取与指定智能体相关的记忆"""
        return [
            m for m in self.memories
            if agent_id in m.related_agents
        ]

    def get_memories_by_emotion(self, emotion: str) -> List[MemoryItem]:
        """获取特定情感的记忆"""
        return [m for m in self.memories if m.emotion == emotion]

    def search_memories(self, query: str) -> List[MemoryItem]:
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
            f"- {m.content} (重要性: {m.importance:.2f})"
            for m in selected
        ])
        return summary

    def reflect_on_memories(self) -> str:
        """反思记忆,生成高层次推论"""
        important_memories = self.get_important_memories(0.6)

        if len(important_memories) < 3:
            return "记忆还不够丰富,无法进行深入反思。"

        # 分析情感倾向
        emotions = [m.emotion for m in important_memories if m.emotion]
        emotion_count = {}
        for emotion in emotions:
            emotion_count[emotion] = emotion_count.get(emotion, 0) + 1

        # 分析常见地点
        locations = [m.location for m in important_memories if m.location]
        location_count = {}
        for location in locations:
            location_count[location] = location_count.get(location, 0) + 1

        reflection_parts = []

        if emotion_count:
            dominant_emotion = max(emotion_count, key=emotion_count.get)
            reflection_parts.append(f"我最近的情绪倾向是{dominant_emotion}")

        if location_count:
            favorite_location = max(location_count, key=location_count.get)
            reflection_parts.append(f"我最常去的地点是{favorite_location}")

        if len(important_memories) > 5:
            reflection_parts.append("我有很多重要的经历需要整理")

        return "。".join(reflection_parts) + "。"

    def clear_old_memories(self, days: int = 30):
        """清除旧记忆"""
        cutoff_time = time.time() - days * 24 * 3600
        self.memories = [m for m in self.memories if m.timestamp > cutoff_time]

    def save_to_file(self, filepath: str):
        """保存记忆到文件"""
        data = [m.to_dict() for m in self.memories]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, filepath: str):
        """从文件加载记忆"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.memories = [MemoryItem.from_dict(item) for item in data]

    def __len__(self) -> int:
        """记忆数量"""
        return len(self.memories)

    def __repr__(self) -> str:
        return f"Memory({len(self.memories)} items)"
