"""
简化版审核Agent - 单Agent + StateGraph架构
优化点：
1. 移除复杂依赖，确保可运行
2. 简化工作流，保留核心功能
3. 支持批量审核和统计
"""

import json
import re
from datetime import datetime
from typing import Dict, Any, List, Optional, TypedDict
from pathlib import Path


class AuditState(TypedDict):
    """审核状态"""
    merchant_id: str
    merchant_info: Dict[str, Any]
    audit_fields: List[str]
    current_field: Optional[str]
    current_field_value: Any
    field_index: int
    field_results: List[Dict[str, Any]]
    current_rule: Optional[Dict[str, Any]]
    report: Optional[Dict[str, Any]]
    errors: List[str]
    metadata: Dict[str, Any]


class SimplifiedAuditAgent:
    """
    简化版审核Agent
    
    基于规则引擎的智能审核系统，特点：
    - 单Agent架构，简洁高效
    - 规则引擎 + 模式匹配
    - 支持字段、业务、风险三层审核
    - 可扩展的LLM增强
    """
    
    def __init__(self, knowledge_base_path: Optional[str] = None):
        """
        初始化审核Agent
        
        Args:
            knowledge_base_path: 知识库路径
        """
        self.agent_id = f"audit_agent_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 加载规则
        self.rules = self._load_rules(knowledge_base_path)
        self.rules_by_field = self._index_rules()
        
        # 统计信息
        self.stats = {
            "total_audits": 0,
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "start_time": datetime.now().isoformat()
        }
        
        print(f"✓ 审核Agent初始化完成")
        print(f"  - Agent ID: {self.agent_id}")
        print(f"  - 规则数量: {len(self.rules)}")
        print(f"  - 字段覆盖: {len(self.rules_by_field)} 个字段\n")
    
    def _load_rules(self, knowledge_base_path: Optional[str]) -> List[Dict]:
        """加载审核规则"""
        if knowledge_base_path is None:
            knowledge_base_path = Path(__file__).parent / "knowledge_base" / "audit_rules_international.json"
        
        try:
            with open(knowledge_base_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('rules', [])
        except Exception as e:
            print(f"警告: 规则加载失败，使用内置规则: {e}")
            return self._get_builtin_rules()
    
    def _get_builtin_rules(self) -> List[Dict]:
        """内置基础规则"""
        return [
            {
                "rule_id": "RULE_001",
                "field_name": "legal_entity_name",
                "rule_type": "field",
                "validation": {"required": True, "min_length": 2, "max_length": 200},
                "error_message": "公司名称不能为空且长度需在2-200字符之间",
                "priority": "high"
            },
            {
                "rule_id": "RULE_002",
                "field_name": "email",
                "rule_type": "field",
                "validation": {"required": True, "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"},
                "error_message": "邮箱格式不正确",
                "priority": "high"
            },
            {
                "rule_id": "RULE_003",
                "field_name": "contact_phone",
                "rule_type": "field",
                "validation": {"required": True, "pattern": r"^\+[1-9]\d{1,14}$"},
                "error_message": "联系电话必须为国际格式(如+86...)",
                "priority": "high"
            }
        ]
    
    def _index_rules(self) -> Dict[str, List[Dict]]:
        """按字段索引规则"""
        index = {}
        for rule in self.rules:
            field = rule.get('field_name')
            if field:
                if field not in index:
                    index[field] = []
                index[field].append(rule)
        return index
    
    def audit(self, merchant_id: str, merchant_data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行审核
        
        Args:
            merchant_id: 商户ID
            merchant_data: 商户数据（如果为None，从文件加载）
            
        Returns:
            审核报告
        """
        print(f"\n{'='*80}")
        print(f"开始审核商户: {merchant_id}")
        print(f"{'='*80}\n")
        
        # 1. 获取商户数据
        if merchant_data is None:
            merchant_data = self._fetch_merchant(merchant_id)
        
        if not merchant_data:
            return self._create_error_report(merchant_id, "商户数据不存在")
        
        # 2. 初始化状态
        state = self._init_state(merchant_id, merchant_data)
        
        # 3. 执行审核流程（模拟StateGraph节点流转）
        state = self._fetch_merchant_node(state)
        state = self._init_audit_node(state)
        
        # 逐个字段审核
        while state['field_index'] < len(state['audit_fields']):
            state = self._select_field_node(state)
            state = self._validate_field_node(state)
            state = self._record_result_node(state)
        
        # 4. 生成报告
        state = self._generate_report_node(state)
        
        # 5. 更新统计
        self._update_stats(state['report'])
        
        return state['report']
    
    def _init_state(self, merchant_id: str, merchant_data: Dict) -> AuditState:
        """初始化审核状态"""
        return AuditState(
            merchant_id=merchant_id,
            merchant_info=merchant_data,
            audit_fields=merchant_data.get('audit_fields', []),
            current_field=None,
            current_field_value=None,
            field_index=0,
            field_results=[],
            current_rule=None,
            report=None,
            errors=[],
            metadata={
                'start_time': datetime.now().isoformat(),
                'agent_id': self.agent_id
            }
        )
    
    def _fetch_merchant(self, merchant_id: str) -> Optional[Dict]:
        """获取商户数据"""
        merchants_file = Path(__file__).parent / "knowledge_base" / "merchant_data_international.json"
        
        try:
            with open(merchants_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                merchants = data.get('merchants', [])
                
                for merchant in merchants:
                    if merchant.get('merchant_id') == merchant_id:
                        return merchant
                
                print(f"错误: 未找到商户 {merchant_id}")
                return None
        except Exception as e:
            print(f"错误: 加载商户数据失败: {e}")
            return None
    
    def _fetch_merchant_node(self, state: AuditState) -> AuditState:
        """获取商户节点"""
        merchant_id = state['merchant_id']
        merchant_info = state['merchant_info']
        
        print(f"[节点1] 获取商户信息")
        print(f"  - 商户ID: {merchant_id}")
        print(f"  - 公司名称: {merchant_info.get('audit_data', {}).get('legal_entity_name', 'N/A')}")
        print(f"  - 审核字段数: {len(state['audit_fields'])}")
        
        return state
    
    def _init_audit_node(self, state: AuditState) -> AuditState:
        """初始化审核节点"""
        print(f"\n[节点2] 初始化审核")
        print(f"  - 开始逐字段审核...")
        
        return state
    
    def _select_field_node(self, state: AuditState) -> AuditState:
        """选择字段节点"""
        field_index = state['field_index']
        audit_fields = state['audit_fields']
        
        if field_index < len(audit_fields):
            field_name = audit_fields[field_index]
            field_value = state['merchant_info'].get('audit_data', {}).get(field_name)
            
            state['current_field'] = field_name
            state['current_field_value'] = field_value
            state['field_index'] = field_index + 1
            
            print(f"\n[字段 {field_index + 1}/{len(audit_fields)}] {field_name}")
            print(f"  值: {field_value}")
        
        return state
    
    def _validate_field_node(self, state: AuditState) -> AuditState:
        """验证字段节点"""
        field_name = state['current_field']
        field_value = state['current_field_value']
        
        # 获取规则
        rules = self.rules_by_field.get(field_name, [])
        
        if not rules:
            result = {
                'field_name': field_name,
                'status': 'skip',
                'message': '无验证规则',
                'violations': [],
                'value': field_value
            }
        else:
            # 执行验证
            violations = []
            for rule in rules:
                violation = self._apply_rule(rule, field_value, state['merchant_info'].get('audit_data', {}))
                if violation:
                    violations.append(violation)
            
            # 确定状态
            if not violations:
                status = 'pass'
                message = '✓ 验证通过'
            else:
                high_priority = any(v['priority'] == 'high' for v in violations)
                status = 'fail' if high_priority else 'warning'
                message = f"✗ {violations[0]['message']}"
            
            result = {
                'field_name': field_name,
                'status': status,
                'message': message,
                'violations': violations,
                'value': field_value
            }
        
        state['field_results'].append(result)
        print(f"  结果: {message}")
        
        return state
    
    def _apply_rule(self, rule: Dict, value: Any, audit_data: Dict) -> Optional[Dict]:
        """应用规则"""
        validation = rule.get('validation', {})
        rule_type = rule.get('rule_type')
        
        # 必填检查
        if validation.get('required', False):
            if value is None or value == '' or value == []:
                return {
                    'rule_id': rule['rule_id'],
                    'priority': rule['priority'],
                    'message': rule.get('error_message', '必填字段为空')
                }
        
        # 如果值为空且非必填，跳过
        if value is None or value == '' or value == []:
            if not validation.get('required', False):
                return None
        
        # 字段验证
        if rule_type == 'field':
            # 模式匹配
            if 'pattern' in validation:
                if not re.match(validation['pattern'], str(value)):
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': rule.get('error_message', '格式不正确')
                    }
            
            # 长度检查
            if isinstance(value, str):
                min_len = validation.get('min_length')
                max_len = validation.get('max_length')
                
                if min_len and len(value) < min_len:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"长度不能少于{min_len}字符"
                    }
                
                if max_len and len(value) > max_len:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"长度不能超过{max_len}字符"
                    }
            
            # 允许值检查
            if 'allowed_values' in validation:
                if value not in validation['allowed_values']:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"值不在允许范围内"
                    }
        
        # 业务规则
        elif rule_type == 'business':
            # 列表项数检查
            if isinstance(value, list):
                min_items = validation.get('min_items')
                if min_items and len(value) < min_items:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"至少需要{min_items}项"
                    }
            
            # 制裁国家检查
            if 'sanctioned_countries' in validation:
                if isinstance(value, list):
                    sanctioned = validation['sanctioned_countries']
                    found = [c for c in value if c in sanctioned]
                    if found:
                        return {
                            'rule_id': rule['rule_id'],
                            'priority': rule['priority'],
                            'message': f"包含受制裁国家: {', '.join(found)}"
                        }
        
        # 风险规则
        elif rule_type == 'risk':
            # 黑名单关键词
            if 'blacklist_keywords' in validation:
                text = str(value).lower()
                blacklist = validation['blacklist_keywords']
                found = [kw for kw in blacklist if kw.lower() in text]
                if found:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"发现禁止关键词: {', '.join(found)}"
                    }
            
            # 允许值检查
            if 'allowed_values' in validation:
                if value not in validation['allowed_values']:
                    return {
                        'rule_id': rule['rule_id'],
                        'priority': rule['priority'],
                        'message': f"状态值无效"
                    }
        
        return None
    
    def _record_result_node(self, state: AuditState) -> AuditState:
        """记录结果节点"""
        # 简单记录，不做额外处理
        return state
    
    def _generate_report_node(self, state: AuditState) -> AuditState:
        """生成报告节点"""
        print(f"\n[节点3] 生成审核报告")
        
        field_results = state['field_results']
        
        # 统计
        passed = sum(1 for r in field_results if r['status'] == 'pass')
        failed = sum(1 for r in field_results if r['status'] == 'fail')
        warnings = sum(1 for r in field_results if r['status'] == 'warning')
        skipped = sum(1 for r in field_results if r['status'] == 'skip')
        
        # 总体结果
        if failed > 0:
            overall_result = "不通过"
            overall_risk = "high"
        elif warnings > 0:
            overall_result = "需补充材料"
            overall_risk = "medium"
        else:
            overall_result = "通过"
            overall_risk = "low"
        
        # 计算得分
        total_fields = len(field_results)
        score = (passed / total_fields * 100) if total_fields > 0 else 0
        
        # 构建报告
        report = {
            'merchant_id': state['merchant_id'],
            'company_name': state['merchant_info'].get('audit_data', {}).get('legal_entity_name', 'N/A'),
            'audit_time': datetime.now().isoformat(),
            'agent_id': self.agent_id,
            'overall_result': overall_result,
            'overall_risk': overall_risk,
            'score': round(score, 2),
            'summary': {
                'total_fields': total_fields,
                'passed': passed,
                'failed': failed,
                'warnings': warnings,
                'skipped': skipped
            },
            'field_results': field_results,
            'failed_fields': [r for r in field_results if r['status'] == 'fail'],
            'warning_fields': [r for r in field_results if r['status'] == 'warning']
        }
        
        state['report'] = report
        
        # 打印摘要
        print(f"\n{'='*80}")
        print(f"审核完成 - 商户: {state['merchant_id']}")
        print(f"{'='*80}")
        print(f"总体结果: {overall_result}")
        print(f"风险等级: {overall_risk}")
        print(f"审核得分: {score:.1f}/100")
        print(f"\n字段统计:")
        print(f"  ✓ 通过: {passed}/{total_fields}")
        print(f"  ✗ 失败: {failed}/{total_fields}")
        print(f"  ⚠ 警告: {warnings}/{total_fields}")
        print(f"  - 跳过: {skipped}/{total_fields}")
        
        if failed > 0:
            print(f"\n失败字段:")
            for r in report['failed_fields']:
                print(f"  ✗ {r['field_name']}: {r['message']}")
        
        if warnings > 0:
            print(f"\n警告字段:")
            for r in report['warning_fields']:
                print(f"  ⚠ {r['field_name']}: {r['message']}")
        
        print(f"\n{'='*80}\n")
        
        return state
    
    def _create_error_report(self, merchant_id: str, error_msg: str) -> Dict[str, Any]:
        """创建错误报告"""
        return {
            'merchant_id': merchant_id,
            'overall_result': '审核异常',
            'overall_risk': 'unknown',
            'score': 0,
            'error': error_msg,
            'audit_time': datetime.now().isoformat()
        }
    
    def _update_stats(self, report: Dict[str, Any]):
        """更新统计"""
        self.stats['total_audits'] += 1
        
        result = report.get('overall_result', '')
        if result == "通过":
            self.stats['passed'] += 1
        elif result == "不通过":
            self.stats['failed'] += 1
        elif result == "需补充材料":
            self.stats['warnings'] += 1
    
    def batch_audit(self, merchant_ids: List[str]) -> Dict[str, Any]:
        """
        批量审核
        
        Args:
            merchant_ids: 商户ID列表
            
        Returns:
            批量审核报告
        """
        print(f"\n{'='*80}")
        print(f"批量审核开始")
        print(f"{'='*80}")
        print(f"商户数量: {len(merchant_ids)}\n")
        
        results = []
        for merchant_id in merchant_ids:
            report = self.audit(merchant_id)
            results.append(report)
        
        # 汇总报告
        summary = {
            'total': len(results),
            'passed': sum(1 for r in results if r.get('overall_result') == '通过'),
            'failed': sum(1 for r in results if r.get('overall_result') == '不通过'),
            'warnings': sum(1 for r in results if r.get('overall_result') == '需补充材料'),
            'avg_score': sum(r.get('score', 0) for r in results) / len(results) if results else 0,
            'results': results
        }
        
        print(f"\n{'='*80}")
        print(f"批量审核完成")
        print(f"{'='*80}")
        print(f"总数: {summary['total']}")
        print(f"通过: {summary['passed']} ({summary['passed']/summary['total']*100:.1f}%)")
        print(f"不通过: {summary['failed']} ({summary['failed']/summary['total']*100:.1f}%)")
        print(f"需补充: {summary['warnings']} ({summary['warnings']/summary['total']*100:.1f}%)")
        print(f"平均得分: {summary['avg_score']:.1f}/100")
        print(f"{'='*80}\n")
        
        return summary
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.stats


# 示例用法
if __name__ == "__main__":
    # 创建Agent
    agent = SimplifiedAuditAgent()
    
    # 单个商户审核
    report = agent.audit("INT_M001")
    
    # 获取统计
    stats = agent.get_stats()
    print(f"\n统计信息: {stats}")
