"""
赛博小镇使用示例
展示如何使用各种功能
"""

from cyber_town.town import create_default_town, Town, AgentProfile
from cyber_town.agent import Agent, create_random_agent
from cyber_town.environment import Location, LocationType
from cyber_town.simulation import create_simulation


def example_1_basic_usage():
    """示例1: 基本使用"""
    print("\n=== 示例1: 基本使用 ===\n")

    # 创建小镇
    town = create_default_town("示例小镇", num_agents=3)

    # 创建模拟引擎
    engine = create_simulation(town, time_step_delay=0.5)

    # 运行模拟
    engine.run(steps=10, verbose=True)


def example_2_custom_agents():
    """示例2: 创建自定义智能体"""
    print("\n=== 示例2: 创建自定义智能体 ===\n")

    town = Town("自定义小镇")

    # 创建自定义智能体
    profile1 = AgentProfile(
        name="小明",
        age=25,
        occupation="程序员",
        personality="开朗",
        background="刚毕业的程序员",
        hobbies=["编程", "游戏"]
    )

    agent1 = Agent("agent_1", profile1, "home")
    town.add_agent(agent1)

    # 添加更多智能体
    for i in range(4):
        town.create_random_agent()

    print(f"小镇有 {len(town.agents)} 个居民")
    print("\n居民列表:")
    for agent in town.get_all_agents():
        print(f"  - {agent.profile.name} ({agent.profile.occupation})")


def example_3_custom_locations():
    """示例3: 添加自定义地点"""
    print("\n=== 示例3: 添加自定义地点 ===\n")

    town = create_default_town("扩展小镇", num_agents=5)

    # 添加自定义地点
    museum = Location(
        name="museum",
        location_type=LocationType.PUBLIC,
        capacity=20,
        description="艺术博物馆",
        facilities=["展厅", "咖啡厅", "礼品店"]
    )

    beach = Location(
        name="beach",
        location_type=LocationType.ENTERTAINMENT,
        capacity=30,
        description="海滩",
        facilities=["沙滩", "餐厅", "水上运动"]
    )

    town.environment.add_location(museum)
    town.environment.add_location(beach)

    print("添加的自定义地点:")
    print(f"  - {museum.name}: {museum.description}")
    print(f"  - {beach.name}: {beach.description}")


def example_4_agent_interaction():
    """示例4: 智能体交互"""
    print("\n=== 示例4: 智能体交互 ===\n")

    town = create_default_town("互动小镇", num_agents=2)
    agents = town.get_all_agents()

    if len(agents) >= 2:
        agent1, agent2 = agents[0], agents[1]

        print(f"{agent1.profile.name} 和 {agent2.profile.name} 开始对话...\n")

        # 模拟对话
        conversation = town.simulate_conversation(agent1, agent2, max_turns=3)

        print("对话内容:")
        for msg in conversation:
            print(f"  {msg['speaker_name']}: {msg['message']}")


def example_5_memory_system():
    """示例5: 记忆系统"""
    print("\n=== 示例5: 记忆系统 ===\n")

    agent = create_random_agent("agent_test")

    # 添加记忆
    agent.add_memory("今天天气很好", "park", 0.6, "happy")
    agent.add_memory("在咖啡馆遇到了新朋友", "cafe", 0.8, "excited", ["agent_friend"])
    agent.add_memory("完成了工作", "office", 0.7, "satisfied")

    print("智能体的记忆:")
    for memory in agent.memory.get_recent_memories():
        print(f"  - {memory.content}")
        print(f"    地点: {memory.location}, 重要性: {memory.importance}, 情感: {memory.emotion}")

    print("\n记忆反思:")
    reflection = agent.memory.reflect_on_memories()
    print(f"  {reflection}")


def example_6_callbacks():
    """示例6: 使用回调函数"""
    print("\n=== 示例6: 使用回调函数 ===\n")

    town = create_default_town("回调小镇", num_agents=3)
    engine = create_simulation(town, time_step_delay=0.1)

    # 步骤回调
    def on_step(step, info):
        if step % 5 == 0:
            print(f"\n[回调] 步骤 {step}: {len(info['actions'])} 个行动")

    # 事件回调
    def on_event(event):
        print(f"\n[回调] 事件: {event['description']}")

    engine.add_step_callback(on_step)
    engine.add_event_callback(on_event)

    print("运行模拟(使用回调)...\n")
    engine.run(steps=15, verbose=False)


