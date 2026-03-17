"""
小镇系统 - 管理整个赛博小镇
"""

from typing import Dict, List, Optional
from collections import defaultdict
import random

from .agent import Agent, AgentProfile, create_random_agent
from .environment import Environment, Location, LocationType
from .memory import Memory


class Town:
    """赛博小镇 - 智能体社会"""

    def __init__(self, name: str = "赛博小镇"):
        """
        初始化小镇

        Args:
            name: 小镇名称
        """
        self.name = name
        self.agents: Dict[str, Agent] = {}
        self.environment = Environment(name)
        self.conversations: List[Dict] = []  # 对话记录

        # 事件系统
        self.events: List[Dict] = []
        self.global_memories: List[str] = []

        # 统计数据
        self.statistics = {
            "total_conversations": 0,
            "total_interactions": 0,
            "average_mood": 0.5
        }

    def add_agent(self, agent: Agent, initial_location: str = "home") -> bool:
        """
        添加智能体到小镇

        Args:
            agent: 智能体实例
            initial_location: 初始位置

        Returns:
            是否添加成功
        """
        if agent.id in self.agents:
            return False

        self.agents[agent.id] = agent

        # 将智能体放入初始地点
        self.environment.agent_enter(agent.id, initial_location)

        agent.add_memory(f"来到了{self.name}", initial_location, 0.9, "excited")

        return True

    def create_random_agent(self,
                           initial_location: str = "home") -> Optional[Agent]:
        """
        创建随机智能体并添加到小镇

        Args:
            initial_location: 初始位置

        Returns:
            创建的智能体
        """
        agent_id = f"agent_{len(self.agents) + 1}"
        agent = create_random_agent(agent_id, initial_location)

        if self.add_agent(agent, initial_location):
            return agent
        return None

    def create_agent_from_profile(self,
                                  agent_id: str,
                                  profile: AgentProfile,
                                  initial_location: str = "home") -> Optional[Agent]:
        """
        根据档案创建智能体

        Args:
            agent_id: 智能体ID
            profile: 智能体档案
            initial_location: 初始位置

        Returns:
            创建的智能体
        """
        agent = Agent(agent_id, profile, initial_location)

        if self.add_agent(agent, initial_location):
            return agent
        return None

    def remove_agent(self, agent_id: str) -> bool:
        """
        从小镇移除智能体

        Args:
            agent_id: 智能体ID

        Returns:
            是否移除成功
        """
        if agent_id not in self.agents:
            return False

        # 从当前地点移除
        location = self.environment.get_agent_location(agent_id)
        if location:
            self.environment.agent_leave(agent_id, location)

        del self.agents[agent_id]
        return True

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        """获取智能体"""
        return self.agents.get(agent_id)

    def get_all_agents(self) -> List[Agent]:
        """获取所有智能体"""
        return list(self.agents.values())

    def get_agents_at_location(self, location: str) -> List[Agent]:
        """获取指定地点的所有智能体"""
        loc = self.environment.get_location(location)
        if not loc:
            return []

        agents = []
        for agent_id in loc.current_occupants:
            if agent_id in self.agents:
                agents.append(self.agents[agent_id])

        return agents

    def simulate_conversation(self,
                             agent1: Agent,
                             agent2: Agent,
                             max_turns: int = 3) -> List[Dict]:
        """
        模拟两个智能体之间的对话

        Args:
            agent1: 第一个智能体
            agent2: 第二个智能体
            max_turns: 最大对话轮数

        Returns:
            对话记录列表
        """
        conversation = []

        conversation_topics = [
            "谈论天气",
            "讨论工作",
            "分享最近的生活",
            "计划未来的活动",
            "闲聊兴趣爱好",
            "交换小镇消息"
        ]

        for turn in range(max_turns):
            # agent1 发言
            message = random.choice([
                f"{agent1.profile.name}说:你好,最近怎么样?",
                f"{agent1.profile.name}说:今天天气不错",
                f"{agent1.profile.name}说:有什么新鲜事吗?",
                f"{agent1.profile.name}说:我最近在{random.choice(agent1.profile.hobbies)}"
            ])

            conversation.append({
                "speaker": agent1.id,
                "speaker_name": agent1.profile.name,
                "message": message,
                "turn": turn * 2 + 1
            })

            # agent2 响应
            response = agent2.interact_with(agent1, message)
            conversation.append({
                "speaker": agent2.id,
                "speaker_name": agent2.profile.name,
                "message": response,
                "turn": turn * 2 + 2
            })

            # 记录记忆
            agent1.add_memory(f"和{agent2.profile.name}谈话了", agent1.location, 0.6, "engaged", [agent2.id])
            agent2.add_memory(f"和{agent1.profile.name}谈话了", agent2.location, 0.6, "engaged", [agent1.id])

        # 更新统计
        self.statistics["total_conversations"] += 1
        self.statistics["total_interactions"] += max_turns * 2

        # 记录对话
        self.conversations.append({
            "participants": [agent1.id, agent2.id],
            "location": agent1.location,
            "turns": len(conversation),
            "timestamp": self.environment.time
        })

        return conversation

    def trigger_random_event(self) -> Optional[Dict]:
        """
        触发随机事件

        Returns:
            事件描述
        """
        events = [
            {
                "type": "weather",
                "description": "小镇突然下起了雨",
                "effects": ["智能体们纷纷寻找避雨处", "咖啡馆和商店变得更加热闹"]
            },
            {
                "type": "celebration",
                "description": "小镇举办节庆活动",
                "effects": ["居民们聚集在广场", "气氛变得欢乐"]
            },
            {
                "type": "news",
                "description": "传来了好消息",
                "effects": ["大家的心情变得更好", "讨论变得更加活跃"]
            }
        ]

        if random.random() < 0.05:  # 5%的概率触发事件
            event = random.choice(events)
            self.events.append(event)
            self.global_memories.append(event["description"])

            # 通知所有智能体
            for agent in self.agents.values():
                agent.add_memory(event["description"], agent.location, 0.8, "surprised")
                agent.mood = min(1.0, agent.mood + 0.1)

            return event

        return None

    def update_statistics(self):
        """更新统计数据"""
        if not self.agents:
            return

        total_mood = sum(agent.mood for agent in self.agents.values())
        self.statistics["average_mood"] = total_mood / len(self.agents)

    def get_town_summary(self) -> str:
        """获取小镇摘要"""
        summary_parts = [
            f"=== {self.name} 小镇摘要 ===",
            f"居民数量: {len(self.agents)}",
            f"模拟时间: {self.environment.time}步",
            f"对话次数: {self.statistics['total_conversations']}",
            f"平均情绪: {self.statistics['average_mood']:.2f}",
            f"事件记录: {len(self.events)}",
            ""
        ]

        # 按地点统计
        summary_parts.append("各地点人员分布:")
        location_stats = self.environment.get_location_stats()
        for location, stats in sorted(location_stats.items()):
            summary_parts.append(f"  {location:12s}: {stats['occupants']:>3d}/{stats['capacity']}")

        return "\n".join(summary_parts)

    def get_agent_activities(self) -> str:
        """获取所有智能体活动"""
        activities = []

        for agent in self.agents.values():
            status = agent.get_status()
            activities.append(
                f"{status['name']:8s} - {status['location']:10s} - "
                f"{status['state']:12s} - {status['current_action'] or '无'}"
            )

        return "\n".join(["=== 居民活动 ==="] + activities)

    def save_state(self) -> Dict:
        """保存小镇状态"""
        state = {
            "name": self.name,
            "time": self.environment.time,
            "day_cycle": self.environment.day_cycle,
            "agents": [],
            "statistics": self.statistics,
            "events": self.events
        }

        for agent in self.agents.values():
            agent_state = {
                "id": agent.id,
                "profile": {
                    "name": agent.profile.name,
                    "age": agent.profile.age,
                    "occupation": agent.profile.occupation,
                    "personality": agent.profile.personality,
                    "background": agent.profile.background,
                    "hobbies": agent.profile.hobbies,
                    "relationships": agent.profile.relationships
                },
                "location": agent.location,
                "state": agent.state.value,
                "energy": agent.energy,
                "hunger": agent.hunger,
                "social_need": agent.social_need,
                "mood": agent.mood
            }
            state["agents"].append(agent_state)

        return state

    def get_recent_conversations(self, n: int = 5) -> List[Dict]:
        """获取最近的对话"""
        return self.conversations[-n:]

    def __repr__(self) -> str:
        return f"Town({self.name}, {len(self.agents)} agents, {len(self.environment.locations)} locations)"


def create_default_town(name: str = "赛博小镇", num_agents: int = 10) -> Town:
    """
    创建默认小镇

    Args:
        name: 小镇名称
        num_agents: 智能体数量

    Returns:
        创建的小镇
    """
    town = Town(name)

    # 添加智能体
    for _ in range(num_agents):
        town.create_random_agent()

    return town
