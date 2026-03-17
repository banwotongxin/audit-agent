"""
智能体(Agent) - 赛博小镇中的居民
"""

import random
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum

from .memory import Memory


class AgentState(Enum):
    """智能体状态枚举"""
    IDLE = "idle"  # 空闲
    WORKING = "working"  # 工作中
    SOCIALIZING = "socializing"  # 社交中
    EATING = "eating"  # 进食中
    SLEEPING = "sleeping"  # 休息中
    TRAVELING = "traveling"  # 移动中
    THINKING = "thinking"  # 思考中


@dataclass
class AgentProfile:
    """智能体档案"""
    name: str
    age: int
    occupation: str  # 职业
    personality: str  # 性格
    background: str  # 背景故事
    hobbies: List[str]  # 爱好
    relationships: Dict[str, str] = field(default_factory=dict)  # 关系网: {agent_id: 关系类型}
    preferences: Dict[str, Any] = field(default_factory=dict)  # 偏好设置


class Agent:
    """赛博小镇智能体"""

    def __init__(self,
                 agent_id: str,
                 profile: AgentProfile,
                 initial_location: str = "home"):
        """
        初始化智能体

        Args:
            agent_id: 智能体唯一标识
            profile: 智能体档案
            initial_location: 初始位置
        """
        self.id = agent_id
        self.profile = profile
        self.location = initial_location
        self.state = AgentState.IDLE
        self.memory = Memory()

        # 能量值 (0-100)
        self.energy = 100
        # 饱腹度 (0-100)
        self.hunger = 100
        # 社交需求 (0-100)
        self.social_need = 50
        # 情绪值 (-1到1, 负数为负面, 正数为正面)
        self.mood = 0.5

        # 当前目标
        self.current_goal: Optional[str] = None
        # 当前行动
        self.current_action: Optional[str] = None
        # 行动计时器
        self.action_timer: int = 0

    def think(self) -> str:
        """
        思考并决定下一个行动

        Returns:
            决定的行动描述
        """
        # 记忆反思
        reflection = self.memory.reflect_on_memories()

        # 根据状态和需求决定行动
        if self.energy < 30:
            decision = "我太累了,需要休息"
            self.set_goal("sleep")
        elif self.hunger < 30:
            decision = "我饿了,需要吃东西"
            self.set_goal("eat")
        elif self.social_need > 70:
            decision = "我想找人聊天"
            self.set_goal("socialize")
        elif random.random() < 0.3:
            decision = f"我想去{random.choice(['咖啡馆', '书店', '公园'])}逛逛"
            self.set_goal("explore")
        elif self.profile.occupation == "writer":
            decision = "我想找个安静的地方写作"
            self.set_goal("work")
        elif self.profile.occupation == "artist":
            decision = "我想出去写生"
            self.set_goal("work")
        else:
            decision = "我先休息一下"
            self.set_goal("idle")

        self.state = AgentState.THINKING
        return decision

    def set_goal(self, goal: str):
        """设置当前目标"""
        self.current_goal = goal
        self.state = AgentState.IDLE

    def decide_action(self, nearby_agents: List[str], nearby_locations: List[str]) -> str:
        """
        根据环境和附近情况决定具体行动

        Args:
            nearby_agents: 附近的智能体ID列表
            nearby_locations: 附近的地点列表

        Returns:
            行动描述
        """
        action = ""

        if self.current_goal == "sleep":
            action = "我在家里睡觉"
            self.location = "home"
            self.state = AgentState.SLEEPING
            self.action_timer = 5
            self.energy = min(100, self.energy + 20)
            self.hunger = max(0, self.hunger - 5)

        elif self.current_goal == "eat":
            if "restaurant" in nearby_locations or "cafe" in nearby_locations:
                location = "cafe" if "cafe" in nearby_locations else "restaurant"
                action = f"我去{location}吃东西"
                self.location = location
                self.state = AgentState.EATING
                self.action_timer = 3
                self.hunger = min(100, self.hunger + 30)
                self.energy = max(0, self.energy - 5)
                self.social_need = max(0, self.social_need - 10)
                self.add_memory(f"在{location}吃了饭", location, 0.6, "satisfied")
            else:
                action = "我找不到吃饭的地方,先在家吃点简单的"
                self.location = "home"
                self.hunger = min(100, self.hunger + 20)
                self.add_memory("在家吃了简单的东西", "home", 0.4, "neutral")

        elif self.current_goal == "socialize":
            if nearby_agents:
                target = random.choice(nearby_agents)
                action = f"我去找{target}聊天"
                self.state = AgentState.SOCIALIZING
                self.action_timer = 4
                self.social_need = max(0, self.social_need - 30)
                self.add_memory(f"和{target}聊天了", self.location, 0.7, "happy", [target])
                self.mood = min(1.0, self.mood + 0.1)
            else:
                action = "我找不到可以聊天的人"
                self.set_goal("explore")

        elif self.current_goal == "work":
            if "office" in nearby_locations:
                action = "我在办公室工作"
                self.location = "office"
                self.state = AgentState.WORKING
                self.action_timer = 6
                self.energy = max(0, self.energy - 15)
                self.hunger = max(0, self.hunger - 10)
                self.add_memory(f"在{self.profile.occupation}工作中", "office", 0.8, "focused")
            elif "home" in nearby_locations:
                action = "我在家工作"
                self.location = "home"
                self.state = AgentState.WORKING
                self.action_timer = 6
                self.add_memory(f"在家完成{self.profile.occupation}工作", "home", 0.7, "focused")
            else:
                action = "我找个地方工作"

        elif self.current_goal == "explore":
            if nearby_locations:
                target = random.choice(nearby_locations)
                action = f"我去{target}看看"
                self.location = target
                self.state = AgentState.TRAVELING
                self.action_timer = 2
                self.add_memory(f"参观了{target}", target, 0.5, "curious")
            else:
                action = "我在小镇里闲逛"

        else:
            action = "我在发呆"

        self.current_action = action
        return action

    def update(self):
        """更新智能体状态"""
        # 能量自然消耗
        if self.state != AgentState.SLEEPING:
            self.energy = max(0, self.energy - 2)

        # 饥饿自然增加
        self.hunger = max(0, self.hunger - 3)

        # 社交需求自然增加
        self.social_need = min(100, self.social_need + 2)

        # 情绪自然波动
        if random.random() < 0.1:
            self.mood += random.uniform(-0.1, 0.1)
            self.mood = max(-1.0, min(1.0, self.mood))

        # 更新行动计时器
        if self.action_timer > 0:
            self.action_timer -= 1
            if self.action_timer == 0:
                self.state = AgentState.IDLE
                self.current_goal = None

    def add_memory(self,
                   content: str,
                   location: Optional[str] = None,
                   importance: float = 0.5,
                   emotion: Optional[str] = None,
                   related_agents: List[str] = None):
        """添加记忆"""
        if location is None:
            location = self.location
        self.memory.add_memory(content, location, importance, emotion, related_agents)

    def interact_with(self, other_agent: 'Agent', message: str) -> str:
        """
        与其他智能体交互

        Args:
            other_agent: 另一个智能体
            message: 交互消息

        Returns:
            响应消息
        """
        # 更新关系
        if other_agent.id not in self.profile.relationships:
            self.profile.relationships[other_agent.id] = "acquaintance"

        # 记录交互
        self.add_memory(f"和{other_agent.profile.name}说:{message}",
                       self.location,
                       0.6,
                       "engaged",
                       [other_agent.id])

        # 生成响应
        responses = [
            f"{other_agent.profile.name}点点头,表示理解",
            f"{other_agent.profile.name}笑着说:很有趣",
            f"{other_agent.profile.name}思考了一会儿",
            f"{other_agent.profile.name}看起来很赞同"
        ]

        return random.choice(responses)

    def get_status(self) -> Dict[str, Any]:
        """获取智能体状态"""
        return {
            "id": self.id,
            "name": self.profile.name,
            "location": self.location,
            "state": self.state.value,
            "energy": self.energy,
            "hunger": self.hunger,
            "social_need": self.social_need,
            "mood": self.mood,
            "current_action": self.current_action,
            "memory_count": len(self.memory)
        }

    def get_summary(self) -> str:
        """获取智能体摘要"""
        emotion_desc = {
            "happy": "开心",
            "sad": "悲伤",
            "angry": "生气",
            "excited": "兴奋",
            "calm": "平静",
            "anxious": "焦虑",
            "satisfied": "满足",
            "focused": "专注",
            "curious": "好奇",
            "neutral": "中性"
        }

        mood_str = emotion_desc.get("neutral", "中性")
        if self.mood > 0.5:
            mood_str = "愉快"
        elif self.mood < -0.3:
            mood_str = "低落"

        summary = f"""
{self.profile.name}, {self.profile.age}岁, {self.profile.occupation}
状态: {self.state.value}
位置: {self.location}
能量: {self.energy}/100
饱腹: {self.hunger}/100
社交需求: {self.social_need}/100
情绪: {mood_str} ({self.mood:.2f})
当前行动: {self.current_action or '无'}
记忆数量: {len(self.memory)}
        """.strip()

        return summary

    def __repr__(self) -> str:
        return f"Agent({self.id}: {self.profile.name}, {self.state.value})"


