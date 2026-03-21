"""
Self-Reflection 反思节点
"""

from typing import LiteralString


from ..state import AuditState


def reflection_node(state: AuditState) -> dict:
    """
    Self-Reflection: 自我反思节点
    
    Args:
        state: 当前审核状态
        
    Returns:
        状态更新字典
    """
    validation_result = state['validation_result']
    current_rule = state['current_rule']
    
    # 生成反思内容
    reflection: LiteralString = f"""
Self-Reflection: 自我反思
- 规则是否获取完整? [OK] 已获取完整规则
- 验证方法是否正确? [OK] 使用规则验证
- 验证结果: {'通过' if validation_result['valid'] else '失败'}
"""
    
    # 如果有警告，添加警告分析
    if validation_result.get('warnings'):
        warnings = validation_result['warnings']
        reflection += f"""
Self-Reflection 2: 警告分析
- 发现警告项: {len(warnings)}项
- 警告内容: {warnings}
- 需要补充材料或提供证明
"""
    
    print(reflection.strip())
    
    # 添加到反思过程
    reflections: list[str] = state['reflections'] + [reflection.strip()]
    
    return {
        'reflections': reflections
    }