def example_7_save_load():
    """示例7: 保存和加载状态"""
    print("\n=== 示例7: 保存和加载状态 ===\n")

    town = create_default_town("状态小镇", num_agents=5)

    # 保存状态
    state = town.save_state()

    print("保存的状态:")
    print(f"  - 小镇名称: {state['name']}")
    print(f"  - 模拟时间: {state['time']}")
    print(f"  - 智能体数量: {len(state['agents'])}")
    print(f"  - 对话次数: {state['statistics']['total_conversations']}")


def example_8_interactive_simulation():
    """示例8: 交互式模拟"""
    print("\n=== 示例8: 交互式模拟 ===\n")
    print("注意: 交互式模拟需要手动控制每一步\n")

    town = create_default_town("交互小镇", num_agents=4)
    engine = create_simulation(town, time_step_delay=0)

    # 运行少量步骤演示
    for i in range(5):
        step_info = engine.step()
        print(f"\n--- 步骤 {i+1} ---")
        print(f"时间: {step_info['time']}")
        print(f"活动数: {len(step_info['actions'])}")
        print(f"对话数: {len(step_info['conversations'])}")


def example_9_random_events():
    """示例9: 随机事件"""
    print("\n=== 示例9: 随机事件 ===\n")

    town = create_default_town("事件小镇", num_agents=5)

    # 强制触发事件
    print("小镇当前事件数:", len(town.events))

    # 模拟多步,观察事件触发
    engine = create_simulation(town, time_step_delay=0)
    engine.run(steps=30, verbose=False)

    print("\n触发的事件:")
    for event in town.events:
        print(f"  - {event['description']}")


def example_10_complete_simulation():
    """示例10: 完整模拟流程"""
    print("\n=== 示例10: 完整模拟流程 ===\n")

    # 1. 创建小镇
    town = create_default_town("完整小镇", num_agents=8)

    # 2. 查看初始状态
    print("初始状态:")
    print(town.get_town_summary())

    # 3. 创建模拟引擎
    engine = create_simulation(town, time_step_delay=0.2)

    # 4. 运行模拟
    print("\n开始模拟...\n")
    result = engine.run(steps=30, verbose=True)

    # 5. 查看最终状态
    print("\n最终状态:")
    print(town.get_town_summary())

    # 6. 查看智能体详情
    print("\n智能体活动:")
    for agent in town.get_all_agents():
        status = agent.get_status()
        print(f"  {status['name']:8s} - {status['state']:12s} - 情绪: {status['mood']:.2f}")


def run_all_examples():
    """运行所有示例"""
    examples = [
        ("基本使用", example_1_basic_usage),
        ("自定义智能体", example_2_custom_agents),
        ("自定义地点", example_3_custom_locations),
        ("智能体交互", example_4_agent_interaction),
        ("记忆系统", example_5_memory_system),
        ("使用回调", example_6_callbacks),
        ("保存状态", example_7_save_load),
        ("交互式模拟", example_8_interactive_simulation),
        ("随机事件", example_9_random_events),
        ("完整模拟", example_10_complete_simulation)
    ]

    print("\n" + "="*60)
    print("  赛博小镇使用示例")
    print("="*60)

    for i, (name, func) in enumerate(examples, 1):
        print(f"\n示例 {i}/10: {name}")
        print("-" * 60)

        try:
            func()
        except Exception as e:
            print(f"错误: {e}")

        input("\n按Enter继续到下一个示例...")

    print("\n" + "="*60)
    print("  所有示例运行完成!")
    print("="*60)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        # 运行指定示例
        example_num = sys.argv[1]

        examples = {
            "1": ("基本使用", example_1_basic_usage),
            "2": ("自定义智能体", example_2_custom_agents),
            "3": ("自定义地点", example_3_custom_locations),
            "4": ("智能体交互", example_4_agent_interaction),
            "5": ("记忆系统", example_5_memory_system),
            "6": ("使用回调", example_6_callbacks),
            "7": ("保存状态", example_7_save_load),
            "8": ("交互式模拟", example_8_interactive_simulation),
            "9": ("随机事件", example_9_random_events),
            "10": ("完整模拟", example_10_complete_simulation)
        }

        if example_num in examples:
            name, func = examples[example_num]
            print(f"运行示例: {name}\n")
            func()
        else:
            print(f"未知示例编号: {example_num}")
            print("可用示例: 1-10")
    else:
        # 运行所有示例
        run_all_examples()
