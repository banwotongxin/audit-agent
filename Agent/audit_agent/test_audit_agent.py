"""
审核Agent单元测试
"""

import unittest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audit_agent import AuditAgent
from audit_agent.skills import (
    FetchMerchantSkill,
    QueryRuleSkill,
    ValidateSkill,
    ReportSkill
)
from audit_agent.knowledge_base import KnowledgeBaseManager
from audit_agent.memory import AuditMemory


class TestAuditAgent(unittest.TestCase):
    """审核Agent测试"""
    
    def setUp(self):
        """测试前准备"""
        self.agent = AuditAgent(agent_id="test_agent")
    
    def test_agent_initialization(self):
        """测试Agent初始化"""
        self.assertIsNotNone(self.agent)
        self.assertEqual(self.agent.id, "test_agent")
        self.assertIsNotNone(self.agent.knowledge_base)
        self.assertIsNotNone(self.agent.memory)
        self.assertIsNotNone(self.agent.skills)
    
    def test_audit_process(self):
        """测试审核流程"""
        merchant_id = "M12345"
        report = self.agent.audit(merchant_id)
        
        self.assertIsNotNone(report)
        self.assertEqual(report['merchant_id'], merchant_id)
        self.assertIn('overall_result', report)
        self.assertIn('summary', report)
        self.assertIn('field_results', report)
    
    def test_stats_update(self):
        """测试统计更新"""
        initial_stats = self.agent.get_stats()
        initial_count = initial_stats['total_audits']
        
        self.agent.audit("M001")
        
        updated_stats = self.agent.get_stats()
        self.assertEqual(updated_stats['total_audits'], initial_count + 1)


class TestSkills(unittest.TestCase):
    """技能模块测试"""
    
    def test_fetch_merchant_skill(self):
        """测试获取商户信息技能"""
        skill = FetchMerchantSkill()
        result = skill.execute(merchant_id="M12345")
        
        self.assertTrue(result.is_success())
        self.assertIsNotNone(result.data)
        self.assertIn('merchant_id', result.data)
    
    def test_query_rule_skill(self):
        """测试查询规则技能"""
        kb = KnowledgeBaseManager()
        skill = QueryRuleSkill(kb)
        
        result = skill.execute(field_name="营业执照号")
        self.assertTrue(result.is_success())
    
    def test_validate_skill(self):
        """测试验证技能"""
        skill = ValidateSkill()
        
        rule = {
            "rule_id": "TEST_001",
            "validation": {
                "pattern": "^[0-9A-Z]{18}$",
                "required": True
            }
        }
        
        # 测试有效值
        result = skill.execute(
            field_name="test_field",
            field_value="91110000MA001234XX",
            rule=rule
        )
        self.assertTrue(result.is_success())
        
        # 测试无效值
        result = skill.execute(
            field_name="test_field",
            field_value="invalid",
            rule=rule
        )
        self.assertFalse(result.is_success())
    
    def test_report_skill(self):
        """测试报告生成技能"""
        skill = ReportSkill()
        
        audit_results = [
            {
                "field_name": "测试字段",
                "status": "通过",
                "reasoning": "测试通过",
                "confidence": 0.95
            }
        ]
        
        result = skill.execute(
            merchant_id="M12345",
            audit_results=audit_results
        )
        
        self.assertTrue(result.is_success())
        self.assertIsNotNone(result.data)
        self.assertIn('overall_result', result.data)


class TestKnowledgeBase(unittest.TestCase):
    """知识库测试"""
    
    def setUp(self):
        """测试前准备"""
        self.kb = KnowledgeBaseManager()
    
    def test_query_rule(self):
        """测试查询规则"""
        rule = self.kb.query_rule("营业执照号")
        self.assertIsNotNone(rule)
    
    def test_add_rule(self):
        """测试添加规则"""
        new_rule = {
            "rule_id": "TEST_RULE",
            "field_name": "测试字段",
            "rule_type": "field",
            "validation": {"required": True},
            "error_message": "测试错误",
            "priority": "medium"
        }
        
        success = self.kb.add_rule(new_rule)
        self.assertTrue(success)
        
        # 验证添加成功
        rule = self.kb.query_rule("测试字段")
        self.assertIsNotNone(rule)
    
    def test_search_rules(self):
        """测试搜索规则"""
        results = self.kb.search_rules("营业执照")
        self.assertIsInstance(results, list)


class TestMemory(unittest.TestCase):
    """记忆系统测试"""
    
    def setUp(self):
        """测试前准备"""
        self.memory = AuditMemory(max_memories=10)
    
    def test_add_memory(self):
        """测试添加记忆"""
        memory = self.memory.add_memory(
            content="测试记忆",
            field_name="测试字段",
            audit_result="通过",
            importance=0.8
        )
        
        self.assertIsNotNone(memory)
        self.assertEqual(len(self.memory), 1)
    
    def test_get_memories_by_field(self):
        """测试按字段获取记忆"""
        self.memory.add_memory(
            content="测试记忆1",
            field_name="字段A",
            audit_result="通过"
        )
        self.memory.add_memory(
            content="测试记忆2",
            field_name="字段B",
            audit_result="不通过"
        )
        
        memories = self.memory.get_memories_by_field("字段A")
        self.assertEqual(len(memories), 1)
    
    def test_memory_limit(self):
        """测试记忆数量限制"""
        for i in range(20):
            self.memory.add_memory(
                content=f"测试记忆{i}",
                field_name=f"字段{i}",
                audit_result="通过"
            )
        
        self.assertLessEqual(len(self.memory), 10)


def run_tests():
    """运行所有测试"""
    print("\n" + "="*80)
    print("审核Agent单元测试")
    print("="*80 + "\n")
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试
    suite.addTests(loader.loadTestsFromTestCase(TestAuditAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestSkills))
    suite.addTests(loader.loadTestsFromTestCase(TestKnowledgeBase))
    suite.addTests(loader.loadTestsFromTestCase(TestMemory))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 打印结果
    print("\n" + "="*80)
    print("测试结果")
    print("="*80)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print("="*80 + "\n")
    
    return result


if __name__ == "__main__":
    run_tests()
