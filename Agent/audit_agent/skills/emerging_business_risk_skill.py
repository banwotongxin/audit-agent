"""
新兴业务风险评估技能 - AI生成内容、NFT、DeFi等

解决LLM以下局限性:
1. 缺乏新兴业务模式的深度理解
2. 无法识别新技术的风险点
3. 不了解监管对新业务的最新态度
4. 缺乏行业最佳实践知识

该技能提供:
- 新兴业务模式识别
- 风险点深度分析
- 监管趋势解读
- 最佳实践建议
"""

from typing import Dict, Any, List
import json
import re


class EmergingBusinessRiskSkill:
    """新兴业务风险评估技能"""
    
    def __init__(self):
        self.name = "Emerging Business Risk Assessment"
        self.description = "AI、NFT、DeFi等新兴业务风险识别"
        
        # 新兴业务类型和风险矩阵
        self.emerging_business_types = {
            'ai_generated_content': {
                'name': 'AI生成内容平台',
                'keywords': ['AI generated', 'AI art', 'AI writing', 'AI music', 'ChatGPT', 'Midjourney', 'DALL-E'],
                'risk_categories': {
                    'intellectual_property': {
                        'risk_level': 'critical',
                        'issues': [
                            'AI训练数据版权争议',
                            '生成作品著作权归属不明',
                            '可能侵犯现有作品版权',
                            '缺乏原创性证明'
                        ],
                        'mitigation': [
                            '建立AI训练数据授权体系',
                            '明确生成作品版权归属',
                            '建立版权审查机制',
                            '提供原创性声明和证明'
                        ]
                    },
                    'content_safety': {
                        'risk_level': 'high',
                        'issues': [
                            '可能生成违法有害内容',
                            '深度伪造(Deepfake)风险',
                            '虚假信息传播',
                            '儿童不适宜内容'
                        ],
                        'mitigation': [
                            '建立AI内容审核系统',
                            '部署深度伪造检测技术',
                            '用户举报机制',
                            '年龄验证系统'
                        ]
                    },
                    'money_laundering': {
                        'risk_level': 'medium',
                        'issues': [
                            'AI生成作品可能用于洗钱',
                            '虚拟艺术品高价交易掩饰资金来源',
                            '缺乏实际价值评估标准'
                        ],
                        'mitigation': [
                            '大额交易AML审查',
                            '建立价格合理性评估机制',
                            '监控异常交易模式'
                        ]
                    }
                }
            },
            'nft_marketplace': {
                'name': 'NFT交易平台',
                'keywords': ['NFT', 'non-fungible token', 'digital collectible', 'crypto art'],
                'risk_categories': {
                    'money_laundering': {
                        'risk_level': 'critical',
                        'issues': [
                            'NFT作为洗钱工具',
                            '自买自卖操纵价格',
                            '通过NFT转移非法资金',
                            '匿名交易规避监管'
                        ],
                        'mitigation': [
                            '强化KYC/AML措施',
                            '监控异常价格波动',
                            '建立价格操纵检测系统',
                            '要求实名交易'
                        ]
                    },
                    'fraud': {
                        'risk_level': 'critical',
                        'issues': [
                            'Rug Pull骗局',
                            '虚假项目欺诈',
                            '未经授权的NFT铸造',
                            '智能合约漏洞'
                        ],
                        'mitigation': [
                            '项目审核机制',
                            '智能合约安全审计',
                            '版权验证系统',
                            '用户教育'
                        ]
                    },
                    'intellectual_property': {
                        'risk_level': 'high',
                        'issues': [
                            '未经授权铸造他人作品',
                            '版权归属争议',
                            '盗版NFT'
                        ],
                        'mitigation': [
                            '版权验证流程',
                            '原创性证明要求',
                            '侵权下架机制',
                            '版权投诉处理'
                        ]
                    },
                    'regulatory_uncertainty': {
                        'risk_level': 'high',
                        'issues': [
                            '各国监管政策不明确',
                            '可能被认定为证券',
                            '税务合规风险'
                        ],
                        'mitigation': [
                            '监控各国监管动态',
                            '法律意见书',
                            '合规税务申报'
                        ]
                    }
                }
            },
            'defi_protocol': {
                'name': 'DeFi去中心化金融协议',
                'keywords': ['DeFi', 'decentralized finance', 'yield farming', 'liquidity mining', 'DEX'],
                'risk_categories': {
                    'regulatory_compliance': {
                        'risk_level': 'critical',
                        'issues': [
                            '可能被认定为证券交易',
                            '缺乏适当的金融牌照',
                            '违反证券法',
                            '监管套利'
                        ],
                        'mitigation': [
                            '获取法律合规意见',
                            '申请相关金融牌照',
                            '与监管机构沟通',
                            '建立合规框架'
                        ]
                    },
                    'smart_contract_risk': {
                        'risk_level': 'critical',
                        'issues': [
                            '智能合约漏洞',
                            '代码漏洞被利用',
                            '预言机操纵',
                            '闪电贷攻击'
                        ],
                        'mitigation': [
                            '智能合约审计',
                            '漏洞赏金计划',
                            '多重签名机制',
                            '时间锁和延迟'
                        ]
                    },
                    'money_laundering': {
                        'risk_level': 'critical',
                        'issues': [
                            '混币器服务洗钱',
                            '匿名交易规避AML',
                            '跨境资金非法转移'
                        ],
                        'mitigation': [
                            '强化KYC/AML',
                            '交易监控',
                            '地址黑名单',
                            '合规桥接'
                        ]
                    }
                }
            },
            'virtual_goods_trading': {
                'name': '虚拟商品交易平台',
                'keywords': ['virtual goods', 'in-game items', 'game currency', 'skin trading'],
                'risk_categories': {
                    'money_laundering': {
                        'risk_level': 'high',
                        'issues': [
                            '虚拟货币洗钱',
                            '游戏道具转移资金',
                            '规避传统金融监管'
                        ],
                        'mitigation': [
                            '交易监控',
                            '大额交易审查',
                            '实名认证',
                            '异常行为检测'
                        ]
                    },
                    'gambling': {
                        'risk_level': 'high',
                        'issues': [
                            '可能涉及赌博活动',
                            '开箱机制争议',
                            '未成年人保护'
                        ],
                        'mitigation': [
                            '明确业务合法性',
                            '年龄验证',
                            '限制随机性',
                            '合规审查'
                        ]
                    }
                }
            },
            'crypto_payment': {
                'name': '加密货币支付服务',
                'keywords': ['cryptocurrency', 'bitcoin payment', 'crypto payment', 'stablecoin'],
                'risk_categories': {
                    'regulatory_compliance': {
                        'risk_level': 'critical',
                        'issues': [
                            '各国加密货币监管差异',
                            '可能违反证券法',
                            '外汇管制违规',
                            '税收合规风险'
                        ],
                        'mitigation': [
                            '获取各国支付牌照',
                            '合规稳定币使用',
                            '税务申报系统',
                            '法律合规意见'
                        ]
                    },
                    'money_laundering': {
                        'risk_level': 'critical',
                        'issues': [
                            '加密货币匿名性',
                            '混币服务风险',
                            '暗网交易关联'
                        ],
                        'mitigation': [
                            '强化KYC/AML',
                            '链上交易监控',
                            '地址风险评估',
                            '可疑交易报告'
                        ]
                    },
                    'price_volatility': {
                        'risk_level': 'high',
                        'issues': [
                            '加密货币价格波动大',
                            '汇率风险',
                            '结算风险'
                        ],
                        'mitigation': [
                            '使用稳定币',
                            '实时对冲',
                            '风险准备金',
                            '价格限制机制'
                        ]
                    }
                }
            }
        }
        
        # 监管态度数据库
        self.regulatory_attitudes = {
            'AI_generated_content': {
                'EU': {
                    'status': '正在立法',
                    'regulation': 'AI Act',
                    'key_requirements': [
                        '高风险AI系统需认证',
                        '透明度要求',
                        '人工监督'
                    ],
                    'risk_level': 'medium'
                },
                'US': {
                    'status': '行业自律为主',
                    'guidance': 'FTC Guidelines',
                    'key_requirements': [
                        '不得欺骗消费者',
                        '版权合规'
                    ],
                    'risk_level': 'medium'
                },
                'China': {
                    'status': '已立法',
                    'regulation': '生成式人工智能服务管理暂行办法',
                    'key_requirements': [
                        '算法备案',
                        '内容审核',
                        '数据合规'
                    ],
                    'risk_level': 'high'
                }
            },
            'NFT': {
                'US': {
                    'status': '监管不明确',
                    'guidance': 'SEC enforcement actions',
                    'key_requirements': [
                        '可能被认定为证券',
                        '需遵守证券法'
                    ],
                    'risk_level': 'high'
                },
                'EU': {
                    'status': '纳入MiCA监管',
                    'regulation': 'Markets in Crypto-Assets Regulation',
                    'key_requirements': [
                        '发行人披露要求',
                        '投资者保护'
                    ],
                    'risk_level': 'medium'
                },
                'China': {
                    'status': '严格限制',
                    'policy': '禁止NFT金融化交易',
                    'key_requirements': [
                        '不得开设二级市场',
                        '不得金融化',
                        '不得炒作'
                    ],
                    'risk_level': 'critical'
                }
            },
            'DeFi': {
                'US': {
                    'status': '积极监管',
                    'guidance': 'SEC/CFTC enforcement',
                    'key_requirements': [
                        '可能被认定为证券',
                        '需注册或豁免'
                    ],
                    'risk_level': 'critical'
                },
                'EU': {
                    'status': '部分纳入MiCA',
                    'key_requirements': [
                        '去中心化程度评估',
                        '合规框架尚在完善'
                    ],
                    'risk_level': 'high'
                },
                'China': {
                    'status': '禁止',
                    'policy': '禁止DeFi相关活动',
                    'risk_level': 'critical'
                }
            }
        }
        
        self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """加载新兴业务风险知识库"""
        # 典型风险案例
        self.risk_cases = [
            {
                'case_id': 'EMERGE_001',
                'business_type': 'NFT Marketplace',
                'case_name': 'OpenSea内幕交易案',
                'description': 'OpenSea员工利用内幕信息提前购买NFT获利',
                'risk_category': 'fraud',
                'lesson_learned': '需要建立内部合规控制'
            },
            {
                'case_id': 'EMERGE_002',
                'business_type': 'NFT Marketplace',
                'case_name': 'Beeple NFT版权争议',
                'description': 'NFT买家误以为购买了版权,实际仅为数字资产所有权',
                'risk_category': 'intellectual_property',
                'lesson_learned': '需明确NFT权利范围和版权归属'
            },
            {
                'case_id': 'EMERGE_003',
                'business_type': 'AI Generated Content',
                'case_name': 'Getty Images诉Stability AI',
                'description': 'AI公司未经授权使用Getty图片训练模型',
                'risk_category': 'intellectual_property',
                'lesson_learned': 'AI训练数据需合法授权'
            }
        ]
    
    def execute(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行新兴业务风险评估
        
        Args:
            audit_data: 审核数据,包含:
                - business_description: 业务描述
                - business_category: 业务类别
                - operating_regions: 经营地区
                - product_service_details: 产品服务详情
        
        Returns:
            评估结果,包含:
                - business_type: 业务类型识别
                - risk_assessment: 风险评估
                - regulatory_attitude: 监管态度
                - compliance_requirements: 合规要求
                - recommendations: 建议措施
        """
        results = {
            'business_type': {
                'identified': False,
                'type': None,
                'confidence': 0.0
            },
            'risk_assessment': {
                'overall_risk_level': 'unknown',
                'risk_categories': [],
                'critical_risks': []
            },
            'regulatory_attitude': {},
            'compliance_requirements': [],
            'recommendations': [],
            'assessment_metadata': {
                'assessment_timestamp': datetime.now().isoformat(),
                'risk_cases_referenced': []
            }
        }
        
        business_description = audit_data.get('business_description', '')
        business_category = audit_data.get('business_category', '')
        operating_regions = audit_data.get('operating_regions', [])
        
        # 1. 识别业务类型
        business_type = self._identify_business_type(business_description, business_category)
        results['business_type'] = business_type
        
        if not business_type['identified']:
            results['recommendations'].append("⚠️ 无法识别业务类型,建议人工审核")
            return results
        
        # 2. 风险评估
        risk_assessment = self._assess_risks(
            business_type['type'],
            audit_data
        )
        results['risk_assessment'] = risk_assessment
        
        # 3. 监管态度分析
        regulatory_attitude = self._analyze_regulatory_attitude(
            business_type['type'],
            operating_regions
        )
        results['regulatory_attitude'] = regulatory_attitude
        
        # 4. 合规要求
        compliance_requirements = self._extract_compliance_requirements(
            business_type['type'],
            operating_regions
        )
        results['compliance_requirements'] = compliance_requirements
        
        # 5. 生成建议
        results['recommendations'] = self._generate_recommendations(results)
        
        return results
    
    def _identify_business_type(self, description: str, category: str) -> Dict:
        """识别业务类型"""
        result = {
            'identified': False,
            'type': None,
            'confidence': 0.0,
            'matched_keywords': []
        }
        
        # 合并描述和类别
        text = f"{description} {category}".lower()
        
        # 匹配关键词
        best_match = None
        max_confidence = 0.0
        
        for business_type, config in self.emerging_business_types.items():
            keywords = config['keywords']
            matches = []
            
            for keyword in keywords:
                if keyword.lower() in text:
                    matches.append(keyword)
            
            if matches:
                confidence = len(matches) / len(keywords)
                
                if confidence > max_confidence:
                    max_confidence = confidence
                    best_match = business_type
                    result['matched_keywords'] = matches
        
        if best_match and max_confidence >= 0.2:
            result['identified'] = True
            result['type'] = best_match
            result['confidence'] = max_confidence
            result['display_name'] = self.emerging_business_types[best_match]['name']
        
        return result
    
    def _assess_risks(self, business_type: str, audit_data: Dict) -> Dict:
        """评估风险"""
        result = {
            'overall_risk_level': 'low',
            'risk_categories': [],
            'critical_risks': []
        }
        
        if business_type not in self.emerging_business_types:
            return result
        
        business_config = self.emerging_business_types[business_type]
        risk_categories = business_config['risk_categories']
        
        risk_levels = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        max_risk = 1
        
        for category, details in risk_categories.items():
            risk_level = details['risk_level']
            risk_score = risk_levels.get(risk_level, 1)
            
            max_risk = max(max_risk, risk_score)
            
            result['risk_categories'].append({
                'category': category,
                'risk_level': risk_level,
                'issues': details['issues'],
                'mitigation': details['mitigation']
            })
            
            if risk_level == 'critical':
                result['critical_risks'].append({
                    'category': category,
                    'issues': details['issues']
                })
        
        # 确定整体风险等级
        risk_mapping = {4: 'critical', 3: 'high', 2: 'medium', 1: 'low'}
        result['overall_risk_level'] = risk_mapping[max_risk]
        
        return result
    
    def _analyze_regulatory_attitude(
        self, 
        business_type: str, 
        operating_regions: List[str]
    ) -> Dict:
        """分析监管态度"""
        result = {
            'jurisdictions': {},
            'highest_risk_jurisdiction': None,
            'regulatory_uncertainty': False
        }
        
        if business_type not in self.regulatory_attitudes:
            result['regulatory_uncertainty'] = True
            return result
        
        regulatory_info = self.regulatory_attitudes[business_type]
        risk_levels = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        max_risk = 0
        
        for region in operating_regions:
            if region in regulatory_info:
                region_info = regulatory_info[region]
                result['jurisdictions'][region] = region_info
                
                risk_score = risk_levels.get(region_info.get('risk_level', 'low'), 1)
                if risk_score > max_risk:
                    max_risk = risk_score
                    result['highest_risk_jurisdiction'] = region
        
        return result
    
    def _extract_compliance_requirements(
        self, 
        business_type: str, 
        operating_regions: List[str]
    ) -> List[Dict]:
        """提取合规要求"""
        requirements = []
        
        if business_type not in self.emerging_business_types:
            return requirements
        
        business_config = self.emerging_business_types[business_type]
        risk_categories = business_config['risk_categories']
        
        for category, details in risk_categories.items():
            for mitigation in details['mitigation']:
                requirements.append({
                    'category': category,
                    'requirement': mitigation,
                    'risk_level': details['risk_level']
                })
        
        # 添加地区特定要求
        if business_type in self.regulatory_attitudes:
            regulatory_info = self.regulatory_attitudes[business_type]
            
            for region in operating_regions:
                if region in regulatory_info:
                    region_info = regulatory_info[region]
                    
                    for req in region_info.get('key_requirements', []):
                        requirements.append({
                            'category': 'regulatory',
                            'requirement': req,
                            'region': region,
                            'risk_level': region_info.get('risk_level', 'medium')
                        })
        
        return requirements
    
    def _generate_recommendations(self, results: Dict) -> List[str]:
        """生成建议措施"""
        recommendations = []
        
        business_type = results['business_type']['type']
        if not business_type:
            recommendations.append("⚠️ 无法识别业务类型,建议人工专家审核")
            return recommendations
        
        # 业务类型识别
        recommendations.append(
            f"📋 识别为新兴业务类型: {results['business_type']['display_name']} "
            f"(置信度: {results['business_type']['confidence']:.1%})"
        )
        
        # 整体风险等级
        risk_level = results['risk_assessment']['overall_risk_level']
        risk_emoji = {'critical': '🚫', 'high': '⚠️', 'medium': '⚡', 'low': '✅'}
        
        recommendations.append(
            f"\n{risk_emoji.get(risk_level, '⚠️')} 整体风险等级: {risk_level.upper()}"
        )
        
        # 关键风险
        if results['risk_assessment']['critical_risks']:
            recommendations.append("\n🚫 关键风险:")
            for risk in results['risk_assessment']['critical_risks']:
                recommendations.append(f"   {risk['category']}:")
                for issue in risk['issues']:
                    recommendations.append(f"      - {issue}")
        
        # 监管态度
        if results['regulatory_attitude']['highest_risk_jurisdiction']:
            region = results['regulatory_attitude']['highest_risk_jurisdiction']
            region_info = results['regulatory_attitude']['jurisdictions'].get(region, {})
            
            recommendations.append(f"\n⚠️ 高风险监管地区: {region}")
            recommendations.append(f"   监管状态: {region_info.get('status', 'unknown')}")
            
            if region_info.get('policy'):
                recommendations.append(f"   政策: {region_info['policy']}")
            
            if region_info.get('key_requirements'):
                recommendations.append("   关键要求:")
                for req in region_info['key_requirements']:
                    recommendations.append(f"      - {req}")
        
        # 合规建议
        if results['compliance_requirements']:
            recommendations.append("\n📋 合规要求:")
            
            critical_reqs = [r for r in results['compliance_requirements'] if r['risk_level'] == 'critical']
            high_reqs = [r for r in results['compliance_requirements'] if r['risk_level'] == 'high']
            
            if critical_reqs:
                recommendations.append("   关键要求:")
                for req in critical_reqs[:3]:  # 最多显示3个
                    recommendations.append(f"      → {req['requirement']}")
            
            if high_reqs:
                recommendations.append("   重要要求:")
                for req in high_reqs[:3]:
                    recommendations.append(f"      → {req['requirement']}")
        
        # 风险缓解措施
        if results['risk_assessment']['risk_categories']:
            recommendations.append("\n🛡️ 风险缓解措施:")
            
            for category in results['risk_assessment']['risk_categories'][:2]:  # 最多2个类别
                if category['risk_level'] in ['critical', 'high']:
                    recommendations.append(f"   {category['category']}:")
                    for mitigation in category['mitigation'][:2]:  # 每个类别最多2个措施
                        recommendations.append(f"      ✓ {mitigation}")
        
        # 特殊建议
        business_config = self.emerging_business_types.get(business_type, {})
        
        if business_type == 'nft_marketplace' and 'China' in results['regulatory_attitude'].get('jurisdictions', {}):
            recommendations.append("\n⚠️ 中国市场特别提示:")
            recommendations.append("   - 禁止开设NFT二级市场交易")
            recommendations.append("   - 不得进行NFT金融化炒作")
            recommendations.append("   - 建议仅提供数字藏品展示和收藏服务")
        
        elif business_type == 'ai_generated_content':
            recommendations.append("\n🤖 AI内容平台特别提示:")
            recommendations.append("   - 建立AI内容审核和过滤机制")
            recommendations.append("   - 明确版权归属和使用范围")
            recommendations.append("   - 提供内容溯源和真实性验证")
        
        elif business_type == 'defi_protocol':
            recommendations.append("\n⚠️ DeFi协议特别提示:")
            recommendations.append("   - 高度监管风险,建议获取法律合规意见")
            recommendations.append("   - 智能合约必须经过安全审计")
            recommendations.append("   - 强化AML/KYC措施")
        
        return recommendations


# 导入datetime
from datetime import datetime


# 使用示例
if __name__ == "__main__":
    skill = EmergingBusinessRiskSkill()
    
    test_case = {
        'business_description': 'We provide an AI-powered platform for generating digital artwork and selling them as NFT collectibles on our marketplace',
        'business_category': 'Digital Services',
        'operating_regions': ['United States', 'Singapore', 'China'],
        'product_service_details': {
            'type': 'AI Art Generation + NFT Marketplace',
            'features': ['AI art generation', 'NFT minting', 'marketplace trading', 'royalty system']
        }
    }
    
    result = skill.execute(test_case)
    print(json.dumps(result, indent=2, ensure_ascii=False))
