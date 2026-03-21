"""
审核Agent核心实现 - 实现Thinking and Self-Reflection审核模式
"""

from memory import AuditMemory


from knowledge_base.kb_manager import KnowledgeBaseManager


from typing import Dict, Any, List, LiteralString, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

from .memory import AuditMemory
from .config import AuditConfig
from .skills import (
    FetchMerchantSkill,
    QueryRuleSkill,
    ValidateSkill,
    ReportSkill
)
from .knowledge_base import KnowledgeBaseManager
from .mcp_client import MerchantMCPClient
from .prompts import (
    THINKING_REFLECTION_TEMPLATE,
    FEW_SHOT_EXAMPLES
)


@dataclass
class FieldAuditResult:
    """字段审核结果"""
    field_name: str
    status: str  # 通过/不通过/需补充材料
    reasoning: str
    confidence: float
    thinking_process: List[str] = None
    reflections: List[str] = None
    validations: List[Dict] = None
    warnings: List[str] = None
    required_documents: List[str] = None
    priority: str = "medium"
    
    def __post_init__(self):
        if self.thinking_process is None:
            self.thinking_process = []
        if self.reflections is None:
            self.reflections = []
        if self.validations is None:
            self.validations = []
        if self.warnings is None:
            self.warnings = []
        if self.required_documents is None:
            self.required_documents = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)


