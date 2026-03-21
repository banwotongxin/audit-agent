"""
数据合规评估技能 - WXPAY_020, WXPAY_021, WXPAY_022

解决LLM以下局限性:
1. 不了解各国数据保护法律的具体要求
2. 无法判断数据跨境传输的合规性
3. 不熟悉PCI-DSS等技术标准
4. 缺乏数据本地化政策的最新信息

该技能提供:
- GDPR/CCPA/中国数据安全法合规检查
- 数据跨境传输评估
- PCI-DSS合规验证
- 数据本地化要求分析
"""

from typing import Dict, Any, List
import json
from datetime import datetime


class DataComplianceSkill:
    """数据合规评估技能"""
    
    def __init__(self):
        self.name = "Data Compliance"
        self.description = "数据保护法律合规性评估"
        
        # 各国数据保护法律框架
        self.data_protection_laws = {
            'GDPR': {
                'full_name': 'General Data Protection Regulation',
                'jurisdiction': ['EU', 'EEA', 'UK'],
                'key_requirements': [
                    '数据主体同意',
                    '数据最小化原则',
                    '目的限制原则',
                    '数据可携带权',
                    '被遗忘权',
                    '数据保护官(DPO)任命',
                    '72小时数据泄露通知',
                    '隐私影响评估(DPIA)',
                    '跨境传输机制'
                ],
                'cross_border_transfer_mechanisms': [
                    ' adequacy decision (充分性认定)',
                    'SCCs (标准合同条款)',
                    'BCRs (约束性企业规则)',
                    'derogations (减损条款)'
                ],
                'penalties': {
                    'tier_1': '最高1000万欧元或全球营业额2%',
                    'tier_2': '最高2000万欧元或全球营业额4%'
                }
            },
            'China_PIL': {
                'full_name': '中华人民共和国个人信息保护法',
                'jurisdiction': ['China'],
                'key_requirements': [
                    '个人信息处理合法性基础',
                    '告知并取得单独同意',
                    '个人信息保护影响评估',
                    '个人信息本地化存储',
                    '跨境传输安全评估',
                    '个人信息保护负责人',
                    '数据泄露通知',
                    '个人信息主体权利保障'
                ],
                'cross_border_transfer_requirements': [
                    '通过网信办安全评估',
                    '经专业机构认证',
                    '与境外接收方签订标准合同',
                    '符合法律规定的其他条件'
                ],
                'local_storage_required': True,
                'penalties': {
                    'max_fine': '5000万元或上一年度营业额5%'
                }
            },
            'China_DSL': {
                'full_name': '中华人民共和国数据安全法',
                'jurisdiction': ['China'],
                'key_requirements': [
                    '数据分类分级保护',
                    '重要数据识别和保护',
                    '数据安全管理制度',
                    '数据安全培训',
                    '数据安全事件处置',
                    '数据出口管制'
                ],
                'important_data_categories': [
                    '国家安全数据',
                    '经济运行数据',
                    '人口健康数据',
                    '重要工业数据',
                    '自然资源数据'
                ]
            },
            'CCPA': {
                'full_name': 'California Consumer Privacy Act',
                'jurisdiction': ['California, US'],
                'key_requirements': [
                    '消费者知情权',
                    '消费者删除权',
                    '消费者选择退出权',
                    '消费者访问权',
                    '数据出售披露',
                    '不歧视保护'
                ],
                'penalties': {
                    'per_violation': '最高7500美元'
                }
            },
            'PDPA': {
                'full_name': 'Personal Data Protection Act',
                'jurisdiction': ['Singapore'],
                'key_requirements': [
                    '同意要求',
                    '目的限制',
                    '通知义务',
                    '访问和更正权',
                    '数据保护政策',
                    '数据泄露通知'
                ]
            }
        }
        
        # 数据本地化要求国家
        self.data_localization_requirements = {
            'China': {
                'required': True,
                'scope': '所有中国公民个人信息',
                'cross_border_transfer': '需网信办安全评估',
                'data_center_requirement': '境内数据中心',
                'law_reference': '个人信息保护法第40条'
            },
            'Russia': {
                'required': True,
                'scope': '俄罗斯公民个人数据',
                'cross_border_transfer': '需Roskomnadzor备案',
                'data_center_requirement': '境内数据中心',
                'law_reference': 'Federal Law No. 152-FZ'
            },
            'Vietnam': {
                'required': True,
                'scope': '特定类型数据',
                'cross_border_transfer': '需政府部门批准',
                'law_reference': 'Cybersecurity Law 2018'
            },
            'Indonesia': {
                'required': True,
                'scope': '公共部门数据',
                'cross_border_transfer': '需政府部门批准',
                'law_reference': 'GR 71/2019'
            },
            'Nigeria': {
                'required': True,
                'scope': '公民个人数据',
                'cross_border_transfer': '需NDPR备案',
                'law_reference': 'NDPR 2019'
            }
        }
        
        # PCI-DSS要求
        self.pci_dss_requirements = {
            'version': '4.0',
            'requirements': [
                {
                    'id': '1',
                    'title': '安装和维护网络防火墙',
                    'controls': ['防火墙配置', '路由器配置', '网络分段']
                },
                {
                    'id': '2',
                    'title': '不使用厂商默认密码',
                    'controls': ['默认密码修改', '不必要服务禁用', '配置标准']
                },
                {
                    'id': '3',
                    'title': '保护存储的持卡人数据',
                    'controls': ['数据加密', '数据保留策略', '安全删除']
                },
                {
                    'id': '4',
                    'title': '加密传输中的持卡人数据',
                    'controls': ['TLS加密', '安全协议', '密钥管理']
                },
                {
                    'id': '5',
                    'title': '使用并定期更新防病毒软件',
                    'controls': ['防病毒部署', '定期扫描', '自动更新']
                },
                {
                    'id': '6',
                    'title': '开发和维护安全的系统和应用',
                    'controls': ['安全补丁', '漏洞管理', '安全开发']
                },
                {
                    'id': '7',
                    'title': '按需知密原则限制访问',
                    'controls': ['访问控制', '权限管理', '最小权限']
                },
                {
                    'id': '8',
                    'title': '识别和验证系统访问',
                    'controls': ['用户身份验证', '多因素认证', '密码策略']
                },
                {
                    'id': '9',
                    'title': '限制对持卡人数据的物理访问',
                    'controls': ['物理访问控制', '监控设备', '访客管理']
                },
                {
                    'id': '10',
                    'title': '跟踪和监控所有网络访问',
                    'controls': ['日志记录', '日志审查', '审计跟踪']
                },
                {
                    'id': '11',
                    'title': '定期测试安全系统和流程',
                    'controls': ['漏洞扫描', '渗透测试', '入侵检测']
                },
                {
                    'id': '12',
                    'title': '维护信息安全政策',
                    'controls': ['安全政策', '风险评估', '人员培训']
                }
            ],
            'compliance_levels': {
                'level_1': {
                    'volume': '> 600万笔交易/年',
                    'requirements': ['年度现场评估', '季度网络扫描', 'ROC报告']
                },
                'level_2': {
                    'volume': '100万-600万笔交易/年',
                    'requirements': ['年度自评问卷(SAQ)', '季度网络扫描']
                },
                'level_3': {
                    'volume': '2万-100万笔交易/年',
                    'requirements': ['年度SAQ', '季度网络扫描']
                },
                'level_4': {
                    'volume': '< 2万笔交易/年',
                    'requirements': ['年度SAQ', '季度网络扫描(如适用)']
                }
            }
        }
        
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载数据合规知识库"""
        # 典型违规案例
        self.violation_cases = [
            {
                'case_id': 'DATA_001',
                'type': '数据本地化违规',
                'description': '某支付公司中国用户数据存储在境外服务器',
                'law_violated': '个人信息保护法第40条',
                'penalty': '责令整改,罚款50万元',
                'lessons_learned': '必须在中国境内存储中国公民个人信息'
            },
            {
                'case_id': 'DATA_002',
                'type': '跨境传输未评估',
                'description': '某公司未通过安全评估即向境外提供重要数据',
                'law_violated': '数据安全法第31条',
                'penalty': '罚款100万元,暂停业务',
                'lessons_learned': '重要数据出境必须通过安全评估'
            },
            {
                'case_id': 'DATA_003',
                'type': 'PCI-DSS违规',
                'description': '某商户未加密存储信用卡信息',
                'standard_violated': 'PCI-DSS Requirement 3',
                'penalty': '罚款50万美元,品牌暂停',
                'lessons_learned': '持卡人数据必须加密存储'
            }
        ]
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行数据合规评估
        
        Args:
            audit_data: 审核数据,包含:
                - company_name: 公司名称
                - country_of_registration: 注册国家
                - operating_regions: 经营地区
                - data_storage_location: 数据存储位置
                - data_processing_location: 数据处理位置
                - user_geographic_distribution: 用户地理分布
                - gdpr_compliance: GDPR合规状态
                - pci_dss_compliance: PCI-DSS合规状态
                - transaction_volume_annual: 年交易量
        
        Returns:
            评估结果,包含:
                - overall_compliance: 总体合规状态
                - gdpr_compliance: GDPR合规详情
                - data_localization: 数据本地化合规详情
                - pci_dss_compliance: PCI-DSS合规详情
                - cross_border_issues: 跨境传输问题
                - recommendations: 建议措施
        """
        results = {
            'overall_compliance': {
                'is_compliant': True,
                'risk_level': 'low'
            },
            'gdpr_compliance': {},
            'data_localization': {},
            'pci_dss_compliance': {},
            'cross_border_issues': [],
            'recommendations': [],
            'assessment_metadata': {
                'jurisdictions_checked': [],
                'laws_applicable': [],
                'assessment_timestamp': datetime.now().isoformat()
            }
        }
        
        operating_regions = audit_data.get('operating_regions', [])
        data_storage_location = audit_data.get('data_storage_location', '')
        user_geographic_distribution = audit_data.get('user_geographic_distribution', {})
        
        # 1. GDPR合规检查
        if self._needs_gdpr_compliance(operating_regions, user_geographic_distribution):
            results['gdpr_compliance'] = self._check_gdpr_compliance(audit_data)
            results['assessment_metadata']['jurisdictions_checked'].extend(['EU', 'EEA', 'UK'])
            results['assessment_metadata']['laws_applicable'].append('GDPR')
        
        # 2. 数据本地化合规检查
        results['data_localization'] = self._check_data_localization(
            operating_regions,
            data_storage_location,
            user_geographic_distribution
        )
        
        # 3. PCI-DSS合规检查
        results['pci_dss_compliance'] = self._check_pci_dss_compliance(audit_data)
        results['assessment_metadata']['laws_applicable'].append('PCI-DSS')
        
        # 4. 中国数据保护法合规检查
        if 'China' in operating_regions or user_geographic_distribution.get('China', 0) > 0:
            china_compliance = self._check_china_data_compliance(audit_data)
            results['china_data_compliance'] = china_compliance
            results['assessment_metadata']['jurisdictions_checked'].append('China')
            results['assessment_metadata']['laws_applicable'].extend([
                '个人信息保护法', 
                '数据安全法',
                '网络安全法'
            ])
        
        # 5. 跨境数据传输问题识别
        results['cross_border_issues'] = self._identify_cross_border_issues(audit_data)
        
        # 6. 综合评估
        results['overall_compliance'] = self._assess_overall_compliance(results)
        
        # 7. 生成建议
        results['recommendations'] = self._generate_recommendations(results)
        
        return results
    
    def _needs_gdpr_compliance(self, operating_regions: List[str], user_distribution: Dict) -> bool:
        """判断是否需要GDPR合规"""
        gdpr_jurisdictions = ['EU', 'EEA', 'UK', 'Germany', 'France', 'Italy', 'Spain', 'Netherlands']
        
        # 检查经营地区
        for region in operating_regions:
            if region in gdpr_jurisdictions:
                return True
        
        # 检查用户分布
        for jurisdiction in gdpr_jurisdictions:
            if user_distribution.get(jurisdiction, 0) > 0:
                return True
        
        return False
    
    def _check_gdpr_compliance(self, audit_data: Dict) -> Dict:
        """检查GDPR合规性"""
        gdpr_status = audit_data.get('gdpr_compliance', {})
        
        result = {
            'applicable': True,
            'is_compliant': True,
            'requirements_status': {},
            'deficiencies': []
        }
        
        # 检查各项要求
        requirements = self.data_protection_laws['GDPR']['key_requirements']
        
        for req in requirements:
            status = gdpr_status.get(req, 'unknown')
            result['requirements_status'][req] = status
            
            if status == 'unknown' or status == False:
                result['is_compliant'] = False
                result['deficiencies'].append({
                    'requirement': req,
                    'status': status,
                    'severity': 'high'
                })
        
        # 检查DPO任命
        if not gdpr_status.get('dpo_appointed'):
            result['deficiencies'].append({
                'requirement': '数据保护官(DPO)任命',
                'status': 'missing',
                'severity': 'high'
            })
            result['is_compliant'] = False
        
        # 检查跨境传输机制
        cross_border_mechanism = gdpr_status.get('cross_border_transfer_mechanism')
        if cross_border_mechanism:
            valid_mechanisms = self.data_protection_laws['GDPR']['cross_border_transfer_mechanisms']
            if cross_border_mechanism.lower() not in [m.lower() for m in valid_mechanisms]:
                result['deficiencies'].append({
                    'requirement': '有效的跨境传输机制',
                    'status': 'invalid',
                    'severity': 'critical'
                })
                result['is_compliant'] = False
        
        return result
    
    def _check_data_localization(
        self, 
        operating_regions: List[str],
        storage_location: str,
        user_distribution: Dict
    ) -> Dict:
        """检查数据本地化合规"""
        result = {
            'has_localization_requirement': False,
            'is_compliant': True,
            'country_requirements': [],
            'violations': []
        }
        
        # 检查每个有数据本地化要求的国家
        for country, requirements in self.data_localization_requirements.items():
            # 判断是否适用
            user_count = user_distribution.get(country, 0)
            is_applicable = (
                country in operating_regions or 
                user_count > 0
            )
            
            if is_applicable:
                result['has_localization_requirement'] = True
                
                country_req = {
                    'country': country,
                    'required': requirements['required'],
                    'scope': requirements['scope'],
                    'law_reference': requirements['law_reference']
                }
                
                # 检查合规性
                if requirements['required']:
                    # 简化判断:存储地应包含国家名称
                    if country.lower() not in storage_location.lower():
                        country_req['compliant'] = False
                        country_req['violation'] = f'{country}用户数据未存储在境内'
                        result['violations'].append({
                            'country': country,
                            'violation': country_req['violation'],
                            'severity': 'critical',
                            'law_reference': requirements['law_reference']
                        })
                        result['is_compliant'] = False
                    else:
                        country_req['compliant'] = True
                
                result['country_requirements'].append(country_req)
        
        return result
    
    def _check_pci_dss_compliance(self, audit_data: Dict) -> Dict:
        """检查PCI-DSS合规性"""
        pci_status = audit_data.get('pci_dss_compliance', {})
        annual_volume = audit_data.get('transaction_volume_annual', 0)
        
        result = {
            'applicable': True,
            'is_compliant': True,
            'compliance_level': 'unknown',
            'certificate_valid': False,
            'requirements_status': {},
            'deficiencies': []
        }
        
        # 确定合规级别
        if annual_volume > 6000000:
            result['compliance_level'] = 'Level 1'
        elif annual_volume > 1000000:
            result['compliance_level'] = 'Level 2'
        elif annual_volume > 20000:
            result['compliance_level'] = 'Level 3'
        else:
            result['compliance_level'] = 'Level 4'
        
        # 检查证书有效性
        certificate = pci_status.get('certificate')
        if certificate:
            expiry_date = certificate.get('expiry_date')
            if expiry_date:
                try:
                    expiry = datetime.strptime(expiry_date, '%Y-%m-%d')
                    if expiry > datetime.now():
                        result['certificate_valid'] = True
                    else:
                        result['deficiencies'].append({
                            'type': 'certificate_expired',
                            'description': 'PCI-DSS证书已过期',
                            'severity': 'critical'
                        })
                        result['is_compliant'] = False
                except:
                    pass
        
        # 检查AOC(Attestation of Compliance)
        if not pci_status.get('aoc_provided'):
            result['deficiencies'].append({
                'type': 'missing_aoc',
                'description': '缺少PCI-DSS合规证明(AOC)',
                'severity': 'high'
            })
            result['is_compliant'] = False
        
        # 检查季度网络扫描
        if not pci_status.get('quarterly_scan_completed'):
            result['deficiencies'].append({
                'type': 'missing_quarterly_scan',
                'description': '未完成季度网络扫描',
                'severity': 'medium'
            })
        
        return result
    
    def _check_china_data_compliance(self, audit_data: Dict) -> Dict:
        """检查中国数据保护法合规"""
        result = {
            'applicable': True,
            'is_compliant': True,
            'pil_compliance': {},
            'dsl_compliance': {},
            'deficiencies': []
        }
        
        # 个人信息保护法合规
        pil_status = audit_data.get('china_pil_compliance', {})
        pil_requirements = self.data_protection_laws['China_PIL']['key_requirements']
        
        for req in pil_requirements:
            status = pil_status.get(req, 'unknown')
            result['pil_compliance'][req] = status
            
            if status == 'unknown' or status == False:
                result['deficiencies'].append({
                    'law': '个人信息保护法',
                    'requirement': req,
                    'status': status,
                    'severity': 'high'
                })
                result['is_compliant'] = False
        
        # 数据安全法合规
        dsl_status = audit_data.get('china_dsl_compliance', {})
        dsl_requirements = self.data_protection_laws['China_DSL']['key_requirements']
        
        for req in dsl_requirements:
            status = dsl_status.get(req, 'unknown')
            result['dsl_compliance'][req] = status
        
        # 跨境传输安全评估
        if not pil_status.get('cross_border_assessment_completed'):
            result['deficiencies'].append({
                'law': '个人信息保护法',
                'requirement': '跨境传输安全评估',
                'status': 'not_completed',
                'severity': 'critical'
            })
            result['is_compliant'] = False
        
        return result
    
    def _identify_cross_border_issues(self, audit_data: Dict) -> List[Dict]:
        """识别跨境数据传输问题"""
        issues = []
        
        storage_location = audit_data.get('data_storage_location', '')
        operating_regions = audit_data.get('operating_regions', [])
        user_distribution = audit_data.get('user_geographic_distribution', {})
        
        # 检查是否存在跨境传输
        for country in operating_regions:
            if country.lower() not in storage_location.lower():
                # 数据跨境传输
                issues.append({
                    'type': 'cross_border_transfer',
                    'from_country': country,
                    'to_location': storage_location,
                    'description': f'{country}用户数据跨境传输至{storage_location}',
                    'requires_assessment': True
                })
        
        return issues
    
    def _assess_overall_compliance(self, results: Dict) -> Dict:
        """评估整体合规性"""
        is_compliant = True
        risk_level = 'low'
        
        # GDPR
        if results.get('gdpr_compliance', {}).get('is_compliant') == False:
            is_compliant = False
            risk_level = 'high'
        
        # 数据本地化
        if results.get('data_localization', {}).get('is_compliant') == False:
            is_compliant = False
            risk_level = 'critical'
        
        # PCI-DSS
        if results.get('pci_dss_compliance', {}).get('is_compliant') == False:
            is_compliant = False
            if risk_level != 'critical':
                risk_level = 'high'
        
        # 中国数据保护
        if results.get('china_data_compliance', {}).get('is_compliant') == False:
            is_compliant = False
            risk_level = 'critical'
        
        return {
            'is_compliant': is_compliant,
            'risk_level': risk_level
        }
    
    def _generate_recommendations(self, results: Dict) -> List[str]:
        """生成建议措施"""
        recommendations = []
        
        # GDPR违规
        if not results['gdpr_compliance'].get('is_compliant', True):
            recommendations.append("\n⚠️ GDPR合规问题:")
            for deficiency in results['gdpr_compliance'].get('deficiencies', []):
                recommendations.append(f"   - {deficiency['requirement']}: {deficiency['status']}")
            recommendations.append("   → 建议聘请GDPR合规顾问")
            recommendations.append("   → 完成DPO任命和隐私政策更新")
        
        # 数据本地化违规
        if not results['data_localization'].get('is_compliant', True):
            recommendations.append("\n🚫 数据本地化违规:")
            for violation in results['data_localization'].get('violations', []):
                recommendations.append(f"   - {violation['country']}: {violation['violation']}")
                recommendations.append(f"     法律依据: {violation['law_reference']}")
            recommendations.append("   → 在相关国家建立数据中心或使用本地云服务")
            recommendations.append("   → 申请跨境数据传输安全评估")
        
        # PCI-DSS违规
        if not results['pci_dss_compliance'].get('is_compliant', True):
            recommendations.append("\n⚠️ PCI-DSS合规问题:")
            for deficiency in results['pci_dss_compliance'].get('deficiencies', []):
                recommendations.append(f"   - {deficiency['description']}")
            recommendations.append("   → 立即完成PCI-DSS合规评估")
            recommendations.append("   → 修复安全漏洞并获取合规证书")
        
        # 中国数据保护
        if results.get('china_data_compliance', {}).get('is_compliant') == False:
            recommendations.append("\n🚫 中国数据保护法违规:")
            for deficiency in results['china_data_compliance'].get('deficiencies', []):
                recommendations.append(f"   - {deficiency['law']}: {deficiency['requirement']}")
            recommendations.append("   → 在中国境内建立数据中心存储用户数据")
            recommendations.append("   → 向网信办申请跨境数据传输安全评估")
            recommendations.append("   → 完成个人信息保护影响评估")
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    skill = DataComplianceSkill()
    
    test_case = {
        'company_name': 'Global Payment Tech Ltd',
        'country_of_registration': 'Singapore',
        'operating_regions': ['Singapore', 'China', 'EU'],
        'data_storage_location': 'Singapore',
        'data_processing_location': 'Singapore',
        'user_geographic_distribution': {
            'China': 500000,
            'Singapore': 100000,
            'Germany': 50000
        },
        'gdpr_compliance': {
            'dpo_appointed': False,
            'privacy_policy_published': True,
            'cross_border_transfer_mechanism': 'SCCs'
        },
        'china_pil_compliance': {
            '个人同意机制': True,
            '个人信息保护影响评估': False,
            'cross_border_assessment_completed': False
        },
        'pci_dss_compliance': {
            'certificate': {
                'expiry_date': '2026-12-31'
            },
            'aoc_provided': True,
            'quarterly_scan_completed': True
        },
        'transaction_volume_annual': 5000000
    }
    
    result = skill.execute(test_case)
    print(json.dumps(result, indent=2, ensure_ascii=False))
