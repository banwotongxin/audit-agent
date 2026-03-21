"""
最终受益人(UBO)穿透分析技能 - WXPAY_011, WXPAY_012

解决LLM以下局限性:
1. 不了解各国公司法和UBO披露要求
2. 无法进行复杂的股权穿透计算
3. 不熟悉离岸架构的常见规避手法
4. 缺乏UBO相关的案例知识

该技能提供:
- 股权穿透算法(最多3层)
- 离岸架构风险识别
- UBO披露合规性评估
- 代持/信托架构识别
"""

from typing import Dict, Any, List, Tuple
import json
from dataclasses import dataclass


@dataclass
class UBO:
    """最终受益人"""
    name: str
    nationality: str
    country_of_residence: str
    ownership_percentage: float
    ownership_chain: List[str]
    is_natural_person: bool
    identification_document: str = None


class UBOAnalysisSkill:
    """UBO穿透分析技能"""
    
    def __init__(self):
        self.name = "UBO Analysis"
        self.description = "股权穿透和最终受益人识别"
        
        # 离岸司法管辖区名单
        self.offshore_jurisdictions = {
            'high_secrecy': [
                'Cayman Islands', 'British Virgin Islands', 'Panama',
                'Seychelles', 'Belize', 'Bahamas', 'Marshall Islands'
            ],
            'medium_secrecy': [
                'Bermuda', 'Isle of Man', 'Jersey', 'Guernsey',
                'Mauritius', 'Singapore', 'Hong Kong', 'Luxembourg'
            ]
        }
        
        # 各国UBO披露阈值
        self.ubo_thresholds = {
            'default': 25.0,  # 默认25%
            'EU': 25.0,       # 欧盟第5反洗钱指令
            'UK': 25.0,       # 英国
            'US': 25.0,       # 美国
            'Singapore': 20.0, # 新加坡20%
            'HongKong': 25.0, # 香港
            'China': 25.0     # 中国
        }
        
        # 代持和信托结构特征
        self.nominee_patterns = [
            'nominee', 'trust', 'custodian', 'bare trustee',
            '持有', '代持', '信托', '受托'
        ]
        
        # 规避架构特征
        self.evasion_structures = {
            'multi_layer_offshore': {
                'description': '多层离岸架构',
                'risk': 'very_high',
                'indicator': '≥3层离岸公司'
            },
            'fragmented_ownership': {
                'description': '股权碎片化',
                'risk': 'high',
                'indicator': '多个股东持股<25%规避披露'
            },
            'bearer_shares': {
                'description': '无记名股票',
                'risk': 'critical',
                'indicator': '存在无记名股票'
            },
            'nominee_shareholders': {
                'description': '代持股东',
                'risk': 'high',
                'indicator': '使用代持人隐藏真实股东'
            },
            'trust_structure': {
                'description': '信托架构',
                'risk': 'high',
                'indicator': '使用信托规避UBO披露'
            }
        }
        
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载UBO相关知识库"""
        # 实际应从以下源加载:
        # 1. 各国公司法和UBO披露法规
        # 2. 离岸司法管辖区透明度报告
        # 3. FATF指引文件
        # 4. 案例库
        
        # 典型规避案例
        self.evasion_cases = [
            {
                'case_id': 'EVADE_001',
                'pattern': '多层离岸+股权碎片化',
                'description': '某客户通过开曼→BVI→百慕大3层架构,配合10个股东各持股9.9%,规避UBO披露',
                'detection_method': '穿透至最终自然人+持股比例汇总',
                'risk_level': 'critical'
            },
            {
                'case_id': 'EVADE_002',
                'pattern': '信托+代持组合',
                'description': '某客户通过家族信托代持股份,声称无法识别UBO',
                'detection_method': '要求披露信托受益人+实际控制人',
                'risk_level': 'high'
            }
        ]
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行UBO穿透分析
        
        Args:
            audit_data: 审核数据,包含:
                - company_name: 公司名称
                - country_of_registration: 注册国家
                - shareholders: 股东列表
                - shareholder_structure: 股东结构图(可选)
                - ubo_declaration: UBO声明文件(可选)
        
        Returns:
            分析结果,包含:
                - ubo_identified: 是否识别到UBO
                - ubo_list: UBO列表
                - structure_analysis: 股权结构分析
                - evasion_risk: 规避风险
                - compliance_status: 合规状态
                - recommendations: 建议措施
        """
        results = {
            'ubo_identified': False,
            'ubo_list': [],
            'structure_analysis': {},
            'evasion_risk': {},
            'compliance_status': {
                'is_compliant': True,
                'deficiencies': []
            },
            'recommendations': [],
            'analysis_metadata': {
                'max_depth_analyzed': 0,
                'entities_analyzed': 0,
                'offshore_layers': 0
            }
        }
        
        shareholders = audit_data.get('shareholders', [])
        registration_country = audit_data.get('country_of_registration', '')
        
        # 1. 股权穿透分析
        ubo_list, structure_analysis = self._penetrate_ownership(
            shareholders, 
            registration_country,
            max_depth=3
        )
        
        results['ubo_list'] = ubo_list
        results['ubo_identified'] = len(ubo_list) > 0
        results['structure_analysis'] = structure_analysis
        
        # 2. 规避风险识别
        evasion_risk = self._detect_evasion_risk(audit_data, structure_analysis)
        results['evasion_risk'] = evasion_risk
        
        # 3. 合规性评估
        compliance_status = self._assess_compliance(
            ubo_list, 
            audit_data,
            evasion_risk
        )
        results['compliance_status'] = compliance_status
        
        # 4. 生成建议
        results['recommendations'] = self._generate_recommendations(results)
        
        # 5. 更新元数据
        results['analysis_metadata'].update({
            'max_depth_analyzed': structure_analysis.get('max_depth', 0),
            'entities_analyzed': structure_analysis.get('total_entities', 0),
            'offshore_layers': structure_analysis.get('offshore_layers', 0)
        })
        
        return results
    
    def _penetrate_ownership(
        self, 
        shareholders: List[Dict],
        registration_country: str,
        max_depth: int = 3,
        current_depth: int = 1,
        ownership_chain: List[str] = None
    ) -> Tuple[List[UBO], Dict]:
        """递归穿透股权结构"""
        
        if ownership_chain is None:
            ownership_chain = []
        
        ubo_list = []
        structure_analysis = {
            'max_depth': current_depth,
            'total_entities': 0,
            'offshore_layers': 0,
            'natural_persons': 0,
            'legal_entities': 0,
            'layers': []
        }
        
        for shareholder in shareholders:
            structure_analysis['total_entities'] += 1
            
            name = shareholder.get('name', '')
            ownership_pct = shareholder.get('ownership_percentage', 0)
            country = shareholder.get('country', '')
            entity_type = shareholder.get('entity_type', 'company')  # 'company' or 'person'
            
            # 记录层级信息
            layer_info = {
                'depth': current_depth,
                'name': name,
                'ownership_percentage': ownership_pct,
                'country': country,
                'entity_type': entity_type
            }
            structure_analysis['layers'].append(layer_info)
            
            # 检查是否为离岸司法管辖区
            if self._is_offshore_jurisdiction(country):
                structure_analysis['offshore_layers'] += 1
            
            # 如果是自然人
            if entity_type == 'person' or self._is_likely_natural_person(name):
                structure_analysis['natural_persons'] += 1
                
                # 检查是否达到UBO阈值
                threshold = self._get_ubo_threshold(registration_country)
                
                if ownership_pct >= threshold:
                    ubo = UBO(
                        name=name,
                        nationality=shareholder.get('nationality', country),
                        country_of_residence=shareholder.get('country_of_residence', country),
                        ownership_percentage=ownership_pct,
                        ownership_chain=ownership_chain + [name],
                        is_natural_person=True,
                        identification_document=shareholder.get('identification_document')
                    )
                    ubo_list.append(ubo)
            
            # 如果是法人实体且未达到最大深度
            elif current_depth < max_depth:
                structure_analysis['legal_entities'] += 1
                
                # 检查是否有子股东信息
                sub_shareholders = shareholder.get('shareholders', [])
                
                if sub_shareholders:
                    # 递归穿透
                    sub_ubo_list, sub_analysis = self._penetrate_ownership(
                        sub_shareholders,
                        registration_country,
                        max_depth,
                        current_depth + 1,
                        ownership_chain + [name]
                    )
                    
                    ubo_list.extend(sub_ubo_list)
                    
                    # 合并分析结果
                    structure_analysis['max_depth'] = max(
                        structure_analysis['max_depth'], 
                        sub_analysis['max_depth']
                    )
                    structure_analysis['total_entities'] += sub_analysis['total_entities']
                    structure_analysis['offshore_layers'] += sub_analysis['offshore_layers']
                    structure_analysis['natural_persons'] += sub_analysis['natural_persons']
                    structure_analysis['legal_entities'] += sub_analysis['legal_entities']
                    structure_analysis['layers'].extend(sub_analysis['layers'])
                else:
                    # 无法穿透的法人实体
                    # 要求补充UBO信息
                    pass
        
        return ubo_list, structure_analysis
    
    def _is_offshore_jurisdiction(self, country: str) -> bool:
        """检查是否为离岸司法管辖区"""
        return (
            country in self.offshore_jurisdictions['high_secrecy'] or
            country in self.offshore_jurisdictions['medium_secrecy']
        )
    
    def _is_likely_natural_person(self, name: str) -> bool:
        """判断是否可能为自然人"""
        # 法人实体常见关键词
        legal_entity_keywords = [
            'Ltd', 'Limited', 'LLC', 'Inc', 'Corp', 'Corporation',
            'GmbH', 'AG', 'S.A.', 'B.V.', 'S.p.A.', 'K.K.',
            'Partnership', 'Trust', 'Fund', 'Holdings', 'Investments',
            '有限责任公司', '股份有限公司', '有限公司', '集团'
        ]
        
        for keyword in legal_entity_keywords:
            if keyword.lower() in name.lower():
                return False
        
        return True
    
    def _get_ubo_threshold(self, country: str) -> float:
        """获取UBO披露阈值"""
        # 简化处理,实际应根据国家精确匹配
        return self.ubo_thresholds.get('default', 25.0)
    
    def _detect_evasion_risk(
        self, 
        audit_data: Dict, 
        structure_analysis: Dict
    ) -> Dict:
        """检测规避风险"""
        evasion_indicators = []
        
        # 1. 多层离岸架构
        offshore_layers = structure_analysis.get('offshore_layers', 0)
        if offshore_layers >= 3:
            evasion_indicators.append({
                'type': 'multi_layer_offshore',
                'description': f'检测到{offshore_layers}层离岸架构,可能用于隐藏UBO',
                'risk': 'critical',
                'evasion_structure': self.evasion_structures['multi_layer_offshore']
            })
        elif offshore_layers >= 2:
            evasion_indicators.append({
                'type': 'multi_layer_offshore',
                'description': f'检测到{offshore_layers}层离岸架构,需加强审查',
                'risk': 'high',
                'evasion_structure': self.evasion_structures['multi_layer_offshore']
            })
        
        # 2. 股权碎片化
        shareholders = audit_data.get('shareholders', [])
        small_shareholders = [s for s in shareholders if s.get('ownership_percentage', 0) < 25]
        
        if len(small_shareholders) >= 5:
            evasion_indicators.append({
                'type': 'fragmented_ownership',
                'description': f'{len(small_shareholders)}个股东持股<25%,可能规避UBO披露',
                'risk': 'high',
                'evasion_structure': self.evasion_structures['fragmented_ownership']
            })
        
        # 3. 代持/信托结构
        for shareholder in shareholders:
            name = shareholder.get('name', '').lower()
            for pattern in self.nominee_patterns:
                if pattern.lower() in name:
                    evasion_indicators.append({
                        'type': 'nominee_shareholders',
                        'description': f'股东名称包含"{pattern}",可能为代持',
                        'risk': 'high',
                        'evasion_structure': self.evasion_structures['nominee_shareholders'],
                        'shareholder': shareholder
                    })
                    break
        
        # 4. 无记名股票
        if audit_data.get('has_bearer_shares', False):
            evasion_indicators.append({
                'type': 'bearer_shares',
                'description': '存在无记名股票,无法识别真实股东',
                'risk': 'critical',
                'evasion_structure': self.evasion_structures['bearer_shares']
            })
        
        # 5. 无法穿透的实体
        max_depth = structure_analysis.get('max_depth', 0)
        unpenetrated_entities = [
            layer for layer in structure_analysis.get('layers', [])
            if layer['depth'] == max_depth and layer['entity_type'] == 'company'
        ]
        
        if len(unpenetrated_entities) > 0:
            evasion_indicators.append({
                'type': 'unpenetrated_entities',
                'description': f'{len(unpenetrated_entities)}个法人实体未能穿透至自然人',
                'risk': 'high',
                'entities': unpenetrated_entities
            })
        
        return {
            'has_evasion_risk': len(evasion_indicators) > 0,
            'indicators': evasion_indicators,
            'overall_risk': self._calculate_overall_evasion_risk(evasion_indicators)
        }
    
    def _calculate_overall_evasion_risk(self, indicators: List[Dict]) -> str:
        """计算整体规避风险"""
        if not indicators:
            return 'low'
        
        risk_levels = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        max_risk = max([risk_levels.get(i.get('risk', 'low'), 1) for i in indicators])
        
        risk_mapping = {4: 'critical', 3: 'high', 2: 'medium', 1: 'low'}
        return risk_mapping[max_risk]
    
    def _assess_compliance(
        self, 
        ubo_list: List[UBO],
        audit_data: Dict,
        evasion_risk: Dict
    ) -> Dict:
        """评估合规性"""
        deficiencies = []
        is_compliant = True
        
        # 1. UBO披露完整性
        if len(ubo_list) == 0:
            deficiencies.append({
                'type': 'no_ubo_identified',
                'description': '未能识别任何最终受益人',
                'severity': 'critical'
            })
            is_compliant = False
        
        # 2. UBO信息完整性
        for ubo in ubo_list:
            if not ubo.identification_document:
                deficiencies.append({
                    'type': 'missing_ubo_document',
                    'description': f'UBO {ubo.name} 缺少身份证明文件',
                    'severity': 'high'
                })
                is_compliant = False
        
        # 3. 规避风险
        if evasion_risk.get('overall_risk') in ['critical', 'high']:
            deficiencies.append({
                'type': 'evasion_risk_detected',
                'description': '检测到高规避风险',
                'severity': 'high',
                'details': evasion_risk.get('indicators', [])
            })
            is_compliant = False
        
        # 4. UBO声明文件
        if not audit_data.get('ubo_declaration'):
            deficiencies.append({
                'type': 'missing_ubo_declaration',
                'description': '缺少UBO声明文件',
                'severity': 'high'
            })
            is_compliant = False
        
        # 5. 股权结构图
        if not audit_data.get('shareholder_structure_chart'):
            deficiencies.append({
                'type': 'missing_structure_chart',
                'description': '缺少股权结构图',
                'severity': 'medium'
            })
        
        return {
            'is_compliant': is_compliant,
            'deficiencies': deficiencies,
            'ubo_count': len(ubo_list),
            'ubo_disclosure_rate': len(ubo_list) / max(1, audit_data.get('expected_ubo_count', 1))
        }
    
    def _generate_recommendations(self, results: Dict) -> List[str]:
        """生成建议措施"""
        recommendations = []
        
        # 合规性不足的建议
        if not results['compliance_status']['is_compliant']:
            recommendations.append("📋 要求补充以下资料:")
            
            for deficiency in results['compliance_status']['deficiencies']:
                if deficiency['type'] == 'no_ubo_identified':
                    recommendations.append("   - 提供完整的股东穿透信息,直至自然人")
                
                elif deficiency['type'] == 'missing_ubo_document':
                    recommendations.append("   - 提供所有UBO的身份证明文件")
                
                elif deficiency['type'] == 'missing_ubo_declaration':
                    recommendations.append("   - 签署UBO声明文件")
                
                elif deficiency['type'] == 'missing_structure_chart':
                    recommendations.append("   - 提供完整的股权结构图")
        
        # 规避风险的建议
        if results['evasion_risk'].get('has_evasion_risk'):
            recommendations.append("\n⚠️ 检测到规避风险,要求:")
            
            for indicator in results['evasion_risk']['indicators']:
                if indicator['type'] == 'multi_layer_offshore':
                    recommendations.append("   - 说明设立多层离岸架构的商业目的")
                    recommendations.append("   - 提供经济实质证明")
                
                elif indicator['type'] == 'fragmented_ownership':
                    recommendations.append("   - 说明股权结构设计的合理性")
                    recommendations.append("   - 确认是否存在一致行动人协议")
                
                elif indicator['type'] == 'nominee_shareholders':
                    recommendations.append("   - 披露代持背后的实际受益人")
                    recommendations.append("   - 提供代持协议")
        
        # UBO列表
        if results['ubo_identified']:
            recommendations.append(f"\n✅ 已识别 {len(results['ubo_list'])} 位UBO:")
            for ubo in results['ubo_list']:
                recommendations.append(
                    f"   - {ubo.name} ({ubo.nationality}): "
                    f"{ubo.ownership_percentage:.1f}% via {' → '.join(ubo.ownership_chain)}"
                )
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    skill = UBOAnalysisSkill()
    
    test_case = {
        'company_name': 'Global Ventures Ltd',
        'country_of_registration': 'Cayman Islands',
        'shareholders': [
            {
                'name': 'Pacific Holdings LP',
                'ownership_percentage': 60,
                'country': 'Bermuda',
                'entity_type': 'company',
                'shareholders': [
                    {
                        'name': 'John Smith',
                        'ownership_percentage': 70,
                        'country': 'United States',
                        'entity_type': 'person',
                        'nationality': 'US',
                        'country_of_residence': 'US',
                        'identification_document': 'US Passport #12345678'
                    },
                    {
                        'name': 'Mary Johnson',
                        'ownership_percentage': 30,
                        'country': 'United States',
                        'entity_type': 'person',
                        'nationality': 'US',
                        'country_of_residence': 'US'
                    }
                ]
            },
            {
                'name': 'Atlantic Investments Trust',
                'ownership_percentage': 40,
                'country': 'Jersey',
                'entity_type': 'company'
            }
        ],
        'ubo_declaration': None,
        'shareholder_structure_chart': None
    }
    
    result = skill.execute(test_case)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
