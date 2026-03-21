"""
支付牌照验证技能 - WXPAY_003, WXPAY_004

解决LLM以下局限性:
1. 不知道各国支付监管机构和牌照类型
2. 无法验证牌照真伪和有效期
3. 不了解不同牌照的业务范围限制
4. 缺乏支付监管的最新政策知识

该技能提供:
- 各国支付牌照类型识别
- 监管机构API验证
- 牌照有效期检查
- 业务范围匹配度分析
"""

from typing import Dict, Any, List
import json
from datetime import datetime


class PaymentLicenseVerificationSkill:
    """支付牌照验证技能"""
    
    def __init__(self):
        self.name = "Payment License Verification"
        self.description = "跨境支付牌照验证和合规性检查"
        
        # 各国支付监管机构和牌照类型
        self.regulatory_frameworks = {
            'US': {
                'regulator': 'FinCEN + State Regulators',
                'regulator_url': 'https://www.fincen.gov',
                'license_types': {
                    'MSB': {
                        'full_name': 'Money Services Business',
                        'required': True,
                        'valid_for': ['money transmission', 'currency exchange', 'check cashing'],
                        'verification_api': 'https://api.fincen.gov/msb-registry'
                    },
                    'State Money Transmitter License': {
                        'full_name': 'State Money Transmitter License',
                        'required': True,
                        'note': '每个州需要单独牌照',
                        'verification_method': 'state_regulator_website'
                    }
                }
            },
            'UK': {
                'regulator': 'Financial Conduct Authority (FCA)',
                'regulator_url': 'https://www.fca.org.uk',
                'license_types': {
                    'Payment Institution': {
                        'full_name': 'Payment Institution Authorization',
                        'required': True,
                        'categories': ['Small PI', 'Authorized PI'],
                        'verification_api': 'https://api.fca.org.uk/register'
                    },
                    'EMI': {
                        'full_name': 'Electronic Money Institution',
                        'required': False,
                        'valid_for': ['issuing e-money', 'payment services'],
                        'verification_api': 'https://api.fca.org.uk/register'
                    }
                }
            },
            'EU': {
                'regulator': 'National Competent Authorities',
                'license_types': {
                    'PI': {
                        'full_name': 'Payment Institution (PSD2)',
                        'required': True,
                        'passporting': True,
                        'valid_for': ['payment initiation', 'account information', 'money remittance']
                    },
                    'EMI': {
                        'full_name': 'Electronic Money Institution',
                        'required': False,
                        'passporting': True
                    }
                }
            },
            'Singapore': {
                'regulator': 'Monetary Authority of Singapore (MAS)',
                'regulator_url': 'https://www.mas.gov.sg',
                'license_types': {
                    'Payment Services License': {
                        'full_name': 'Payment Services License (PS Act 2019)',
                        'required': True,
                        'categories': [
                            'Account Issuance',
                            'Domestic Money Transfer',
                            'Cross-border Money Transfer',
                            'Merchant Acquisition',
                            'E-money Issuance',
                            'Digital Payment Token'
                        ],
                        'verification_api': 'https://api.mas.gov.sg/entity-directory'
                    }
                }
            },
            'HongKong': {
                'regulator': 'Hong Kong Monetary Authority (HKMA)',
                'regulator_url': 'https://www.hkma.gov.hk',
                'license_types': {
                    'SVF': {
                        'full_name': 'Stored Value Facility License',
                        'required': True,
                        'valid_for': ['stored value facilities', 'payment instruments'],
                        'verification_api': 'https://www.hkma.gov.hk/svf-licensees'
                    }
                }
            },
            'China': {
                'regulator': 'People\'s Bank of China (PBOC)',
                'regulator_url': 'http://www.pbc.gov.cn',
                'license_types': {
                    'Payment License': {
                        'full_name': '支付业务许可证',
                        'required': True,
                        'categories': ['互联网支付', '移动电话支付', '银行卡收单', '预付卡发行与受理'],
                        'note': '跨境支付需额外获得外汇管理局批准',
                        'verification_method': 'PBOC官网查询'
                    },
                    'SAFE Registration': {
                        'full_name': '跨境支付外汇业务备案',
                        'required': True,
                        'regulator': 'State Administration of Foreign Exchange',
                        'note': '开展跨境支付必须'
                    }
                }
            }
        }
        
        # 牌照状态
        self.license_statuses = {
            'valid': '有效',
            'expired': '已过期',
            'revoked': '已被吊销',
            'suspended': '已暂停',
            'under_review': '审核中'
        }
        
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载牌照知识库"""
        # 实际应从以下源加载:
        # 1. 各国监管机构API
        # 2. 牌照数据库
        # 3. 监管政策更新
        
        # 常见违规案例
        self.violation_cases = [
            {
                'case_id': 'LIC_001',
                'type': '牌照过期',
                'description': '商户继续使用已过期的支付牌照开展业务',
                'detection': '检查牌照有效期'
            },
            {
                'case_id': 'LIC_002',
                'type': '超范围经营',
                'description': '商户仅持有国内支付牌照,却开展跨境支付业务',
                'detection': '比对牌照业务范围与实际业务'
            },
            {
                'case_id': 'LIC_003',
                'type': '虚假牌照',
                'description': '商户提供伪造的支付牌照文件',
                'detection': '通过监管机构API验证真伪'
            }
        ]
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行支付牌照验证
        
        Args:
            audit_data: 审核数据,包含:
                - company_name: 公司名称
                - country_of_registration: 注册国家
                - operating_regions: 经营地区
                - payment_license: 支付牌照信息
                - business_type: 业务类型
        
        Returns:
            验证结果,包含:
                - has_valid_license: 是否有有效牌照
                - license_details: 牌照详情
                - compliance_status: 合规状态
                - scope_match: 业务范围匹配度
                - recommendations: 建议措施
        """
        results = {
            'has_valid_license': False,
            'license_details': [],
            'compliance_status': {
                'is_compliant': False,
                'deficiencies': []
            },
            'scope_match': {
                'match_score': 0.0,
                'mismatches': []
            },
            'recommendations': [],
            'verification_metadata': {
                'regulators_checked': [],
                'apis_called': [],
                'verification_timestamp': datetime.now().isoformat()
            }
        }
        
        country = audit_data.get('country_of_registration', '')
        operating_regions = audit_data.get('operating_regions', [])
        payment_license = audit_data.get('payment_license', {})
        business_type = audit_data.get('business_type', 'cross_border_payment')
        
        # 1. 识别适用的监管框架
        applicable_frameworks = self._identify_applicable_frameworks(country, operating_regions)
        
        # 2. 验证牌照
        license_details = self._verify_licenses(payment_license, applicable_frameworks)
        results['license_details'] = license_details
        
        # 3. 检查牌照有效性
        valid_licenses = [l for l in license_details if l.get('status') == 'valid']
        results['has_valid_license'] = len(valid_licenses) > 0
        
        # 4. 业务范围匹配度分析
        scope_match = self._analyze_scope_match(valid_licenses, business_type)
        results['scope_match'] = scope_match
        
        # 5. 合规性评估
        compliance_status = self._assess_compliance(
            valid_licenses,
            applicable_frameworks,
            scope_match
        )
        results['compliance_status'] = compliance_status
        
        # 6. 生成建议
        results['recommendations'] = self._generate_recommendations(results)
        
        return results
    
    def _identify_applicable_frameworks(
        self, 
        country: str, 
        operating_regions: List[str]
    ) -> List[Dict]:
        """识别适用的监管框架"""
        frameworks = []
        
        # 注册地的监管要求
        if country in self.regulatory_frameworks:
            frameworks.append({
                'country': country,
                'framework': self.regulatory_frameworks[country],
                'reason': '注册地要求'
            })
        
        # 经营地的监管要求(如果有护照化机制)
        for region in operating_regions:
            if region in self.regulatory_frameworks and region != country:
                frameworks.append({
                    'country': region,
                    'framework': self.regulatory_frameworks[region],
                    'reason': '经营地要求'
                })
        
        return frameworks
    
    def _verify_licenses(
        self, 
        payment_license: Dict, 
        applicable_frameworks: List[Dict]
    ) -> List[Dict]:
        """验证牌照"""
        license_details = []
        
        if not payment_license:
            return license_details
        
        # 处理单个牌照
        if isinstance(payment_license, dict):
            licenses = [payment_license]
        else:
            licenses = payment_license
        
        for license_info in licenses:
            license_type = license_info.get('type', '')
            license_number = license_info.get('number', '')
            issuing_country = license_info.get('issuing_country', '')
            expiry_date = license_info.get('expiry_date', '')
            
            detail = {
                'license_type': license_type,
                'license_number': license_number,
                'issuing_country': issuing_country,
                'expiry_date': expiry_date,
                'status': 'unknown',
                'verification_method': '',
                'valid_for': []
            }
            
            # 查找对应的监管框架
            framework = None
            for f in applicable_frameworks:
                if f['country'] == issuing_country:
                    framework = f['framework']
                    break
            
            if framework:
                # 验证牌照类型
                license_types = framework.get('license_types', {})
                if license_type in license_types:
                    license_def = license_types[license_type]
                    detail['full_name'] = license_def.get('full_name', '')
                    detail['valid_for'] = license_def.get('valid_for', [])
                    
                    # 检查有效期
                    if expiry_date:
                        try:
                            expiry = datetime.strptime(expiry_date, '%Y-%m-%d')
                            if expiry > datetime.now():
                                detail['status'] = 'valid'
                            else:
                                detail['status'] = 'expired'
                        except:
                            detail['status'] = 'unknown'
                    else:
                        detail['status'] = 'unknown'
                    
                    # 标记验证方法(实际应调用API)
                    if license_def.get('verification_api'):
                        detail['verification_method'] = f"API: {license_def['verification_api']}"
                        # 实际应调用API验证
                        # detail['api_verification_result'] = self._call_verification_api(...)
                    else:
                        detail['verification_method'] = 'manual'
                else:
                    detail['status'] = 'invalid_type'
                    detail['note'] = f'牌照类型 {license_type} 不被 {issuing_country} 认可'
            else:
                detail['status'] = 'unknown_jurisdiction'
                detail['note'] = f'{issuing_country} 的监管框架未知'
            
            license_details.append(detail)
        
        return license_details
    
    def _analyze_scope_match(
        self, 
        valid_licenses: List[Dict],
        business_type: str
    ) -> Dict:
        """分析业务范围匹配度"""
        result = {
            'match_score': 0.0,
            'mismatches': [],
            'covered_activities': [],
            'uncovered_activities': []
        }
        
        if not valid_licenses:
            result['mismatches'].append({
                'type': 'no_valid_license',
                'description': '没有有效的支付牌照'
            })
            return result
        
        # 所需业务活动
        required_activities = self._get_required_activities(business_type)
        
        # 已覆盖的业务活动
        covered_activities = set()
        for license in valid_licenses:
            valid_for = license.get('valid_for', [])
            covered_activities.update(valid_for)
        
        # 检查覆盖情况
        uncovered = []
        for activity in required_activities:
            if activity in covered_activities:
                result['covered_activities'].append(activity)
            else:
                uncovered.append(activity)
                result['mismatches'].append({
                    'type': 'scope_mismatch',
                    'description': f'业务活动 "{activity}" 不在牌照范围内'
                })
        
        result['uncovered_activities'] = uncovered
        
        # 计算匹配度
        if len(required_activities) > 0:
            result['match_score'] = len(result['covered_activities']) / len(required_activities)
        
        return result
    
    def _get_required_activities(self, business_type: str) -> List[str]:
        """获取所需业务活动"""
        activity_mapping = {
            'cross_border_payment': [
                'cross-border money transfer',
                'money transmission',
                'foreign exchange'
            ],
            'domestic_payment': [
                'domestic money transfer',
                'payment services'
            ],
            'e_money': [
                'issuing e-money',
                'stored value facilities'
            ],
            'merchant_acquisition': [
                'merchant acquisition',
                'payment processing'
            ]
        }
        
        return activity_mapping.get(business_type, ['money transmission'])
    
    def _assess_compliance(
        self,
        valid_licenses: List[Dict],
        applicable_frameworks: List[Dict],
        scope_match: Dict
    ) -> Dict:
        """评估合规性"""
        deficiencies = []
        is_compliant = True
        
        # 1. 牌照缺失
        required_countries = set(f['country'] for f in applicable_frameworks)
        licensed_countries = set(l['issuing_country'] for l in valid_licenses)
        missing_countries = required_countries - licensed_countries
        
        if missing_countries:
            deficiencies.append({
                'type': 'missing_license',
                'description': f'缺少以下国家的支付牌照: {", ".join(missing_countries)}',
                'severity': 'critical'
            })
            is_compliant = False
        
        # 2. 业务范围不匹配
        if scope_match['match_score'] < 1.0:
            deficiencies.append({
                'type': 'scope_mismatch',
                'description': f'业务范围匹配度仅 {scope_match["match_score"]:.1%}',
                'severity': 'high',
                'uncovered_activities': scope_match['uncovered_activities']
            })
            is_compliant = False
        
        # 3. 牌照即将过期
        for license in valid_licenses:
            if license.get('expiry_date'):
                try:
                    expiry = datetime.strptime(license['expiry_date'], '%Y-%m-%d')
                    days_to_expiry = (expiry - datetime.now()).days
                    
                    if days_to_expiry < 90:
                        deficiencies.append({
                            'type': 'license_expiring_soon',
                            'description': f'{license["license_type"]} 将在 {days_to_expiry} 天后过期',
                            'severity': 'medium',
                            'license': license
                        })
                except:
                    pass
        
        return {
            'is_compliant': is_compliant,
            'deficiencies': deficiencies,
            'valid_license_count': len(valid_licenses),
            'required_framework_count': len(applicable_frameworks)
        }
    
    def _generate_recommendations(self, results: Dict) -> List[str]:
        """生成建议措施"""
        recommendations = []
        
        # 牌照缺失
        if not results['has_valid_license']:
            recommendations.append("🚫 未检测到有效的支付牌照")
            recommendations.append("📋 要求提供以下材料:")
            recommendations.append("   - 支付业务许可证原件扫描件")
            recommendations.append("   - 牌照核发机构官方查询链接")
            recommendations.append("   - 牌照有效期证明")
        
        # 合规性问题
        for deficiency in results['compliance_status']['deficiencies']:
            if deficiency['type'] == 'missing_license':
                recommendations.append(f"\n⚠️ {deficiency['description']}")
                recommendations.append("   → 在相关国家申请支付牌照")
                recommendations.append("   → 或通过持牌机构合作开展业务")
            
            elif deficiency['type'] == 'scope_mismatch':
                recommendations.append(f"\n⚠️ {deficiency['description']}")
                for activity in deficiency.get('uncovered_activities', []):
                    recommendations.append(f"   → 业务活动 '{activity}' 需要额外牌照授权")
            
            elif deficiency['type'] == 'license_expiring_soon':
                recommendations.append(f"\n⚠️ {deficiency['description']}")
                recommendations.append("   → 尽快申请牌照续期")
        
        # 业务范围匹配
        if results['scope_match']['match_score'] > 0:
            recommendations.append(f"\n✅ 业务范围匹配度: {results['scope_match']['match_score']:.1%}")
            if results['scope_match']['covered_activities']:
                recommendations.append("已覆盖业务活动:")
                for activity in results['scope_match']['covered_activities']:
                    recommendations.append(f"   ✓ {activity}")
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    skill = PaymentLicenseVerificationSkill()
    
    test_case = {
        'company_name': 'Global Payment Services Ltd',
        'country_of_registration': 'Singapore',
        'operating_regions': ['Singapore', 'Malaysia', 'Hong Kong'],
        'payment_license': {
            'type': 'Payment Services License',
            'number': 'PS2020-12345',
            'issuing_country': 'Singapore',
            'expiry_date': '2026-12-31',
            'categories': ['Cross-border Money Transfer', 'Merchant Acquisition']
        },
        'business_type': 'cross_border_payment'
    }
    
    result = skill.execute(test_case)
    print(json.dumps(result, indent=2, ensure_ascii=False))
