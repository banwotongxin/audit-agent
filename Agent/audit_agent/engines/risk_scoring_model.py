"""
多维度风险评分模型

实现基于4大风险维度的综合评分体系:
- 合规风险 (Compliance Risk) - 权重35%
- 运营风险 (Operational Risk) - 权重25%  
- 声誉风险 (Reputation Risk) - 权重20%
- 交易风险 (Transaction Risk) - 权重20%
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from enum import Enum


class RiskLevel(Enum):
    """风险等级"""
    VERY_LOW = "very_low"      # 0-0.2
    LOW = "low"                 # 0.2-0.4
    MEDIUM = "medium"           # 0.4-0.6
    HIGH = "high"               # 0.6-0.8
    CRITICAL = "critical"       # 0.8-1.0


@dataclass
class RiskDimension:
    """风险维度"""
    name: str
    score: float
    weight: float
    factors: Dict[str, Any]


class RiskScoringModel:
    """多维度风险评分模型"""
    
    def __init__(self):
        """初始化风险评分模型"""
        # 定义风险维度和权重
        self.risk_dimensions_config = {
            'compliance_risk': {
                'weight': 0.35,
                'factors': [
                    'sanctions_check',
                    'pep_check', 
                    'aml_compliance',
                    'industry_code'
                ],
                'display_name': '合规风险'
            },
            'operational_risk': {
                'weight': 0.25,
                'factors': [
                    'years_in_business',
                    'registered_capital',
                    'operating_regions',
                    'country_of_registration'
                ],
                'display_name': '运营风险'
            },
            'reputation_risk': {
                'weight': 0.20,
                'factors': [
                    'business_description',
                    'industry_code',
                    'country_of_registration'
                ],
                'display_name': '声誉风险'
            },
            'transaction_risk': {
                'weight': 0.20,
                'factors': [
                    'business_category',
                    'industry_code',
                    'operating_regions'
                ],
                'display_name': '交易风险'
            }
        }
    
    def calculate_risk_score(self, merchant_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        计算综合风险评分
        
        Args:
            merchant_data: 商户数据,包含各风险因子
            
        Returns:
            风险评分报告,包含:
            - total_score: 综合评分(0-1)
            - risk_level: 风险等级
            - dimension_scores: 各维度得分
            - risk_factors: 风险因子分析
            - recommendations: 改进建议
        """
        dimension_scores = {}
        audit_data = merchant_data.get('audit_data', {})
        
        # 计算各维度得分
        for dimension_name, config in self.risk_dimensions_config.items():
            score = self._calculate_dimension_score(
                dimension_name,
                config['factors'],
                audit_data
            )
            
            dimension_scores[dimension_name] = {
                'score': round(score, 3),
                'weight': config['weight'],
                'weighted_score': round(score * config['weight'], 3),
                'display_name': config['display_name']
            }
        
        # 计算总分
        total_score = sum(d['weighted_score'] for d in dimension_scores.values())
        
        # 判定风险等级
        risk_level = self._determine_risk_level(total_score)
        
        # 识别主要风险因子
        risk_factors = self._identify_risk_factors(dimension_scores, audit_data)
        
        # 生成建议
        recommendations = self._generate_recommendations(risk_factors)
        
        return {
            'total_score': round(total_score, 3),
            'risk_level': risk_level.value,
            'risk_level_display': self._get_risk_level_display(risk_level),
            'dimension_scores': dimension_scores,
            'risk_factors': risk_factors,
            'recommendations': recommendations,
            'timestamp': self._get_timestamp()
        }
    
    def _calculate_dimension_score(self,
                                   dimension_name: str,
                                   factors: List[str],
                                   audit_data: Dict) -> float:
        """
        计算维度得分
        
        Args:
            dimension_name: 维度名称
            factors: 风险因子列表
            audit_data: 审核数据
            
        Returns:
            维度得分(0-1)
        """
        factor_scores = []
        
        for factor in factors:
            factor_value = audit_data.get(factor)
            
            if factor_value is None:
                continue
            
            score = self._evaluate_factor(factor, factor_value, dimension_name)
            factor_scores.append(score)
        
        if not factor_scores:
            return 0.1  # 默认低风险
        
        # 返回平均分
        return sum(factor_scores) / len(factor_scores)
    
    def _evaluate_factor(self, factor_name: str, factor_value: Any, dimension: str) -> float:
        """
        评估单个风险因子
        
        Args:
            factor_name: 因子名称
            factor_value: 因子值
            dimension: 所属维度
            
        Returns:
            风险得分(0-1,越高越危险)
        """
        # 合规风险因子
        if factor_name == 'sanctions_check':
            return {
                'clear': 0.0,
                'pending': 0.5,
                'flagged': 1.0
            }.get(factor_value, 0.0)
        
        elif factor_name == 'pep_check':
            return {
                'clear': 0.0,
                'pending': 0.5,
                'identified': 1.0
            }.get(factor_value, 0.0)
        
        elif factor_name == 'aml_compliance':
            return {
                'compliant': 0.0,
                'pending': 0.5,
                'non-compliant': 1.0
            }.get(factor_value, 0.0)
        
        # 运营风险因子
        elif factor_name == 'years_in_business':
            # 根据成立年限计算
            if isinstance(factor_value, (int, float)):
                if factor_value >= 5:
                    return 0.0
                elif factor_value >= 2:
                    return 0.2
                elif factor_value >= 1:
                    return 0.5
                else:
                    return 0.8
        
        elif factor_name == 'registered_capital':
            # 根据注册资本计算
            if isinstance(factor_value, (int, float)):
                if factor_value >= 100000:
                    return 0.0
                elif factor_value >= 50000:
                    return 0.2
                elif factor_value >= 10000:
                    return 0.4
                else:
                    return 0.6
        
        # 地理风险
        elif factor_name == 'country_of_registration':
            high_risk_countries = [
                'Afghanistan', 'Myanmar', 'Iraq', 'Libya', 'Somalia',
                'Sudan', 'Yemen', 'Venezuela', 'North Korea', 'Iran',
                'Syria', 'Cuba'
            ]
            offshore_jurisdictions = [
                'Cayman Islands', 'British Virgin Islands', 'Bermuda',
                'Panama', 'Seychelles', 'Mauritius'
            ]
            
            if factor_value in high_risk_countries:
                return 1.0
            elif factor_value in offshore_jurisdictions:
                return 0.5
            else:
                return 0.1
        
        # 经营地区风险
        elif factor_name == 'operating_regions':
            if isinstance(factor_value, list):
                sanctioned_countries = [
                    'North Korea', 'Iran', 'Syria', 'Cuba', 'Crimea'
                ]
                high_risk_countries = [
                    'Afghanistan', 'Myanmar', 'Iraq', 'Libya', 'Somalia'
                ]
                
                for country in factor_value:
                    if country in sanctioned_countries:
                        return 1.0
                    elif country in high_risk_countries:
                        return 0.7
                
                return 0.1
        
        # 行业风险
        elif factor_name == 'industry_code':
            high_risk_codes = ['7389', '7381', '6022', '6211']
            restricted_codes = ['7382', '7397']
            
            if str(factor_value) in high_risk_codes:
                return 0.7
            elif str(factor_value) in restricted_codes:
                return 0.5
            else:
                return 0.2
        
        # 业务描述风险(关键词检测)
        elif factor_name == 'business_description':
            if isinstance(factor_value, str):
                blacklist_keywords = [
                    'weapons', 'arms trading', 'drug trafficking',
                    'money laundering', 'fraud', 'terrorism'
                ]
                suspicious_keywords = [
                    'cryptocurrency exchange', 'offshore banking',
                    'high-risk investment'
                ]
                
                text = factor_value.lower()
                for keyword in blacklist_keywords:
                    if keyword in text:
                        return 1.0
                
                for keyword in suspicious_keywords:
                    if keyword in text:
                        return 0.6
                
                return 0.1
        
        # 业务类别风险
        elif factor_name == 'business_category':
            high_risk_categories = [
                'Cryptocurrency', 'Gambling', 'Adult Entertainment',
                'Weapons', 'Pharmaceuticals'
            ]
            
            if factor_value in high_risk_categories:
                return 0.8
            else:
                return 0.2
        
        # 默认返回低风险
        return 0.2
    
    def _determine_risk_level(self, score: float) -> RiskLevel:
        """判定风险等级"""
        if score < 0.2:
            return RiskLevel.VERY_LOW
        elif score < 0.4:
            return RiskLevel.LOW
        elif score < 0.6:
            return RiskLevel.MEDIUM
        elif score < 0.8:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _get_risk_level_display(self, risk_level: RiskLevel) -> str:
        """获取风险等级显示名称"""
        display_names = {
            RiskLevel.VERY_LOW: "极低风险",
            RiskLevel.LOW: "低风险",
            RiskLevel.MEDIUM: "中风险",
            RiskLevel.HIGH: "高风险",
            RiskLevel.CRITICAL: "极高风险"
        }
        return display_names.get(risk_level, "未知")
    
    def _identify_risk_factors(self, 
                               dimension_scores: Dict,
                               audit_data: Dict) -> List[Dict]:
        """识别主要风险因子"""
        risk_factors = []
        
        # 找出得分较高的维度
        for dim_name, dim_data in dimension_scores.items():
            if dim_data['score'] > 0.4:
                risk_factors.append({
                    'type': 'dimension',
                    'name': dim_name,
                    'display_name': dim_data['display_name'],
                    'score': dim_data['score'],
                    'severity': 'high' if dim_data['score'] > 0.7 else 'medium'
                })
        
        # 特殊风险检查
        audit_data_dict = audit_data if isinstance(audit_data, dict) else {}
        
        # 制裁国家检查
        operating_regions = audit_data_dict.get('operating_regions', [])
        if isinstance(operating_regions, list):
            sanctioned = ['North Korea', 'Iran', 'Syria', 'Cuba']
            found = [c for c in operating_regions if c in sanctioned]
            if found:
                risk_factors.append({
                    'type': 'sanctions',
                    'name': 'sanctioned_regions',
                    'display_name': '制裁地区',
                    'severity': 'critical',
                    'details': found
                })
        
        return risk_factors
    
    def _generate_recommendations(self, risk_factors: List[Dict]) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        for factor in risk_factors:
            if factor['name'] == 'compliance_risk':
                recommendations.append("🔍 建议加强合规审查,确保满足监管要求")
            elif factor['name'] == 'operational_risk':
                recommendations.append("📊 建议审查运营状况,提升业务稳定性")
            elif factor['name'] == 'reputation_risk':
                recommendations.append("🔎 建议进行背景调查,降低声誉风险")
            elif factor['name'] == 'transaction_risk':
                recommendations.append("💰 建议设置交易限额,监控异常行为")
            elif factor['type'] == 'sanctions':
                recommendations.append(f"⚠️ 经营地区包含制裁国家,建议立即处理")
        
        if not recommendations:
            recommendations.append("✅ 风险水平较低,维持常规审核即可")
        
        return recommendations
    
    def _get_timestamp(self) -> str:
        """获取时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()


# 使用示例
if __name__ == "__main__":
    model = RiskScoringModel()
    
    # 测试数据
    test_merchant = {
        'audit_data': {
            'sanctions_check': 'clear',
            'pep_check': 'clear',
            'aml_compliance': 'compliant',
            'years_in_business': 3,
            'registered_capital': 50000,
            'country_of_registration': 'USA',
            'operating_regions': ['USA', 'Canada', 'UK'],
            'industry_code': '7389',
            'business_description': 'Software development and IT services'
        }
    }
    
    result = model.calculate_risk_score(test_merchant)
    print(f"风险评分: {result['total_score']}")
    print(f"风险等级: {result['risk_level_display']}")
    print(f"\n各维度得分:")
    for dim_name, dim_data in result['dimension_scores'].items():
        print(f"  {dim_data['display_name']}: {dim_data['score']:.2f} (权重{dim_data['weight']:.0%})")
    
    print(f"\n改进建议:")
    for rec in result['recommendations']:
        print(f"  {rec}")