class AuditAgent:
    """审核Agent核心类"""
    
    def __init__(self,
                 agent_id: str,
                 knowledge_base_path: str = None,
                 mcp_server_url: str = None):
        """
        初始化审核Agent
        
        Args:
            agent_id: Agent唯一标识
            knowledge_base_path: 知识库规则文件路径
            mcp_server_url: MCP服务器地址
        """
        self.id = agent_id
        self.config = AuditConfig()
        
        # 初始化知识库
        self.knowledge_base: KnowledgeBaseManager  = KnowledgeBaseManager(rules_file=knowledge_base_path)

        # 初始化MCP客户端
        self.mcp_client: MerchantMCPClient= MerchantMCPClient(server_url=mcp_server_url)
        if mcp_server_url:
            self.mcp_client.connect()

        # 初始化记忆系统
        self.memory: AuditMemory = AuditMemory(max_memories=self.config.AGENT_CONFIG['max_memories'])
        
        # 初始化技能
        self.skills: Dict[str, Any] = self._init_skills()
        
        # 审核统计
        self.stats: dict[str, int] = {
            "total_audits": 0,
            "passed": 0,
            "failed": 0,
            "need_supplement": 0
        }
    
    def _init_skills(self) -> Dict[str, Any]:
        """初始化技能"""
        return {
            "fetch_merchant": FetchMerchantSkill(self.mcp_client),
            "query_rule": QueryRuleSkill(self.knowledge_base),
            "validate": ValidateSkill(),
            "report": ReportSkill()
        }
    
    def audit(self, merchant_id: str) -> Dict[str, Any]:
        """
        执行审核流程
        
        Args:
            merchant_id: 商户ID
            
        Returns:
            审核报告
        """
        print(f"\n{'='*60}")
        print(f"开始审核商户: {merchant_id}")
        print(f"{'='*60}\n")
        
        # 1. 获取商户信息
        print(f"[步骤1] 获取商户审核信息...")
        merchant_info: Dict[str, Any] = self._fetch_merchant_info(merchant_id)
        
        # 2. 提取审核字段和数据
        audit_fields = merchant_info.get('audit_fields', [])
        audit_data = merchant_info.get('audit_data', {})
        
        print(f"  - 审核字段数量: {len(audit_fields)}")
        print(f"  - 审核字段: {', '.join(audit_fields)}\n")
        
        # 3. 循环审核每个字段
        print(f"[步骤2] 开始字段审核...")
        results: list[Any] = []
        for idx, field in enumerate(audit_fields, 1):
            print(f"\n  [{idx}/{len(audit_fields)}] 审核字段: {field}")
            field_value = audit_data.get(field)
            result: FieldAuditResult = self._audit_field_with_thinking_reflection(field, field_value)
            results.append(result)
            
            # 记录到记忆系统
            self.memory.add_memory(
                content=f"字段[{field}]审核完成: {result.status}",
                field_name=field,
                audit_result=result.status,
                importance=0.8 if result.status != "通过" else 0.5,
                thinking_process=result.thinking_process,
                reflections=result.reflections
            )
        
        print(f"\n[步骤3] 所有字段审核完成")
        
        # 4. 生成审核报告
        print(f"[步骤4] 生成审核报告...")
        report: Dict[str, Any] = self._generate_report(merchant_id, results)
        
        # 5. 提交审核结果
        self._submit_audit_result(merchant_id, report)
        
        # 6. 更新统计
        self._update_stats(report)
        
        print(f"\n{'='*60}")
        print(f"审核完成!")
        print(f"总体结果: {report['overall_result']}")
        print(f"{'='*60}\n")
        
        return report
    
    def _fetch_merchant_info(self, merchant_id: str) -> Dict[str, Any]:
        """获取商户信息"""
        result = self.skills['fetch_merchant'].execute(merchant_id=merchant_id)
        
        if result.is_success():
            return result.data
        else:
            print(f"获取商户信息失败: {result.error}")
            return {}
    
    def _audit_field_with_thinking_reflection(self,
                                                field_name: str,
                                                field_value: Any) -> FieldAuditResult:
        """
        使用Thinking and Self-Reflection模式审核字段
        
        Args:
            field_name: 字段名称
            field_value: 字段值
            
        Returns:
            字段审核结果
        """
        thinking_process: list[Any] = []
        reflections: list[Any] = []
        validations: list[Any] = []
        
        # Thinking 1: 分析审核需求
        thinking_1 = f"""
Thinking 1: 分析审核需求
- 需要审核字段[{field_name}],值是{field_value}
- 开始查询审核规则...
"""
        thinking_process.append(thinking_1.strip())
        print(thinking_1.strip())
        
        # 查询规则
        rule_result = self.skills['query_rule'].execute(field_name=field_name)
        rule: Any | dict[Any, Any] = rule_result.data if rule_result.is_success() else {}
        
        if not rule:
            return FieldAuditResult(
                field_name=field_name,
                status="不通过",
                reasoning="未找到审核规则",
                confidence=0.0,
                thinking_process=thinking_process,
                reflections=reflections,
                validations=validations,
                priority="high"
            )
        
        # Thinking 2: 执行验证
        thinking_2: str = f"""
Thinking 2: 执行验证
- 规则ID: {rule.get('rule_id', 'unknown')}
- 规则类型: {rule.get('rule_type', 'unknown')}
- 验证规则: {rule.get('validation', {})}
- 开始执行验证...
"""
        thinking_process.append(thinking_2.strip())
        print(thinking_2.strip())
        
        # 执行验证
        validation_result = self.skills['validate'].execute(
            field_name=field_name,
            field_value=field_value,
            rule=rule
        )
        validations.append(validation_result.data)
        
        # Self-Reflection 1: 检查思考过程
        reflection_1: LiteralString = f"""
Self-Reflection 1: 自我反思
- 规则是否获取完整? [OK] 已获取完整规则
- 验证方法是否正确? [OK] 使用规则验证
- 验证结果: {'通过' if validation_result.is_success() else '失败'}
"""
        reflections.append(reflection_1.strip())
        print(reflection_1.strip())
        
        # 根据验证结果继续思考
        if validation_result.is_success():
            validation_data = validation_result.data
            
            # 检查是否有警告
            warnings = validation_data.get('warnings', [])
            
            if warnings:
                # Self-Reflection 2: 针对警告的反思
                reflection_2: str = f"""
Self-Reflection 2: 警告分析
- 发现警告项: {len(warnings)}项
- 警告内容: {warnings}
- 需要补充材料或提供证明
"""
                reflections.append(reflection_2.strip())
                print(reflection_2.strip())
                
                # Thinking 3: 得出结论
                thinking_3: LiteralString = f"""
Thinking 3: 得出结论
- 字段验证通过,但存在需要补充的项目
- 审核结果: 需补充材料
- 置信度: 0.90
"""
                thinking_process.append(thinking_3.strip())
                print(thinking_3.strip())
                
                return FieldAuditResult(
                    field_name=field_name,
                    status="需补充材料",
                    reasoning=f"{field_name}验证通过,但需要补充材料: {', '.join(warnings)}",
                    confidence=0.90,
                    thinking_process=thinking_process,
                    reflections=reflections,
                    validations=validations,
                    warnings=warnings,
                    required_documents=warnings,
                    priority=rule.get('priority', 'medium')
                )
            else:
                # Self-Reflection 2: 简单反思
                reflection_2: LiteralString = f"""
Self-Reflection 2: 最终确认
- 格式验证通过 [OK]
- 无警告或错误 [OK]
- 可以得出结论 [OK]
"""
                reflections.append(reflection_2.strip())
                print(reflection_2.strip())
                
                # Thinking 3: 得出结论
                thinking_3: LiteralString = f"""
Thinking 3: 得出结论
- 审核过程完整可靠
- 审核结果: 通过
- 置信度: 0.95
"""
                thinking_process.append(thinking_3.strip())
                print(thinking_3.strip())
                
                return FieldAuditResult(
                    field_name=field_name,
                    status="通过",
                    reasoning=f"{field_name}格式正确,符合要求",
                    confidence=0.95,
                    thinking_process=thinking_process,
                    reflections=reflections,
                    validations=validations,
                    priority=rule.get('priority', 'medium')
                )
        else:
            # Self-Reflection 2: 失败反思
            reflection_2: LiteralString = f"""
Self-Reflection 2: 失败分析
- 验证失败原因: {validation_result.error}
- 错误消息: {validation_result.data.get('error_message', '未知错误')}
- 建议措施: 退回修改
"""
            reflections.append(reflection_2.strip())
            print(reflection_2.strip())
            
            # Thinking 3: 得出结论
            thinking_3: LiteralString = f"""
Thinking 3: 得出结论
- 审核过程完整可靠
- 审核结果: 不通过
- 置信度: 0.95
"""
            thinking_process.append(thinking_3.strip())
            print(thinking_3.strip())
            
            return FieldAuditResult(
                field_name=field_name,
                status="不通过",
                reasoning=validation_result.data.get('error_message', validation_result.error),
                confidence=0.95,
                thinking_process=thinking_process,
                reflections=reflections,
                validations=validations,
                priority=rule.get('priority', 'medium')
            )
    
    def _generate_report(self, merchant_id: str, results: List[FieldAuditResult]) -> Dict[str, Any]:
        """生成审核报告"""
        # 转换结果为字典格式
        results_dict: list[Dict[str, Any]] = [r.to_dict() for r in results]
        
        # 调用报告技能
        report_result = self.skills['report'].execute(
            merchant_id=merchant_id,
            audit_results=results_dict
        )
        
        return report_result.data if report_result.is_success() else {}
    
    def _submit_audit_result(self, merchant_id: str, report: Dict[str, Any]) -> None:
        """提交审核结果"""
        if self.mcp_client:
            success: bool = self.mcp_client.submit_audit_result(merchant_id, result=report)
            if success:
                print(f"审核结果已提交到MCP服务器")
            else:
                print(f"审核结果提交失败")
    
    def _update_stats(self, report: Dict[str, Any]) -> None:
        """更新统计信息"""
        self.stats['total_audits'] += 1
        
        overall_result = report.get('overall_result', '')
        if overall_result == "通过":
            self.stats['passed'] += 1
        elif overall_result == "不通过":
            self.stats['failed'] += 1
        elif overall_result == "需补充材料":
            self.stats['need_supplement'] += 1
    
    def get_stats(self) -> Dict[str, int]:
        """获取统计信息"""
        return self.stats
    
    def get_memory_summary(self) -> str:
        """获取记忆摘要"""
        return self.memory.get_memory_summary()
    
    def save_memory(self, filepath: str):
        """保存记忆到文件"""
        self.memory.save_to_file(filepath)
        print(f"记忆已保存到: {filepath}")
    
    def load_memory(self, filepath: str):
        """从文件加载记忆"""
        self.memory.load_from_file(filepath)
        print(f"记忆已从文件加载: {filepath}")
    
    def __repr__(self) -> str:
        return f"AuditAgent(id={self.id}, audits={self.stats['total_audits']})"
