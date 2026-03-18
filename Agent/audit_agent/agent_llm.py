"""
审核Agent核心实现 - LLM增强版本

基于LangGraph StateGraph，集成LLM推理能力和混合决策引擎。
"""

from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver

from .state import AuditState, create_initial_state
from .nodes import (
    fetch_merchant_node,
    init_audit_node,
    select_field_node,
    llm_thinking_node_1,
    llm_thinking_node_2,
    llm_thinking_node_3,
    query_rule_node,
    validate_field_node,
    llm_reflection_node,
    record_result_node,
    generate_report_node
)
from .knowledge_base import KnowledgeBaseManager
from .mcp_client import MerchantMCPClient
from .tools import (
    fetch_merchant_tool,
    query_rule_tool,
    validate_tool,
    report_tool
)
from .engines import HybridDecisionEngine
from .llm_provider import LLMManager, create_llm_provider, LLMConfig
from .config import AuditConfig


def should_continue_audit(state: AuditState) -> str:
    """
    条件边：判断是否继续审核下一个字段
    
    Args:
        state: 当前审核状态
        
    Returns:
        下一个节点名称
    """
    field_index = state['field_index']
    audit_fields = state['audit_fields']
    
    # 如果还有字段未审核，继续审核
    if field_index < len(audit_fields):
        return "continue_audit"
    else:
        # 所有字段审核完成，生成报告
        return "generate_report"


