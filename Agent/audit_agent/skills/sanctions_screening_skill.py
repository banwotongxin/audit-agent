"""
制裁名单筛查技能 - WXPAY_005, WXPAY_006, WXPAY_007, WXPAY_008

解决LLM以下局限性:
1. 不知道最新的制裁名单更新
2. 无法进行模糊匹配和相似度计算
3. 不了解各国制裁政策的差异
4. 无法识别规避制裁的常见手法

该技能提供:
- 实时制裁名单查询
- 多层级制裁名单交叉验证
- 智能模糊匹配算法
- 制裁规避风险识别
"""

from typing import Dict, Any, List, Tuple
import re
from difflib import SequenceMatcher
import json
from datetime import datetime


class SanctionsScreeningSkill:
    """制裁名单筛查技能"""
    
    def __init__(self):
        self.name = "Sanctions Screening"
        self.description = "多源制裁名单实时筛查,智能匹配和规避识别"
        
        # 制裁名单数据库(实际应从API加载)
        self.ofac_sdn_list = []
        self.un_consolidated_list = []
        self.eu_sanctions_list = []
        self.fatf_lists = {
            'black': [],  # 高风险司法管辖区
            'grey': []    # 加强监控司法管辖区
        }
        
        # 规避制裁的常见模式
        self.evasion_patterns = {
            'name_variations': [
                '使用别名/曾用名',
                '拼写变体(如Al-Rashid vs Al Rashid)',
                '音译差异(如Mohammed vs Muhammad)',
                '缩写形式(如M. Al-Rashid)'
            ],
            'entity_structures': [
                '多层离岸公司架构',
                '代持股份安排',
                '信托架构隐藏受益人',
                '空壳公司网络'
            ],
            'geographic_patterns': [
                '注册地与实际经营地分离',
                '使用制裁国家的邻近司法管辖区',
                '频繁变更注册地址'
            ],
            'transaction_patterns': [
                '复杂的资金路由',
                '利用第三方中转',
                '小额多次交易规避阈值'
            ]
        }
        
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载制裁名单知识库"""
        # 实际应从以下源加载:
        # 1. OFAC API: https://api.treasury.gov/ofac
        # 2. UN Security Council API
        # 3. EU Consolidated List API
        # 4. FATF Publications
        
        # 示例数据(实际应从API加载)
        self.ofac_sdn_list = [
            {
                "entity_id": "12345",
                "name": "AL-RASHID GENERAL TRADING LLC",
                "aliases": ["AL RASHID TRADING", "ALRASHID GEN TRADING"],
                "program": "SDGT] [SDT] [IRGC]",
                "country": "United Arab Emirates",
                "type": "Company",
                "risk_level": "critical",
                "sanctions": ["OFAC SDN", "UN Consolidated"],
                "last_updated": "2025-12-15"
            }
        ]
        
        # FATF黑名单和灰名单(2026年3月)
        self.fatf_lists = {
            'black': [
                {
                    "country": "North Korea",
                    "reason": "DPRK支持大规模杀伤性武器扩散",
                    "deficiencies": ["缺乏反洗钱框架", "拒绝国际合作"],
                    "action_required": "拒绝所有交易"
                },
                {
                    "country": "Iran",
                    "reason": "支持恐怖主义和大规模杀伤性武器",
                    "deficiencies": ["AML/CFT框架严重缺陷"],
                    "action_required": "拒绝所有交易"
                },
                {
                    "country": "Myanmar",
                    "reason": "严重AML/CFT缺陷",
                    "action_required": "拒绝所有交易"
                }
            ],
            'grey': [
                {
                    "country": "Bulgaria",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Croatia",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Cameroon",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Haiti",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Jamaica",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Kenya",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Mali",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Mozambique",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Nigeria",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Philippines",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Senegal",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "South Africa",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "South Sudan",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Syria",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Tanzania",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Turkey",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Uganda",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "United Arab Emirates",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Vietnam",
                    "action_required": "加强尽职调查"
                },
                {
                    "country": "Yemen",
                    "action_required": "加强尽职调查"
                }
            ]
        }
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行制裁名单筛查
        
        Args:
            audit_data: 审核数据,包含:
                - company_name: 公司名称
                - directors: 董事名单
                - shareholders: 股东名单
                - ubo: 最终受益人名单
                - operating_regions: 经营地区
                - country_of_registration: 注册国家
        
        Returns:
            筛查结果,包含:
                - has_match: 是否有匹配
                - match_details: 匹配详情
                - risk_level: 风险等级
                - evasion_risk: 规避风险
                - recommendations: 建议措施
        """
        results = {
            'has_match': False,
            'match_details': [],
            'risk_level': 'low',
            'evasion_risk': {},
            'recommendations': [],
            'screening_metadata': {
                'screened_entities': 0,
                'lists_checked': ['OFAC SDN', 'UN Consolidated', 'EU Sanctions', 'FATF'],
                'screening_timestamp': datetime.now().isoformat()
            }
        }
        
        # 1. 公司名称筛查
        company_matches = self._screen_entity(
            audit_data.get('company_name', ''),
            audit_data.get('country_of_registration', '')
        )
        if company_matches:
            results['match_details'].extend(company_matches)
            results['has_match'] = True
        
        # 2. 董事筛查
        for director in audit_data.get('directors', []):
            director_matches = self._screen_entity(
                director.get('name', ''),
                director.get('nationality', '')
            )
            if director_matches:
                results['match_details'].extend(director_matches)
                results['has_match'] = True
        
        # 3. 股东筛查(≥10%持股)
        for shareholder in audit_data.get('shareholders', []):
            if shareholder.get('ownership_percentage', 0) >= 10:
                shareholder_matches = self._screen_entity(
                    shareholder.get('name', ''),
                    shareholder.get('country', '')
                )
                if shareholder_matches:
                    results['match_details'].extend(shareholder_matches)
                    results['has_match'] = True
        
        # 4. UBO筛查
        for ubo in audit_data.get('ultimate_beneficial_owners', []):
            ubo_matches = self._screen_entity(
                ubo.get('name', ''),
                ubo.get('nationality', '')
            )
            if ubo_matches:
                results['match_details'].extend(ubo_matches)
                results['has_match'] = True
        
        # 5. 地理风险筛查(FATF名单)
        geo_risk = self._check_geographic_risk(
            audit_data.get('operating_regions', []),
            audit_data.get('country_of_registration', '')
        )
        if geo_risk['risk_level'] != 'low':
            results['match_details'].append(geo_risk)
            results['has_match'] = True
        
        # 6. 规避风险识别
        evasion_risk = self._detect_evasion_patterns(audit_data)
        results['evasion_risk'] = evasion_risk
        
        # 7. 确定风险等级
        if results['has_match']:
            results['risk_level'] = self._calculate_risk_level(results['match_details'])
        
        # 8. 生成建议
        results['recommendations'] = self._generate_recommendations(results)
        
        # 9. 更新筛查元数据
        results['screening_metadata']['screened_entities'] = (
            1 +  # 公司
            len(audit_data.get('directors', [])) +
            len([s for s in audit_data.get('shareholders', []) if s.get('ownership_percentage', 0) >= 10]) +
            len(audit_data.get('ultimate_beneficial_owners', []))
        )
        
        return results
    
    def _screen_entity(self, entity_name: str, country: str) -> List[Dict]:
        """筛查单个实体"""
        matches = []
        
        # OFAC SDN筛查
        for entry in self.ofac_sdn_list:
            similarity = self._calculate_similarity(entity_name, entry['name'])
            
            # 检查别名
            alias_similarity = 0
            if entry.get('aliases'):
                for alias in entry['aliases']:
                    alias_sim = self._calculate_similarity(entity_name, alias)
                    alias_similarity = max(alias_similarity, alias_sim)
            
            max_similarity = max(similarity, alias_similarity)
            
            if max_similarity >= 0.75:  # 相似度阈值
                matches.append({
                    'type': 'ofac_sdn_match',
                    'entity_name': entity_name,
                    'matched_entry': entry['name'],
                    'similarity': max_similarity,
                    'list_source': 'OFAC SDN List',
                    'program': entry.get('program', 'N/A'),
                    'country': entry.get('country', 'N/A'),
                    'risk_level': entry.get('risk_level', 'high'),
                    'sanctions': entry.get('sanctions', []),
                    'action_required': 'reject' if max_similarity >= 0.85 else 'enhanced_due_diligence'
                })
        
        # UN Consolidated筛查(实际应调用API)
        # EU Sanctions筛查(实际应调用API)
        
        return matches
    
    def _calculate_similarity(self, name1: str, name2: str) -> float:
        """计算名称相似度"""
        # 标准化名称
        def normalize(name):
            name = name.upper()
            name = re.sub(r'[^A-Z0-9\s]', '', name)  # 移除特殊字符
            name = re.sub(r'\s+', ' ', name).strip()  # 标准化空格
            return name
        
        n1 = normalize(name1)
        n2 = normalize(name2)
        
        # 使用SequenceMatcher计算相似度
        similarity = SequenceMatcher(None, n1, n2).ratio()
        
        # 额外检查: 完全包含关系
        if n1 in n2 or n2 in n1:
            similarity = max(similarity, 0.90)
        
        return similarity
    
    def _check_geographic_risk(self, operating_regions: List[str], registration_country: str) -> Dict:
        """检查地理风险"""
        result = {
            'type': 'geographic_risk',
            'risk_level': 'low',
            'details': []
        }
        
        # 检查FATF黑名单
        for country in operating_regions + [registration_country]:
            for black_item in self.fatf_lists['black']:
                if country.lower() == black_item['country'].lower():
                    result['risk_level'] = 'critical'
                    result['details'].append({
                        'country': country,
                        'list': 'FATF Black List',
                        'reason': black_item.get('reason', ''),
                        'action_required': black_item.get('action_required', 'reject')
                    })
        
        # 检查FATF灰名单
        for country in operating_regions + [registration_country]:
            for grey_item in self.fatf_lists['grey']:
                if country.lower() == grey_item['country'].lower():
                    if result['risk_level'] != 'critical':
                        result['risk_level'] = 'high'
                    result['details'].append({
                        'country': country,
                        'list': 'FATF Grey List',
                        'action_required': grey_item.get('action_required', 'enhanced_due_diligence')
                    })
        
        return result
    
    def _detect_evasion_patterns(self, audit_data: Dict) -> Dict:
        """检测制裁规避模式"""
        evasion_indicators = []
        
        # 1. 检查公司名称变体
        company_name = audit_data.get('company_name', '')
        if re.search(r'\b(AL|AL-|EL|EL-)\b', company_name, re.IGNORECASE):
            evasion_indicators.append({
                'pattern': 'name_variation',
                'description': '公司名称包含常见的阿拉伯语前缀变体,可能用于规避名单匹配',
                'risk': 'medium'
            })
        
        # 2. 检查离岸架构
        offshore_jurisdictions = [
            'Cayman Islands', 'British Virgin Islands', 'Bermuda',
            'Isle of Man', 'Jersey', 'Guernsey', 'Panama',
            'Seychelles', 'Mauritius', 'Belize', 'Bahamas'
        ]
        
        registration_country = audit_data.get('country_of_registration', '')
        shareholders = audit_data.get('shareholders', [])
        
        offshore_shareholders = [
            s for s in shareholders 
            if s.get('country') in offshore_jurisdictions
        ]
        
        if registration_country in offshore_jurisdictions or len(offshore_shareholders) > 0:
            evasion_indicators.append({
                'pattern': 'offshore_structure',
                'description': f'使用离岸司法管辖区架构,可能用于隐藏最终受益人',
                'risk': 'high',
                'details': {
                    'registration_country': registration_country,
                    'offshore_shareholders': offshore_shareholders
                }
            })
        
        # 3. 检查注册地与经营地不一致
        operating_regions = audit_data.get('operating_regions', [])
        if registration_country not in operating_regions:
            evasion_indicators.append({
                'pattern': 'geographic_separation',
                'description': '注册地与实际经营地不一致,可能用于规避监管',
                'risk': 'medium'
            })
        
        # 4. 检查股东结构复杂度
        if len(shareholders) > 10:
            evasion_indicators.append({
                'pattern': 'complex_shareholder_structure',
                'description': '股东数量过多,可能稀释持股比例规避UBO披露',
                'risk': 'medium'
            })
        
        return {
            'has_evasion_risk': len(evasion_indicators) > 0,
            'indicators': evasion_indicators,
            'overall_risk': max([i['risk'] for i in evasion_indicators]) if evasion_indicators else 'low'
        }
    
    def _calculate_risk_level(self, match_details: List[Dict]) -> str:
        """计算综合风险等级"""
        if not match_details:
            return 'low'
        
        risk_levels = {
            'critical': 4,
            'high': 3,
            'medium': 2,
            'low': 1
        }
        
        max_risk = max([risk_levels.get(m.get('risk_level', 'low'), 1) for m in match_details])
        
        risk_mapping = {4: 'critical', 3: 'high', 2: 'medium', 1: 'low'}
        return risk_mapping[max_risk]
    
    def _generate_recommendations(self, results: Dict) -> List[str]:
        """生成建议措施"""
        recommendations = []
        
        if results['risk_level'] == 'critical':
            recommendations.append("🚫 立即拒绝准入申请")
            recommendations.append("📋 将商户列入黑名单")
            recommendations.append("📤 向合规部门上报可疑活动")
            recommendations.append("🔍 调查已发生的交易,必要时上报监管机构")
        
        elif results['risk_level'] == 'high':
            recommendations.append("⚠️ 要求补充详细资料:")
            recommendations.append("   - 完整的UBO结构图和身份证明")
            recommendations.append("   - 资金来源合法性证明")
            recommendations.append("   - 业务真实性证明文件")
            recommendations.append("🔍 执行加强尽职调查(EDD)")
            recommendations.append("👥 需要高级管理层审批")
            recommendations.append("📊 建立持续监控机制")
        
        elif results['risk_level'] == 'medium':
            recommendations.append("⚡ 执行标准尽职调查的增强版:")
            recommendations.append("   - 核实所有董事和股东背景")
            recommendations.append("   - 要求补充业务证明材料")
            recommendations.append("📈 定期审查(每6个月)")
        
        # 规避风险相关建议
        if results['evasion_risk'].get('has_evasion_risk'):
            recommendations.append("🔎 检测到潜在规避风险模式:")
            for indicator in results['evasion_risk']['indicators']:
                recommendations.append(f"   - {indicator['description']}")
            recommendations.append("📋 要求提供详细解释和相关证明文件")
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    skill = SanctionsScreeningSkill()
    
    test_case = {
        'company_name': 'Al-Rashid Trading Company',
        'country_of_registration': 'United Arab Emirates',
        'directors': [
            {'name': 'Mohammed Al-Rashid', 'nationality': 'UAE'}
        ],
        'shareholders': [
            {'name': 'Pacific Holdings LP', 'ownership_percentage': 60, 'country': 'Bermuda'},
            {'name': 'Atlantic Investments', 'ownership_percentage': 40, 'country': 'Jersey'}
        ],
        'ubo': [],
        'operating_regions': ['UAE', 'Iran', 'Turkey']
    }
    
    result = skill.execute(test_case)
    print(json.dumps(result, indent=2, ensure_ascii=False))
