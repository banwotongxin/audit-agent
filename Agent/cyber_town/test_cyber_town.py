"""
赛博小镇单元测试
"""

import unittest
import sys

# 确保可以导入cyber_town模块
sys.path.insert(0, 'c:/Users/Lenovo/Desktop/Stock Analysis/Agent')

from cyber_town.agent import Agent, AgentProfile, AgentState, create_random_agent
from cyber_town.memory import Memory, MemoryItem
from cyber_town.environment import Environment, Location, LocationType
from cyber_town.town import create_default_town, Town
from cyber_town.simulation import SimulationEngine


class TestMemory(unittest.TestCase):
    """测试记忆系统"""

    def setUp(self):
        """设置测试"""
        self.memory = Memory(max_memories=10)

    def test_add_memory(self):
        """测试添加记忆"""
        self.memory.add_memory("测试记忆", "home", 0.5, "happy")
        self.assertEqual(len(self.memory), 1)

    def test_memory_importance(self):
        """测试记忆重要性"""
        self.memory.add_memory("重要记忆", "home", 0.9, "happy")
        self.memory.add_memory("普通记忆", "home", 0.3, "neutral")

        important = self.memory.get_important_memories(0.7)
        self.assertEqual(len(important), 1)
        self.assertEqual(important[0].content, "重要记忆")

    def test_memory_cleanup(self):
        """测试记忆清理"""
        # 添加超过最大数量的记忆
        for i in range(15):
            self.memory.add_memory(f"记忆{i}", "home", 0.5, "neutral")

        # 应该只保留max_memories个
        self.assertLessEqual(len(self.memory), 10)

    def test_memory_search(self):
        """测试记忆搜索"""
        self.memory.add_memory("今天天气很好", "park", 0.6, "happy")
        self.memory.add_memory("在咖啡馆喝了咖啡", "cafe", 0.7, "satisfied")

        results = self.memory.search_memories("天气")
        self.assertEqual(len(results), 1)
        self.assertIn("天气", results[0].content)


class TestAgent(unittest.TestCase):
    """测试智能体"""

    def setUp(self):
        """设置测试"""
        self.profile = AgentProfile(
            name="测试智能体",
            age=30,
            occupation="测试员",
            personality="开朗",
            background="测试用",
            hobbies=["测试"]
        )
        self.agent = Agent("test_agent", self.profile)

    def test_agent_creation(self):
        """测试智能体创建"""
        self.assertEqual(self.agent.id, "test_agent")
        self.assertEqual(self.agent.profile.name, "测试智能体")
        self.assertEqual(self.agent.state, AgentState.IDLE)

    def test_agent_think(self):
        """测试智能体思考"""
        decision = self.agent.think()
        self.assertIsNotNone(decision)
        self.assertIsNotNone(self.agent.current_goal)

    def test_agent_needs(self):
        """测试智能体需求"""
        # 降低能量
        self.agent.energy = 20
        decision = self.agent.think()
        self.assertIn("休息", decision)

        # 降低饱腹度
        self.agent.hunger = 20
        decision = self.agent.think()
        self.assertIn("饿", decision)

    def test_agent_update(self):
        """测试智能体更新"""
        initial_energy = self.agent.energy
        self.agent.update()
        self.assertLess(self.agent.energy, initial_energy)

    def test_random_agent(self):
        """测试随机智能体"""
        agent = create_random_agent("random_agent")
        self.assertIsNotNone(agent.profile.name)
        self.assertIsNotNone(agent.profile.occupation)


class TestEnvironment(unittest.TestCase):
    """测试环境"""

    def setUp(self):
        """设置测试"""
        self.environment = Environment("测试小镇")

    def test_location_creation(self):
        """测试地点创建"""
        self.assertIn("home", self.environment.locations)
        self.assertIn("cafe", self.environment.locations)

    def test_location_capacity(self):
        """测试地点容量"""
        home = self.environment.get_location("home")
        self.assertEqual(home.capacity, 100)

    def test_agent_enter_leave(self):
        """测试智能体进出"""
        self.assertTrue(self.environment.agent_enter("agent1", "home"))

        location = self.environment.get_location("home")
        self.assertIn("agent1", location.current_occupants)

        self.environment.agent_leave("agent1", "home")
        self.assertNotIn("agent1", location.current_occupants)

    def test_time_system(self):
        """测试时间系统"""
        self.assertEqual(self.environment.time, 0)

        for _ in range(10):
            self.environment.update_time()

        self.assertEqual(self.environment.time, 10)


class TestTown(unittest.TestCase):
    """测试小镇"""

    def setUp(self):
        """设置测试"""
        self.town = Town("测试小镇")

    def test_add_agent(self):
        """测试添加智能体"""
        agent = create_random_agent("agent1")
        self.assertTrue(self.town.add_agent(agent))
        self.assertEqual(len(self.town.agents), 1)

    def test_create_random_agent(self):
        """测试创建随机智能体"""
        self.town.create_random_agent()
        self.assertEqual(len(self.town.agents), 1)

    def test_conversation(self):
        """测试对话"""
        agent1 = create_random_agent("agent1")
        agent2 = create_random_agent("agent2")

        self.town.add_agent(agent1)
        self.town.add_agent(agent2)

        conversation = self.town.simulate_conversation(agent1, agent2, max_turns=2)
        self.assertGreater(len(conversation), 0)

    def test_statistics(self):
        """测试统计"""
        for _ in range(5):
            self.town.create_random_agent()

        self.town.update_statistics()
        self.assertIn("average_mood", self.town.statistics)


class TestSimulation(unittest.TestCase):
    """测试模拟"""

    def setUp(self):
        """设置测试"""
        self.town = create_default_town("测试小镇", num_agents=3)
        self.engine = SimulationEngine(self.town, time_step_delay=0)

    def test_step(self):
        """测试单步模拟"""
        step_info = self.engine.step()
        self.assertIn("step", step_info)
        self.assertIn("actions", step_info)
        self.assertEqual(step_info["step"], 1)

    def test_run(self):
        """测试运行模拟"""
        result = self.engine.run(steps=5, verbose=False)
        self.assertIn("steps", result)
        self.assertEqual(result["steps"], 5)
        self.assertEqual(self.engine.step_count, 5)


def run_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("  赛博小镇单元测试")
    print("="*60 + "\n")

    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # 添加所有测试类
    suite.addTests(loader.loadTestsFromTestCase(TestMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestEnvironment))
    suite.addTests(loader.loadTestsFromTestCase(TestTown))
    suite.addTests(loader.loadTestsFromTestCase(TestSimulation))

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # 输出摘要
    print("\n" + "="*60)
    print("  测试摘要")
    print("="*60)
    print(f"运行测试: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print("="*60)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
