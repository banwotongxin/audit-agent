"""
混合决策引擎 - 结合规则和LLM的智能决策系统

提供规则和LLM的混合决策能力，支持不同重要性字段的权重调整。
"""

from typing import Dict, Any, Literal
from enum import Enum
import re


class DecisionSource(Enum):
    """决策来源枚举"""
    RULE = "rule"           # 纯规则决策
    LLM = "llm"             # 纯LLM决策
    HYBRID = "hybrid"       # 混合决策


class HybridDecisionEngine:
    """
    混合决策引擎 - 结合规则和LLM
    
    根据字段重要性和验证结果，智能选择规则验证或LLM推理，
    或两者结合做出最终决策。
    """
    
    def __init__(
        self,
        rule_weight: float = 0.6,
        llm_weight: float = 0.4,
        confidence_threshold: float = 0.85
    ):
        """
        初始化混合决策引擎
        
        Args:
            rule_weight: 规则决策权重（0-1）
            llm_weight: LLM决策权重（0-1）
            confidence_threshold: 置信度阈值
        """
        if not 0 <= rule_weight <= 1 or not 0 <= llm_weight <= 1:
            raise ValueError("权重必须在0-1之间")
        
        self.rule_weight = rule_weight
        self.llm_weight = llm_weight
        self.confidence_threshold = confidence_threshold
    
    def decide(
        self,
        rule_result: Dict[str, Any],
        llm_judgment: str,
        field_importance: str = "medium"
    ) -> Dict[str, Any]:
        """
        混合决策
        
        Args:
            rule_result: 规则验证结果
            llm_judgment: LLM判断结果
            field_importance: 字段重要性 (high/medium/low)
        
        Returns:
            最终决策结果，包含：
            - valid: 是否通过
            - confidence: 置信度
            - source: 决策来源
            - reasoning: 决策理由
        """
        # 根据字段重要性调整权重
        rule_weight, llm_weight = self._adjust_weights(field_importance)
        
        # 解析LLM判断
        llm_confidence = self._parse_llm_confidence(llm_judgment)
        llm_valid = self._parse_llm_validity(llm_judgment)
        
        # 规则结果
        rule_valid = rule_result.get('valid', False)
        rule_confidence = rule_result.get('confidence', 0.95)
        
        # 混合决策逻辑
        if rule_valid and llm_valid:
            # 两者都通过
            final_valid = True
            final_confidence = (
                rule_confidence * rule_weight + 
                llm_confidence * llm_weight
            )
            source = DecisionSource.HYBRID
        
        elif not rule_valid and not llm_valid:
            # 两者都不通过
            final_valid = False
            final_confidence = (
                rule_confidence * rule_weight + 
                llm_confidence * llm_weight
            )
            source = DecisionSource.HYBRID
        
        else:
            # 结果不一致，根据权重决定
            final_valid = (
                rule_valid * rule_weight + 
                llm_valid * llm_weight
            ) > 0.5
            
            final_confidence = abs(
                rule_confidence * rule_weight - 
                llm_confidence * llm_weight
            )
            source = DecisionSource.HYBRID
        
        # 生成决策理由
        reasoning = self._generate_reasoning(
            rule_valid, 
            llm_valid, 
            final_valid, 
            source,
            rule_weight,
            llm_weight
        )
        
        return {
            'valid': final_valid,
            'confidence': final_confidence,
            'source': source.value,
            'rule_result': rule_result,
            'llm_judgment': llm_judgment,
            'reasoning': reasoning,
            'weights': {
                'rule': rule_weight,
                'llm': llm_weight
            }
        }
    
    def _adjust_weights(
        self, 
        field_importance: str
    ) -> tuple[float, float]:
        """
        根据字段重要性调整权重
        
        高重要性字段更依赖规则（确定性高）
        低重要性字段可以更多依赖LLM（灵活性高）
        
        Args:
            field_importance: 字段重要性
        
        Returns:
            (规则权重, LLM权重)
        """
        if field_importance == "high":
            return 0.8, 0.2
        elif field_importance == "low":
            return 0.4, 0.6
        else:  # medium
            return self.rule_weight, self.llm_weight
    
    def _parse_llm_confidence(self, llm_judgment: str) -> float:
        """
        从LLM输出解析置信度
        
        Args:
            llm_judgment: LLM判断文本
        
        Returns:
            置信度（0-1）
        """
        # 关键词匹配
        if any(keyword in llm_judgment for keyword in ["非常确定", "高度可信", "确信无疑"]):
            return 0.95
        elif any(keyword in llm_judgment for keyword in ["比较确定", "中等可信", "较为肯定"]):
            return 0.80
        elif any(keyword in llm_judgment for keyword in ["不太确定", "低可信", "存疑"]):
            return 0.60
        
        # 尝试提取数字置信度
        confidence_match = re.search(r'置信度[：:]\s*(\d+(?:\.\d+)?)', llm_judgment)
        if confidence_match:
            confidence = float(confidence_match.group(1))
            if confidence <= 1.0:
                return confidence
            elif confidence <= 100:
                return confidence / 100
        
        # 默认中等置信度
        return 0.75
    
    def _parse_llm_validity(self, llm_judgment: str) -> bool:
        """
        从LLM输出解析是否通过
        
        Args:
            llm_judgment: LLM判断文本
        
        Returns:
            是否通过
        """
        # 检查关键词
        if "通过" in llm_judgment and "不通过" not in llm_judgment:
            return True
        elif "不通过" in llm_judgment:
            return False
        elif "需补充材料" in llm_judgment or "需要补充" in llm_judgment:
            return False  # 需补充材料视为未通过
        
        # 尝试提取明确结论
        if re.search(r'结论[：:]\s*通过', llm_judgment):
            return True
        elif re.search(r'结论[：:]\s*(不通过|未通过)', llm_judgment):
            return False
        
        # 默认未通过（保守策略）
        return False
    
    def _generate_reasoning(
        self,
        rule_valid: bool,
        llm_valid: bool,
        final_valid: bool,
        source: DecisionSource,
        rule_weight: float,
        llm_weight: float
    ) -> str:
        """
        生成决策理由
        
        Args:
            rule_valid: 规则验证结果
            llm_valid: LLM判断结果
            final_valid: 最终决策
            source: 决策来源
            rule_weight: 规则权重
            llm_weight: LLM权重
        
        Returns:
            决策理由文本
        """
        parts = []
        
        # 结果一致性
        if rule_valid == llm_valid:
            parts.append(f"规则验证和LLM判断一致，均为{'通过' if rule_valid else '未通过'}")
        else:
            parts.append(f"规则验证{'通过' if rule_valid else '未通过'}")
            parts.append(f"LLM判断{'通过' if llm_valid else '未通过'}")
            parts.append(f"根据权重（规则{rule_weight:.0%}、LLM{llm_weight:.0%}）综合决策")
        
        # 最终结论
        if final_valid:
            parts.append(f"最终结论：通过")
        else:
            parts.append(f"最终结论：不通过")
        
        # 决策来源
        if source == DecisionSource.HYBRID:
            parts.append(f"决策类型：混合决策")
        else:
            parts.append(f"决策类型：{'规则' if source == DecisionSource.RULE else 'LLM'}决策")
        
        return "；".join(parts)
    
    def make_decision_with_fallback(
        self,
        rule_result: Dict[str, Any],
        llm_judgment: str = None,
        field_importance: str = "medium"
    ) -> Dict[str, Any]:
        """
        带回退机制的决策
        
        如果LLM判断不可用，回退到纯规则决策
        
        Args:
            rule_result: 规则验证结果
            llm_judgment: LLM判断结果（可选）
            field_importance: 字段重要性
        
        Returns:
            决策结果
        """
        # 如果没有LLM判断，回退到纯规则决策
        if not llm_judgment:
            return {
                'valid': rule_result.get('valid', False),
                'confidence': rule_result.get('confidence', 0.95),
                'source': DecisionSource.RULE.value,
                'rule_result': rule_result,
                'llm_judgment': None,
                'reasoning': f"规则验证{'通过' if rule_result.get('valid') else '未通过'}，无LLM判断，使用纯规则决策"
            }
        
        # 正常混合决策
        return self.decide(rule_result, llm_judgment, field_importance)
