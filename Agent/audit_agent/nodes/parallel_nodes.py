"""
并行节点执行器 - 支持字段级别的并行审核

提供并行执行节点函数的能力，大幅提升审核效率。
"""

from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from ..state import AuditState
from ..tools.query_rule_tool import query_rule_tool
from ..tools.validate_tool import validate_tool


class ParallelNodeExecutor:
    """
    并行节点执行器
    
    使用线程池并行执行多个审核任务，提升审核效率。
    """
    
    def __init__(self, max_workers: int = 4):
        """
        初始化并行执行器
        
        Args:
            max_workers: 最大并行工作线程数
        """
        self.max_workers = max_workers
    
    def execute_parallel(
        self,
        node_func,
        items: List[Any],
        state_template: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        并行执行节点函数
        
        Args:
            node_func: 节点函数
            items: 要处理的项目列表
            state_template: 状态模板
        
        Returns:
            结果列表
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_item = {
                executor.submit(
                    self._execute_single,
                    node_func,
                    item,
                    state_template
                ): item for item in items
            }
            
            # 收集结果
            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    results.append({
                        'error': str(e),
                        'item': item,
                        'status': 'error'
                    })
        
        return results
    
    def _execute_single(
        self,
        node_func,
        item: Any,
        state_template: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        执行单个节点
        
        Args:
            node_func: 节点函数
            item: 单个项目
            state_template: 状态模板
            
        Returns:
            执行结果
        """
        # 创建临时状态
        temp_state = {**state_template, 'current_item': item}
        
        # 执行节点
        result = node_func(temp_state)
        
        return result


def parallel_field_audit_node(state: AuditState) -> dict:
    """
    并行字段审核节点
    
    使用多线程同时审核多个字段，提升审核效率。
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    audit_fields = state['audit_fields']
    merchant_info = state['merchant_info']
    
    print(f"\n=== 开始并行字段审核 ===")
    print(f"待审核字段数: {len(audit_fields)}")
    print(f"并行线程数: 4")
    
    # 按优先级分组
    high_priority = []
    medium_priority = []
    low_priority = []
    
    for field in audit_fields:
        rule = _get_field_rule(field)
        if rule:
            priority = rule.get('priority', 'medium')
            if priority == 'high':
                high_priority.append(field)
            elif priority == 'medium':
                medium_priority.append(field)
            else:
                low_priority.append(field)
        else:
            medium_priority.append(field)
    
    print(f"高优先级字段: {len(high_priority)}")
    print(f"中优先级字段: {len(medium_priority)}")
    print(f"低优先级字段: {len(low_priority)}")
    
    # 创建并行执行器
    executor = ParallelNodeExecutor(max_workers=4)
    
    # 准备状态模板
    state_template = {
        'merchant_id': state['merchant_id'],
        'merchant_info': merchant_info,
        'thinking_process': [],
        'reflections': []
    }
    
    # 并行执行高优先级字段
    if high_priority:
        print("\n--- 审核高优先级字段 ---")
        high_results = executor.execute_parallel(
            _audit_single_field,
            high_priority,
            state_template
        )
    else:
        high_results = []
    
    # 并行执行中优先级字段
    if medium_priority:
        print("\n--- 审核中优先级字段 ---")
        medium_results = executor.execute_parallel(
            _audit_single_field,
            medium_priority,
            state_template
        )
    else:
        medium_results = []
    
    # 并行执行低优先级字段
    if low_priority:
        print("\n--- 审核低优先级字段 ---")
        low_results = executor.execute_parallel(
            _audit_single_field,
            low_priority,
            state_template
        )
    else:
        low_results = []
    
    # 合并结果
    all_results = high_results + medium_results + low_results
    
    # 统计结果
    passed = sum(1 for r in all_results if r.get('status') == '通过')
    failed = sum(1 for r in all_results if r.get('status') == '不通过')
    need_supplement = sum(1 for r in all_results if r.get('status') == '需补充材料')
    
    print(f"\n=== 并行审核完成 ===")
    print(f"总计: {len(all_results)} 个字段")
    print(f"通过: {passed}, 不通过: {failed}, 需补充: {need_supplement}")
    
    return {
        'field_results': all_results,
        'metadata': {
            **state.get('metadata', {}),
            'parallel_execution': True,
            'audit_summary': {
                'total': len(all_results),
                'passed': passed,
                'failed': failed,
                'need_supplement': need_supplement
            }
        }
    }


def _audit_single_field(field_name: str, state: Dict) -> Dict[str, Any]:
    """
    审核单个字段的完整流程
    
    Args:
        field_name: 字段名称
        state: 审核状态
        
    Returns:
        字段审核结果
    """
    print(f"  [审核] {field_name}")
    
    merchant_info = state.get('merchant_info', {})
    field_value = merchant_info.get('audit_data', {}).get(field_name)
    
    # 查询规则
    rule = _get_field_rule(field_name)
    
    if not rule:
        print(f"  [警告] 未找到字段 {field_name} 的规则")
        return {
            'field_name': field_name,
            'field_value': field_value,
            'status': '需补充材料',
            'validation_result': {
                'valid': False,
                'error_message': '未找到审核规则'
            },
            'thinking_process': [f"字段 {field_name} 未配置审核规则"],
            'reflections': ['建议：配置该字段的审核规则'],
            'confidence': 0.0
        }
    
    # 验证字段
    validation_result = validate_tool.invoke({
        'field_name': field_name,
        'field_value': field_value,
        'rule': rule
    })
    
    # 生成思考过程
    thinking = _generate_thinking(field_name, field_value, rule)
    
    # 生成反思
    reflection = _generate_reflection(validation_result)
    
    # 确定状态
    if validation_result['valid']:
        if validation_result.get('warnings'):
            status = '需补充材料'
            confidence = 0.90
        else:
            status = '通过'
            confidence = 0.95
    else:
        status = '不通过'
        confidence = 0.95
    
    print(f"  [完成] {field_name} - {status} (置信度: {confidence:.0%})")
    
    return {
        'field_name': field_name,
        'field_value': field_value,
        'status': status,
        'validation_result': validation_result,
        'thinking_process': thinking,
        'reflections': [reflection],
        'confidence': confidence,
        'importance': rule.get('priority', 'medium')
    }


def _get_field_rule(field_name: str) -> Dict:
    """
    获取字段规则
    
    Args:
        field_name: 字段名称
        
    Returns:
        字段规则字典
    """
    try:
        return query_rule_tool.invoke({'field_name': field_name})
    except Exception as e:
        print(f"  [错误] 查询规则失败: {e}")
        return None


def _generate_thinking(field_name: str, value: Any, rule: Dict) -> List[str]:
    """
    生成思考过程
    
    Args:
        field_name: 字段名称
        value: 字段值
        rule: 审核规则
        
    Returns:
        思考过程列表
    """
    return [
        f"Thinking 1: 分析审核需求",
        f"- 字段: {field_name}",
        f"- 值: {value}",
        f"- 规则ID: {rule.get('rule_id', 'unknown')}",
        f"- 规则类型: {rule.get('type', 'unknown')}",
        f"",
        f"Thinking 2: 执行验证",
        f"- 应用规则: {rule.get('description', '无描述')}",
        f"- 验证方式: {rule.get('validation', '无')}",
        f"",
        f"Thinking 3: 得出结论",
        f"- 验证过程完整",
        f"- 结果基于规则判断"
    ]


def _generate_reflection(validation_result: Dict) -> str:
    """
    生成反思
    
    Args:
        validation_result: 验证结果
        
    Returns:
        反思内容
    """
    if validation_result['valid']:
        if validation_result.get('warnings'):
            return "Self-Reflection: 验证通过但有警告项，建议补充材料"
        else:
            return "Self-Reflection: 验证通过，字段完全符合规则要求"
    else:
        return f"Self-Reflection: 验证未通过 - {validation_result.get('error_message', '未知错误')}"
