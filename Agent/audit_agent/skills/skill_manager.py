"""
Skill管理器 - 统一管理和调度所有审核技能

该管理器提供:
- 技能注册和发现
- 自动选择合适的技能
- 技能执行和结果聚合
- 回退机制
"""

from typing import Dict, Any, List
import json
from datetime import datetime

# 导入所有技能
from .sanctions_screening_skill import SanctionsScreeningSkill
from .ubo_analysis_skill import UBOAnalysisSkill
from .payment_license_verification_skill import PaymentLicenseVerificationSkill
from .data_compliance_skill import DataComplianceSkill
from .emerging_business_risk_skill import EmergingBusinessRiskSkill


class SkillManager:
    """技能管理器"""
    
    def __init__(self):
        self.skills = {}
        self.skill_rule_mapping = {}
        
        # 初始化所有技能
        self._register_skills()
        self._build_rule_mapping()
    
    def _register_skills(self):
        """注册所有技能"""
        skills = [
            SanctionsScreeningSkill(),
            UBOAnalysisSkill(),
            PaymentLicenseVerificationSkill(),
            DataComplianceSkill(),
            EmergingBusinessRiskSkill()
        ]
        
        for skill in skills:
            self.skills[skill.name] = skill
    
    def _build_rule_mapping(self):
        """建立规则与技能的映射关系"""
        self.skill_rule_mapping = {
            # 制裁名单筛查
            'WXPAY_005': 'Sanctions Screening',  # OFAC制裁
            'WXPAY_006': 'Sanctions Screening',  # UN制裁
            'WXPAY_007': 'Sanctions Screening',  # EU制裁
            'WXPAY_008': 'Sanctions Screening',  # FATF名单
            
            # UBO分析
            'WXPAY_011': 'UBO Analysis',         # UBO披露
            'WXPAY_012': 'UBO Analysis',         # UBO制裁筛查
            
            # 支付牌照验证
            'WXPAY_003': 'Payment License Verification',  # 支付牌照
            'WXPAY_004': 'Payment License Verification',  # 外汇备案
            
            # 数据合规
            'WXPAY_020': 'Data Compliance',      # GDPR
            'WXPAY_021': 'Data Compliance',      # 数据本地化
            'WXPAY_022': 'Data Compliance',      # PCI-DSS
            
            # 新兴业务风险
            'WXPAY_013': 'Emerging Business Risk Assessment'  # 支付场景
        }
    
    def get_applicable_skills(self, rule_id: str) -> List[str]:
        """获取适用于特定规则的技能"""
        return [self.skill_rule_mapping.get(rule_id, '')]
    
    def execute_skill(
        self, 
        skill_name: str, 
        audit_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """执行特定技能"""
        if skill_name not in self.skills:
            return {
                'error': f'Skill {skill_name} not found',
                'success': False
            }
        
        skill = self.skills[skill_name]
        
        try:
            result = skill.execute(audit_data)
            result['success'] = True
            result['skill_name'] = skill_name
            result['execution_timestamp'] = datetime.now().isoformat()
            return result
        except Exception as e:
            return {
                'error': str(e),
                'success': False,
                'skill_name': skill_name
            }
    
    def execute_for_rule(
        self, 
        rule_id: str, 
        audit_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """为特定规则执行技能"""
        skill_names = self.get_applicable_skills(rule_id)
        
        if not skill_names or not skill_names[0]:
            return {
                'error': f'No skill found for rule {rule_id}',
                'success': False,
                'rule_id': rule_id
            }
        
        return self.execute_skill(skill_names[0], audit_data)
    
    def execute_all_applicable(
        self, 
        audit_data: Dict[str, Any],
        rule_ids: List[str] = None
    ) -> Dict[str, Any]:
        """执行所有适用的技能"""
        results = {
            'skill_results': {},
            'summary': {
                'total_skills_executed': 0,
                'successful_executions': 0,
                'failed_executions': 0,
                'high_risk_findings': 0
            },
            'execution_metadata': {
                'start_timestamp': datetime.now().isoformat(),
                'audit_data_fields': list(audit_data.keys())
            }
        }
        
        # 如果未指定规则,执行所有技能
        if rule_ids is None:
            skills_to_execute = list(self.skills.keys())
        else:
            skills_to_execute = list(set([
                self.skill_rule_mapping.get(rid, '') 
                for rid in rule_ids 
                if self.skill_rule_mapping.get(rid)
            ]))
        
        # 执行每个技能
        for skill_name in skills_to_execute:
            skill_result = self.execute_skill(skill_name, audit_data)
            results['skill_results'][skill_name] = skill_result
            
            results['summary']['total_skills_executed'] += 1
            
            if skill_result.get('success'):
                results['summary']['successful_executions'] += 1
                
                # 检查高风险发现
                risk_level = skill_result.get('risk_level', 'unknown')
                if risk_level in ['critical', 'high']:
                    results['summary']['high_risk_findings'] += 1
            else:
                results['summary']['failed_executions'] += 1
        
        results['execution_metadata']['end_timestamp'] = datetime.now().isoformat()
        
        return results
    
    def get_skill_info(self, skill_name: str) -> Dict[str, Any]:
        """获取技能信息"""
        if skill_name not in self.skills:
            return {'error': f'Skill {skill_name} not found'}
        
        skill = self.skills[skill_name]
        return {
            'name': skill.name,
            'description': skill.description,
            'applicable_rules': [
                rid for rid, sname in self.skill_rule_mapping.items() 
                if sname == skill_name
            ]
        }
    
    def list_all_skills(self) -> List[Dict[str, Any]]:
        """列出所有技能"""
        return [self.get_skill_info(name) for name in self.skills.keys()]


# 使用示例
if __name__ == "__main__":
    manager = SkillManager()
    
    # 列出所有技能
    print("=== 可用技能列表 ===")
    for skill_info in manager.list_all_skills():
        print(f"\n技能名称: {skill_info['name']}")
        print(f"描述: {skill_info['description']}")
        print(f"适用规则: {skill_info['applicable_rules']}")
    
    # 测试案例
    test_audit_data = {
        'company_name': 'Al-Rashid Trading Company',
        'country_of_registration': 'United Arab Emirates',
        'operating_regions': ['UAE', 'Iran', 'Turkey'],
        'directors': [
            {'name': 'Mohammed Al-Rashid', 'nationality': 'UAE'}
        ],
        'shareholders': [
            {
                'name': 'Pacific Holdings LP',
                'ownership_percentage': 60,
                'country': 'Bermuda',
                'entity_type': 'company'
            },
            {
                'name': 'Atlantic Investments',
                'ownership_percentage': 40,
                'country': 'Jersey',
                'entity_type': 'company'
            }
        ],
        'business_description': 'We provide AI-powered digital art generation and NFT marketplace services',
        'business_category': 'Digital Services',
        'data_storage_location': 'Singapore',
        'user_geographic_distribution': {
            'China': 500000,
            'Singapore': 100000
        },
        'gdpr_compliance': {
            'dpo_appointed': False
        },
        'payment_license': {
            'type': 'Payment Services License',
            'number': 'PS2020-12345',
            'issuing_country': 'Singapore',
            'expiry_date': '2026-12-31'
        },
        'transaction_volume_annual': 5000000
    }
    
    # 执行所有适用技能
    print("\n\n=== 执行技能审核 ===")
    results = manager.execute_all_applicable(test_audit_data)
    
    print(f"\n执行摘要:")
    print(f"  总计执行技能: {results['summary']['total_skills_executed']}")
    print(f"  成功执行: {results['summary']['successful_executions']}")
    print(f"  失败执行: {results['summary']['failed_executions']}")
    print(f"  高风险发现: {results['summary']['high_risk_findings']}")
    
    # 显示每个技能的结果
    for skill_name, skill_result in results['skill_results'].items():
        print(f"\n--- {skill_name} ---")
        if skill_result.get('success'):
            print(f"  风险等级: {skill_result.get('risk_level', 'unknown')}")
            
            # 显示建议
            if 'recommendations' in skill_result:
                print(f"  建议:")
                for rec in skill_result['recommendations'][:3]:  # 显示前3条
                    print(f"    {rec}")
        else:
            print(f"  错误: {skill_result.get('error')}")