def create_random_agent(agent_id: str, location: str = "home") -> Agent:
    """
    创建一个随机智能体

    Args:
        agent_id: 智能体ID
        location: 初始位置

    Returns:
        随机创建的智能体
    """
    names = ["张三", "李四", "王五", "赵六", "孙七", "周八", "吴九", "郑十",
             "小明", "小红", "小华", "小芳", "小强", "小丽", "小刚", "小美"]

    occupations = ["作家", "艺术家", "教师", "程序员", "医生", "商人", "学生", "设计师"]

    personalities = ["开朗", "内向", "温和", "急躁", "乐观", "谨慎", "幽默", "严肃"]

    hobbies_list = [
        ["阅读", "写作"],
        ["绘画", "音乐"],
        ["运动", "旅行"],
        ["游戏", "电影"],
        ["烹饪", "园艺"],
        ["摄影", "写作"]
    ]

    profile = AgentProfile(
        name=random.choice(names),
        age=random.randint(20, 50),
        occupation=random.choice(occupations),
        personality=random.choice(personalities),
        background=random.choice([
            "出生在小镇,一直在这里生活",
            "从大城市来到小镇寻找宁静",
            "外地来小镇工作",
            "本地居民,深爱这个小镇"
        ]),
        hobbies=random.choice(hobbies_list)
    )

    return Agent(agent_id, profile, location)
