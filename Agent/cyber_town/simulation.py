"""
模拟引擎 - 赛博小镇的模拟核心
"""

from typing import List, Dict, Optional, Callable
import time
import random

from .town import Town
from .agent import Agent, AgentState
from .environment import Environment


class SimulationEngine:
    """赛博小镇模拟引擎"""

    def __init__(self, town: Town, time_step_delay: float = 0.1):
        """
        初始化模拟引擎

        Args:
            town: 小镇实例
            time_step_delay: 每个时间步的延迟(秒)
        """
        self.town = town
        self.time_step_delay = time_step_delay
        self.is_running = False
        self.step_count = 0
        self.max_steps = None

        # 回调函数
        self.on_step_callbacks: List[Callable] = []
        self.on_event_callbacks: List[Callable] = []

    def add_step_callback(self, callback: Callable):
        """添加时间步回调函数"""
        self.on_step_callbacks.append(callback)

    def add_event_callback(self, callback: Callable):
        """添加事件回调函数"""
        self.on_event_callbacks.append(callback)

    def _trigger_callbacks(self, callbacks: List[Callable], *args, **kwargs):
        """触发回调函数"""
        for callback in callbacks:
            try:
                callback(*args, **kwargs)
            except Exception as e:
                print(f"回调函数执行错误: {e}")

    def step(self) -> Dict:
        """
        执行一个模拟步

        Returns:
            步骤信息
        """
        step_info = {
            "step": self.step_count,
            "time": self.town.environment.get_time_description(),
            "actions": [],
            "conversations": [],
            "events": []
        }

        # 更新环境时间
        self.town.environment.update_time()

        # 更新所有智能体
        for agent in self.town.get_all_agents():
            # 智能体思考
            if agent.state == AgentState.IDLE:
                decision = agent.think()
                step_info["actions"].append({
                    "agent_id": agent.id,
                    "agent_name": agent.profile.name,
                    "action": "思考",
                    "result": decision
                })

            # 智能体行动
            if agent.state == AgentState.IDLE and agent.current_goal:
                location = self.town.environment.get_location(agent.location)
                if location:
                    nearby_agents = location.get_nearby_agents(exclude_agent=agent.id)
                    nearby_locations = [
                        loc.name
                        for loc in self.town.environment.get_nearby_locations(agent.location)
                    ]

                    action_desc = agent.decide_action(nearby_agents, nearby_locations)

                    # 如果智能体移动了,更新环境
                    if agent.location != agent.location:
                        self.town.environment.agent_leave(agent.id, agent.location)
                        self.town.environment.agent_enter(agent.id, agent.location)

                    step_info["actions"].append({
                        "agent_id": agent.id,
                        "agent_name": agent.profile.name,
                        "action": "行动",
                        "result": action_desc
                    })

            # 更新智能体状态
            agent.update()

        # 模拟随机对话
        conversations = self._simulate_random_conversations()
        step_info["conversations"] = conversations

        # 触发随机事件
        event = self.town.trigger_random_event()
        if event:
            step_info["events"].append(event)
            self._trigger_callbacks(self.on_event_callbacks, event)

        # 更新统计
        self.town.update_statistics()

        # 触发步回调
        self._trigger_callbacks(self.on_step_callbacks, self.step_count, step_info)

        self.step_count += 1

        return step_info

    def _simulate_random_conversations(self) -> List[Dict]:
        """模拟随机对话"""
        conversations = []

        # 找出有多个智能体的地点
        location_conversations = []
        for location in self.town.environment.get_all_locations():
            agents = self.town.get_agents_at_location(location.name)
            if len(agents) >= 2:
                # 随机选择两个智能体对话
                if random.random() < 0.2:  # 20%的概率产生对话
                    agent1, agent2 = random.sample(agents, 2)
                    conversation_log = self.town.simulate_conversation(agent1, agent2, max_turns=2)
                    conversations.append({
                        "location": location.name,
                        "participants": [agent1.id, agent2.id],
                        "conversation": conversation_log
                    })

        return conversations

    def run(self, steps: int = 100, verbose: bool = True) -> Dict:
        """
        运行模拟

        Args:
            steps: 模拟步数
            verbose: 是否打印详细信息

        Returns:
            模拟结果摘要
        """
        self.is_running = True
        self.max_steps = steps

        if verbose:
            print(f"\n{'='*60}")
            print(f"开始模拟: {self.town.name}")
            print(f"智能体数量: {len(self.town.agents)}")
            print(f"模拟步数: {steps}")
            print(f"{'='*60}\n")

        start_time = time.time()
        conversation_count = 0
        event_count = 0

        for i in range(steps):
            step_info = self.step()

            if verbose and i % 10 == 0:
                print(f"\n--- 步骤 {i+1}/{steps} ({step_info['time']}) ---")
                print(f"活动:")
                for action in step_info["actions"][:3]:  # 只显示前3个
                    print(f"  {action['agent_name']}: {action['result']}")

                if step_info["conversations"]:
                    conv = step_info["conversations"][0]
                    print(f"\n对话:")
                    for msg in conv["conversation"][:2]:  # 只显示前2条
                        print(f"  {msg['speaker_name']}: {msg['message']}")
                    conversation_count += 1

                if step_info["events"]:
                    event = step_info["events"][0]
                    print(f"\n事件: {event['description']}")
                    event_count += 1

            # 延迟
            if self.time_step_delay > 0:
                time.sleep(self.time_step_delay)

        end_time = time.time()

        self.is_running = False

        result = {
            "steps": steps,
            "duration": end_time - start_time,
            "conversations": self.town.statistics["total_conversations"],
            "events": len(self.town.events),
            "average_mood": self.town.statistics["average_mood"]
        }

        if verbose:
            print(f"\n{'='*60}")
            print("模拟完成!")
            print(f"{'='*60}")
            print(f"执行步数: {result['steps']}")
            print(f"执行时间: {result['duration']:.2f}秒")
            print(f"对话次数: {result['conversations']}")
            print(f"事件次数: {result['events']}")
            print(f"平均情绪: {result['average_mood']:.2f}")
            print(f"\n{self.town.get_town_summary()}")

        return result

    def run_interactive(self, steps: Optional[int] = None):
        """
        交互式运行模拟

        Args:
            steps: 最大步数, None表示无限运行
        """
        self.is_running = True
        self.max_steps = steps

        print(f"\n{'='*60}")
        print(f"交互式模拟: {self.town.name}")
        print("输入 'q' 退出, 's' 显示摘要, 'n' 执行下一步")
        print(f"{'='*60}\n")

        step_count = 0

        try:
            while True:
                if steps and step_count >= steps:
                    print(f"达到最大步数 {steps}")
                    break

                user_input = input("\n按 Enter 执行下一步, 'q' 退出, 's' 摘要: ").strip().lower()

                if user_input == 'q':
                    break
                elif user_input == 's':
                    print(f"\n{self.town.get_town_summary()}")
                    continue

                step_info = self.step()
                step_count += 1

                print(f"\n--- 步骤 {step_count} ({step_info['time']}) ---")

                # 显示活动
                if step_info["actions"]:
                    print("\n活动:")
                    for action in step_info["actions"][:5]:
                        print(f"  {action['agent_name']}: {action['result']}")

                # 显示对话
                if step_info["conversations"]:
                    conv = step_info["conversations"][0]
                    print(f"\n对话 ({conv['location']}):")
                    for msg in conv["conversation"][:4]:
                        print(f"  {msg['speaker_name']}: {msg['message']}")

                # 显示事件
                if step_info["events"]:
                    event = step_info["events"][0]
                    print(f"\n⚡ 事件: {event['description']}")

        except KeyboardInterrupt:
            print("\n\n模拟被中断")

        self.is_running = False
        print(f"\n{'='*60}")
        print("模拟结束")
        print(f"{'='*60}")
        print(f"\n{self.town.get_town_summary()}")

    def pause(self):
        """暂停模拟"""
        self.is_running = False

    def resume(self):
        """继续模拟"""
        self.is_running = True

    def reset(self):
        """重置模拟"""
        self.step_count = 0
        self.is_running = False


def create_simulation(town: Town,
                     time_step_delay: float = 0.1) -> SimulationEngine:
    """
    创建模拟引擎

    Args:
        town: 小镇实例
        time_step_delay: 每个时间步的延迟(秒)

    Returns:
        模拟引擎实例
    """
    return SimulationEngine(town, time_step_delay)


def run_quick_demo():
    """运行快速演示"""
    # 创建小镇
    town = create_default_town("赛博小镇", num_agents=5)

    # 创建模拟引擎
    engine = create_simulation(town, time_step_delay=0.5)

    # 运行模拟
    result = engine.run(steps=20, verbose=True)

    return result


if __name__ == "__main__":
    from .town import create_default_town

    print("赛博小镇 - 快速演示\n")

    # 创建并运行演示
    run_quick_demo()
