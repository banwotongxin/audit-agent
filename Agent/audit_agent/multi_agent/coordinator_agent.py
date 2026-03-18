"""
协调者Agent - 多Agent协作的核心协调器

负责分配审核任务、汇总审核结果、解决Agent间的冲突。
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import asyncio


@dataclass
class AuditTask:
    """
    审核任务
    
    定义单个审核任务的属性和状态。
    """
    task_id: str                  # 任务ID
    task_type: str                # 任务类型
    target: str                   # 目标（字段/文档/业务等）
    priority: int                 # 优先级
    assigned_agent: Optional[str] = None  # 分配的Agent
    status: str = "pending"       # 状态
    result: Optional[Dict[str, Any]] = None  # 结果


class CoordinatorAgent:
    """
    协调者Agent
    
    负责任务分配、结果汇总和冲突解决，是多Agent协作的核心。
    """
    
    def __init__(self, agent_id: str):
        """
        初始化协调者Agent
        
        Args:
            agent_id: Agent唯一标识
        """
        self.agent_id = agent_id
        self.workers: Dict[str, Any] = {}  # 工作Agent池
        self.task_queue: List[AuditTask] = []
        self.results: Dict[str, List[Dict]] = {}
        
        print(f"协调者Agent初始化完成: {agent_id}")
    
    def register_worker(self, worker_agent: Any):
        """
        注册工作Agent
        
        Args:
            worker_agent: 工作Agent实例
        """
        from .agent_roles import AgentRole
        
        role = worker_agent.role
        self.workers[role.value] = worker_agent
        
        print(f"已注册工作Agent: {role.value}")
    
    def allocate_tasks(
        self,
        merchant_info: Dict[str, Any]
    ) -> List[AuditTask]:
        """
        分配审核任务
        
        根据商户信息创建审核任务并分配给合适的Agent。
        
        Args:
            merchant_info: 商户信息
            
        Returns:
            任务列表
        """
        print(f"\n=== 协调者开始分配任务 ===")
        
        tasks = []
        
        # 1. 字段审核任务
        audit_fields = merchant_info.get('audit_fields', [])
        print(f"字段审核任务: {len(audit_fields)} 个")
        
        for field in audit_fields:
            task = AuditTask(
                task_id=f"field_{field}",
                task_type="field_audit",
                target=field,
                priority=self._get_field_priority(field)
            )
            tasks.append(task)
        
        # 2. 业务逻辑审核任务
        business_tasks = self._create_business_tasks(merchant_info)
        print(f"业务审核任务: {len(business_tasks)} 个")
        tasks.extend(business_tasks)
        
        # 3. 风险评估任务
        risk_tasks = self._create_risk_tasks(merchant_info)
        print(f"风险审核任务: {len(risk_tasks)} 个")
        tasks.extend(risk_tasks)
        
        # 4. 文档验证任务
        doc_tasks = self._create_document_tasks(merchant_info)
        print(f"文档审核任务: {len(doc_tasks)} 个")
        tasks.extend(doc_tasks)
        
        # 按优先级排序
        tasks.sort(key=lambda t: t.priority)
        
        print(f"总任务数: {len(tasks)}")
        print(f"=== 任务分配完成 ===\n")
        
        return tasks
    
    async def execute_parallel(
        self,
        tasks: List[AuditTask]
    ) -> Dict[str, Any]:
        """
        并行执行任务
        
        Args:
            tasks: 任务列表
            
        Returns:
            执行结果
        """
        print(f"\n=== 开始并行执行任务 ===")
        
        # 按类型分组
        task_groups = self._group_tasks_by_type(tasks)
        
        # 为每个任务分配Agent
        for task in tasks:
            task.assigned_agent = self._assign_agent(task)
        
        # 并行执行
        execution_tasks = []
        for task in tasks:
            if task.assigned_agent:
                worker = self.workers[task.assigned_agent]
                execution_tasks.append(
                    self._execute_task(worker, task)
                )
        
        # 等待所有任务完成
        results = await asyncio.gather(*execution_tasks, return_exceptions=True)
        
        # 收集结果
        for task, result in zip(tasks, results):
            if isinstance(result, Exception):
                task.result = {
                    'error': str(result),
                    'status': 'error'
                }
                task.status = "error"
            else:
                task.result = result
                task.status = "completed"
        
        print(f"任务执行完成: {len(tasks)} 个")
        print(f"=== 并行执行完成 ===\n")
        
        return {
            'tasks': tasks,
            'results': {task.task_id: task.result for task in tasks}
        }
    
    async def _execute_task(
        self,
        worker: Any,
        task: AuditTask
    ) -> Dict[str, Any]:
        """
        执行单个任务
        
        Args:
            worker: 工作Agent
            task: 审核任务
            
        Returns:
            任务结果
        """
        try:
            return await worker.audit(task.target)
        except Exception as e:
            print(f"任务执行失败 {task.task_id}: {e}")
            raise
    
    def aggregate_results(
        self,
        task_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        汇总所有Agent的审核结果
        
        Args:
            task_results: 所有任务结果
            
        Returns:
            汇总结果
        """
        print(f"\n=== 协调者汇总审核结果 ===")
        
        all_field_results = []
        business_results = []
        risk_results = []
        document_results = []
        
        # 分类收集结果
        for task_id, result in task_results.items():
            if task_id.startswith("field_"):
                all_field_results.append(result)
            elif task_id.startswith("business_"):
                business_results.append(result)
            elif task_id.startswith("risk_"):
                risk_results.append(result)
            elif task_id.startswith("doc_"):
                document_results.append(result)
        
        # 汇总各类结果
        field_summary = self._summarize_field_results(all_field_results)
        business_summary = self._summarize_business_results(business_results)
        risk_summary = self._summarize_risk_results(risk_results)
        document_summary = self._summarize_document_results(document_results)
        
        # 综合判断
        overall_result = self._make_final_decision(
            field_summary,
            business_summary,
            risk_summary,
            document_summary
        )
        
        print(f"字段审核: 通过 {field_summary['passed']}/{field_summary['total']}")
        print(f"业务审核: 通过 {business_summary['passed']}/{business_summary['checks']}")
        print(f"风险评估: {risk_summary['risk_level']}")
        print(f"文档验证: {'完整' if document_summary['complete'] else '不完整'}")
        print(f"最终结论: {overall_result}")
        print(f"=== 结果汇总完成 ===\n")
        
        return {
            'overall_result': overall_result,
            'field_audit': field_summary,
            'business_audit': business_summary,
            'risk_audit': risk_summary,
            'document_audit': document_summary,
            'field_results': all_field_results,
            'business_results': business_results,
            'risk_results': risk_results,
            'document_results': document_results
        }
    
    def resolve_conflicts(
        self,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        解决Agent间的结果冲突
        
        Args:
            results: 多个Agent的结果列表
            
        Returns:
            解决冲突后的最终结果
        """
        from collections import Counter
        
        # 收集所有决策
        decisions = [r.get('decision') for r in results if r.get('decision')]
        
        if not decisions:
            return {
                'final_decision': '需人工审核',
                'conflict_resolved': False
            }
        
        # 投票机制
        decision_count = Counter(decisions)
        majority_decision = decision_count.most_common(1)[0][0]
        
        # 如果存在分歧
        if len(decision_count) > 1:
            print(f"\n检测到决策冲突: {dict(decision_count)}")
            
            # 根据优先级权重决定
            weighted_decision = self._weighted_vote(results)
            print(f"加权投票结果: {weighted_decision}")
            
            return {
                'final_decision': weighted_decision,
                'conflict_resolved': True,
                'original_decisions': decisions,
                'vote_distribution': dict(decision_count)
            }
        
        return {
            'final_decision': majority_decision,
            'conflict_resolved': False,
            'unanimous': True
        }
    
    # ==================== 辅助方法 ====================
    
    def _get_field_priority(self, field_name: str) -> int:
        """获取字段优先级"""
        priority_map = {
            "营业执照号": 1,
            "法人姓名": 1,
            "经营范围": 2,
            "注册地址": 3,
            "联系电话": 3
        }
        return priority_map.get(field_name, 5)
    
    def _create_business_tasks(
        self,
        merchant_info: Dict
    ) -> List[AuditTask]:
        """创建业务审核任务"""
        tasks = []
        
        # 经营范围与行业类型匹配检查
        tasks.append(AuditTask(
            task_id="business_scope_industry_match",
            task_type="business_audit",
            target="scope_industry_match",
            priority=2
        ))
        
        return tasks
    
    def _create_risk_tasks(
        self,
        merchant_info: Dict
    ) -> List[AuditTask]:
        """创建风险评估任务"""
        tasks = []
        
        # 黑名单检查
        tasks.append(AuditTask(
            task_id="risk_blacklist_check",
            task_type="risk_audit",
            target="blacklist",
            priority=1
        ))
        
        # 高风险关键词检查
        tasks.append(AuditTask(
            task_id="risk_keyword_check",
            task_type="risk_audit",
            target="keywords",
            priority=2
        ))
        
        return tasks
    
    def _create_document_tasks(
        self,
        merchant_info: Dict
    ) -> List[AuditTask]:
        """创建文档验证任务"""
        tasks = []
        
        # 证照完整性检查
        tasks.append(AuditTask(
            task_id="doc_completeness_check",
            task_type="document_audit",
            target="completeness",
            priority=2
        ))
        
        return tasks
    
    def _group_tasks_by_type(
        self,
        tasks: List[AuditTask]
    ) -> Dict[str, List[AuditTask]]:
        """按类型分组任务"""
        groups = {}
        for task in tasks:
            if task.task_type not in groups:
                groups[task.task_type] = []
            groups[task.task_type].append(task)
        return groups
    
    def _assign_agent(self, task: AuditTask) -> str:
        """为任务分配合适的Agent"""
        from .agent_roles import AgentRole
        
        type_to_role = {
            "field_audit": AgentRole.FIELD_AUDITOR.value,
            "business_audit": AgentRole.BUSINESS_AUDITOR.value,
            "risk_audit": AgentRole.RISK_AUDITOR.value,
            "document_audit": AgentRole.DOCUMENT_AUDITOR.value
        }
        return type_to_role.get(task.task_type)
    
    def _summarize_field_results(self, results: List[Dict]) -> Dict:
        """汇总字段审核结果"""
        passed = sum(1 for r in results if r and r.get('valid', False))
        return {
            'total': len(results),
            'passed': passed,
            'failed': len(results) - passed
        }
    
    def _summarize_business_results(self, results: List[Dict]) -> Dict:
        """汇总业务审核结果"""
        passed = sum(1 for r in results if r and r.get('valid', False))
        return {
            'checks': len(results),
            'passed': passed
        }
    
    def _summarize_risk_results(self, results: List[Dict]) -> Dict:
        """汇总风险评估结果"""
        risk_level = "low"
        
        for r in results:
            if not r:
                continue
                
            r_level = r.get('risk_level', 'low')
            if r_level == 'high':
                risk_level = 'high'
                break
            elif r_level == 'medium' and risk_level != 'high':
                risk_level = 'medium'
        
        return {
            'risk_level': risk_level,
            'checks': len(results)
        }
    
    def _summarize_document_results(self, results: List[Dict]) -> Dict:
        """汇总文档验证结果"""
        complete = all(
            r.get('complete', False) for r in results if r
        )
        return {
            'complete': complete,
            'checks': len(results)
        }
    
    def _make_final_decision(
        self,
        field_summary: Dict,
        business_summary: Dict,
        risk_summary: Dict,
        document_summary: Dict
    ) -> str:
        """做出最终决策"""
        # 字段审核失败
        if field_summary['failed'] > 0:
            return "不通过"
        
        # 高风险
        if risk_summary['risk_level'] == 'high':
            return "不通过"
        
        # 文档不完整
        if not document_summary['complete']:
            return "需补充材料"
        
        # 业务逻辑未通过
        if business_summary['passed'] < business_summary['checks']:
            return "需补充材料"
        
        return "通过"
    
    def _weighted_vote(self, results: List[Dict]) -> str:
        """加权投票"""
        weights = {
            'field_audit': 0.30,
            'business_audit': 0.25,
            'risk_audit': 0.25,
            'document_audit': 0.20
        }
        
        vote_scores = {"通过": 0.0, "不通过": 0.0, "需补充材料": 0.0}
        
        for result in results:
            decision = result.get('decision', '不通过')
            audit_type = result.get('audit_type', 'field_audit')
            weight = weights.get(audit_type, 0.25)
            vote_scores[decision] += weight
        
        return max(vote_scores, key=vote_scores.get)