class AuditAgentLLM:
    """
    LLM增强的审核Agent
    
    使用LLM增强思考节点和混合决策引擎，提供更智能的审核能力。
    """
    
    def __init__(self,
                 agent_id: str,
                 knowledge_base_path: Optional[str] = None,
                 mcp_server_url: Optional[str] = None,
                 use_memory: bool = True,
                 llm_provider: str = "mock",
                 llm_config: Optional[LLMConfig] = None):
        """
        初始化LLM增强的审核Agent
        
        Args:
            agent_id: Agent唯一标识
            knowledge_base_path: 知识库规则文件路径
            mcp_server_url: MCP服务器地址
            use_memory: 是否启用记忆系统
            llm_provider: LLM提供者类型 ('openai', 'anthropic', 'mock')
            llm_config: LLM配置
        """
        self.id = agent_id
        self.use_memory = use_memory
        
        # 初始化知识库
        self.knowledge_base = KnowledgeBaseManager(knowledge_base_path)
        
        # 初始化MCP客户端
        self.mcp_client = None
        if mcp_server_url:
            self.mcp_client = MerchantMCPClient(mcp_server_url)
            self.mcp_client.connect()
        
        # 设置工具的全局依赖
        self._setup_tools()
        
        # 初始化LLM提供者
        self._setup_llm(llm_provider, llm_config)
        
        # 初始化混合决策引擎
        self._setup_decision_engine()
        
        # 构建工作流图
        self.workflow = self._build_workflow()
        
        # 编译图（可选：添加记忆）
        self.app = self._compile_workflow()
        
        # 审核统计
        self.stats = {
            "total_audits": 0,
            "passed": 0,
            "failed": 0,
            "need_supplement": 0
        }
        
        print(f"LLM增强审核Agent初始化完成: {agent_id}")
        print(f"- LLM提供者: {llm_provider}")
        print(f"- 混合决策引擎: 已启用")
    
    def _setup_tools(self):
        """设置工具的全局依赖"""
        # 导入工具设置函数
        from .tools.fetch_merchant_tool import set_mcp_client
        from .tools.query_rule_tool import set_knowledge_base
        
        # 设置全局依赖
        set_mcp_client(self.mcp_client)
        set_knowledge_base(self.knowledge_base)
    
    def _setup_llm(self, provider_type: str, config: Optional[LLMConfig]):
        """
        设置LLM提供者
        
        Args:
            provider_type: 提供者类型
            config: LLM配置
        """
        llm_manager = LLMManager()
        
        # 使用默认配置或自定义配置
        if config is None:
            # 从AuditConfig获取配置
            llm_config_dict = AuditConfig.get_config("LLM_CONFIG", {})
            provider_config = llm_config_dict.get(provider_type, {})
            
            config = LLMConfig(
                model_name=provider_config.get("model", "gpt-4-turbo-preview"),
                temperature=provider_config.get("temperature", 0.0),
                max_tokens=provider_config.get("max_tokens", 2000)
            )
        
        # 创建并注册提供者
        provider = create_llm_provider(provider_type, config)
        llm_manager.register_provider("default", provider, is_default=True)
        
        print(f"LLM提供者已注册: {provider_type}")
    
    def _setup_decision_engine(self):
        """设置混合决策引擎"""
        hybrid_config = AuditConfig.get_config("HYBRID_DECISION_CONFIG", {})
        
        self.decision_engine = HybridDecisionEngine(
            rule_weight=hybrid_config.get("rule_weight", 0.6),
            llm_weight=hybrid_config.get("llm_weight", 0.4),
            confidence_threshold=hybrid_config.get("confidence_threshold", 0.85)
        )
        
        print(f"混合决策引擎已初始化")
    
    def _build_workflow(self) -> StateGraph:
        """
        构建LLM增强的审核工作流图
        
        Returns:
            StateGraph工作流图
        """
        # 创建图
        workflow = StateGraph(AuditState)
        
        # 添加节点（使用LLM增强节点）
        workflow.add_node("fetch_merchant", fetch_merchant_node)
        workflow.add_node("init_audit", init_audit_node)
        workflow.add_node("select_field", select_field_node)
        workflow.add_node("thinking_1", llm_thinking_node_1)  # LLM增强
        workflow.add_node("query_rule", query_rule_node)
        workflow.add_node("thinking_2", llm_thinking_node_2)  # LLM增强
        workflow.add_node("validate_field", validate_field_node)
        workflow.add_node("reflection", llm_reflection_node)  # LLM增强
        workflow.add_node("thinking_3", llm_thinking_node_3)  # LLM增强
        workflow.add_node("record_result", record_result_node)
        workflow.add_node("generate_report", generate_report_node)
        
        # 设置入口点
        workflow.set_entry_point("fetch_merchant")
        
        # 添加顺序边
        workflow.add_edge("fetch_merchant", "init_audit")
        workflow.add_edge("init_audit", "select_field")
        workflow.add_edge("select_field", "thinking_1")
        workflow.add_edge("thinking_1", "query_rule")
        workflow.add_edge("query_rule", "thinking_2")
        workflow.add_edge("thinking_2", "validate_field")
        workflow.add_edge("validate_field", "reflection")
        workflow.add_edge("reflection", "thinking_3")
        workflow.add_edge("thinking_3", "record_result")
        
        # 添加条件边（循环控制）
        workflow.add_conditional_edges(
            "record_result",
            should_continue_audit,
            {
                "continue_audit": "select_field",  # 继续审核下一个字段
                "generate_report": "generate_report"  # 所有字段审核完成
            }
        )
        
        # 添加结束边
        workflow.add_edge("generate_report", END)
        
        return workflow
    
    def _compile_workflow(self):
        """
        编译工作流图
        
        Returns:
            编译后的应用
        """
        if self.use_memory:
            # 使用内存数据库保存状态
            checkpointer = SqliteSaver.from_conn_string(":memory:")
            return self.workflow.compile(checkpointer=checkpointer)
        else:
            return self.workflow.compile()
    
    def audit(self, merchant_id: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        执行LLM增强的审核流程
        
        Args:
            merchant_id: 商户ID
            thread_id: 线程ID（用于记忆系统，可选）
            
        Returns:
            审核报告
        """
        # 创建初始状态
        initial_state = create_initial_state(merchant_id)
        
        # 配置（用于记忆系统）
        config = {}
        if thread_id:
            config["configurable"] = {"thread_id": thread_id}
        
        # 执行工作流
        final_state = self.app.invoke(initial_state, config=config)
        
        # 获取报告
        report = final_state.get('report', {})
        
        # 应用混合决策引擎进行最终决策
        report = self._apply_hybrid_decision(report, final_state)
        
        # 更新统计
        self._update_stats(report)
        
        return report
    
    def _apply_hybrid_decision(
        self, 
        report: Dict[str, Any], 
        final_state: AuditState
    ) -> Dict[str, Any]:
        """
        应用混合决策引擎优化报告
        
        Args:
            report: 原始审核报告
            final_state: 最终状态
            
        Returns:
            优化后的报告
        """
        # 对每个字段结果应用混合决策
        field_results = report.get('field_results', [])
        
        for result in field_results:
            # 如果有LLM判断，应用混合决策
            if result.get('validation_result', {}).get('llm_judgment'):
                hybrid_decision = self.decision_engine.make_decision_with_fallback(
                    rule_result=result['validation_result'],
                    llm_judgment=result['validation_result'].get('llm_judgment'),
                    field_importance=result.get('importance', 'medium')
                )
                
                # 更新结果
                result['hybrid_decision'] = hybrid_decision
                result['confidence'] = hybrid_decision['confidence']
        
        # 重新计算总体结果
        report['field_results'] = field_results
        report['metadata']['hybrid_decision_enabled'] = True
        
        return report
    
    def _update_stats(self, report: Dict[str, Any]):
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
    
    def get_state(self, thread_id: str) -> Optional[AuditState]:
        """
        获取指定线程的状态（用于记忆系统）
        
        Args:
            thread_id: 线程ID
            
        Returns:
            审核状态
        """
        if self.use_memory:
            config = {"configurable": {"thread_id": thread_id}}
            return self.app.get_state(config)
        return None
    
    def visualize(self, output_file: str = "workflow_llm.png"):
        """
        可视化工作流图
        
        Args:
            output_file: 输出文件路径
        """
        try:
            # 尝试生成可视化图
            if hasattr(self.app, 'get_graph'):
                graph = self.app.get_graph()
                graph.draw(output_file)
                print(f"工作流图已保存到: {output_file}")
            else:
                print("当前LangGraph版本不支持可视化功能")
        except Exception as e:
            print(f"可视化失败: {e}")
    
    def __repr__(self) -> str:
        return f"AuditAgentLLM(id={self.id}, audits={self.stats['total_audits']})"
