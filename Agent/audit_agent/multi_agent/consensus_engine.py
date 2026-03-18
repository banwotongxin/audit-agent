"""
共识引擎 - 处理多Agent决策的一致性

提供多种共识策略，解决多Agent决策冲突。
"""

from typing import List, Dict, Any
from enum import Enum
from collections import Counter


class ConsensusStrategy(Enum):
    """共识策略枚举"""
    MAJORITY = "majority"        # 多数投票
    UNANIMOUS = "unanimous"      # 一致通过
    WEIGHTED = "weighted"        # 加权投票
    PRIORITY = "priority"        # 优先级决策


class ConsensusEngine:
    """
    共识引擎
    
    处理多Agent决策的一致性，支持多种共识策略。
    """
    
    def __init__(self, strategy: ConsensusStrategy = ConsensusStrategy.WEIGHTED):
        """
        初始化共识引擎
        
        Args:
            strategy: 共识策略
        """
        self.strategy = strategy
        print(f"共识引擎初始化完成，策略: {strategy.value}")
    
    def reach_consensus(
        self,
        agent_decisions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        达成共识
        
        根据策略处理多个Agent的决策，返回最终决策。
        
        Args:
            agent_decisions: 各Agent的决策结果列表
            
        Returns:
            共识决策结果
        """
        if not agent_decisions:
            return {
                'consensus': '需人工审核',
                'confidence': 0.0,
                'strategy': self.strategy.value,
                'reason': '无有效决策'
            }
        
        # 根据策略选择不同的共识方法
        if self.strategy == ConsensusStrategy.MAJORITY:
            return self._majority_vote(agent_decisions)
        elif self.strategy == ConsensusStrategy.UNANIMOUS:
            return self._unanimous_vote(agent_decisions)
        elif self.strategy == ConsensusStrategy.WEIGHTED:
            return self._weighted_vote(agent_decisions)
        elif self.strategy == ConsensusStrategy.PRIORITY:
            return self._priority_decision(agent_decisions)
        else:
            return self._majority_vote(agent_decisions)
    
    def _majority_vote(self, decisions: List[Dict]) -> Dict[str, Any]:
        """
        多数投票
        
        选择得票最多的决策。
        
        Args:
            decisions: 决策列表
            
        Returns:
            投票结果
        """
        votes = [d.get('decision') for d in decisions if d.get('decision')]
        
        if not votes:
            return {
                'consensus': '需人工审核',
                'confidence': 0.0,
                'strategy': 'majority',
                'reason': '无有效投票'
            }
        
        # 统计票数
        vote_count = Counter(votes)
        winner = vote_count.most_common(1)[0]
        
        return {
            'consensus': winner[0],
            'confidence': winner[1] / len(votes),
            'strategy': 'majority',
            'vote_distribution': dict(vote_count),
            'total_votes': len(votes),
            'reason': f'多数投票获胜，得票率 {winner[1]/len(votes)*100:.1f}%'
        }
    
    def _unanimous_vote(self, decisions: List[Dict]) -> Dict[str, Any]:
        """
        一致投票
        
        只有所有Agent决策一致时才通过。
        
        Args:
            decisions: 决策列表
            
        Returns:
            投票结果
        """
        votes = [d.get('decision') for d in decisions if d.get('decision')]
        
        if not votes:
            return {
                'consensus': '需人工审核',
                'confidence': 0.0,
                'strategy': 'unanimous',
                'reason': '无有效投票'
            }
        
        # 检查是否一致
        if len(set(votes)) == 1:
            return {
                'consensus': votes[0],
                'confidence': 1.0,
                'strategy': 'unanimous',
                'unanimous': True,
                'reason': '所有Agent一致同意'
            }
        else:
            return {
                'consensus': '需人工审核',
                'confidence': 0.0,
                'strategy': 'unanimous',
                'unanimous': False,
                'conflict': True,
                'vote_distribution': dict(Counter(votes)),
                'reason': 'Agent决策不一致，需人工审核'
            }
    
    def _weighted_vote(self, decisions: List[Dict]) -> Dict[str, Any]:
        """
        加权投票
        
        根据Agent类型和权重进行投票。
        
        Args:
            decisions: 决策列表
            
        Returns:
            投票结果
        """
        # Agent权重
        weights = {
            'field_audit': 0.30,
            'business_audit': 0.25,
            'risk_audit': 0.30,
            'document_audit': 0.15
        }
        
        # 统计加权票数
        scores = {"通过": 0.0, "不通过": 0.0, "需补充材料": 0.0}
        
        for decision in decisions:
            vote = decision.get('decision', '不通过')
            audit_type = decision.get('audit_type', 'field_audit')
            weight = weights.get(audit_type, 0.25)
            
            if vote in scores:
                scores[vote] += weight
        
        # 选择得分最高的决策
        consensus = max(scores, key=scores.get)
        total_weight = sum(weights.values())
        confidence = scores[consensus] / total_weight
        
        return {
            'consensus': consensus,
            'confidence': confidence,
            'strategy': 'weighted',
            'weighted_scores': scores,
            'reason': f'加权投票获胜，得分 {confidence*100:.1f}%'
        }
    
    def _priority_decision(self, decisions: List[Dict]) -> Dict[str, Any]:
        """
        优先级决策
        
        根据Agent优先级选择决策。
        
        Args:
            decisions: 决策列表
            
        Returns:
            决策结果
        """
        # 优先级映射
        priorities = {
            'field_audit': 1,
            'business_audit': 2,
            'risk_audit': 3,
            'document_audit': 4
        }
        
        # 按优先级排序
        sorted_decisions = sorted(
            decisions,
            key=lambda d: priorities.get(d.get('audit_type', 'field_audit'), 999)
        )
        
        if not sorted_decisions:
            return {
                'consensus': '需人工审核',
                'confidence': 0.0,
                'strategy': 'priority',
                'reason': '无有效决策'
            }
        
        # 选择最高优先级的决策
        top_decision = sorted_decisions[0]
        consensus = top_decision.get('decision', '需人工审核')
        
        return {
            'consensus': consensus,
            'confidence': 0.95,
            'strategy': 'priority',
            'top_priority_agent': top_decision.get('audit_type'),
            'all_decisions': [d.get('decision') for d in sorted_decisions],
            'reason': f'基于最高优先级Agent决策: {top_decision.get("audit_type")}'
        }
    
    def evaluate_consensus_quality(
        self,
        consensus_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        评估共识质量
        
        Args:
            consensus_result: 共识结果
            
        Returns:
            质量评估
        """
        confidence = consensus_result.get('confidence', 0.0)
        
        # 质量等级
        if confidence >= 0.9:
            quality = "high"
            description = "高度一致，决策可靠"
        elif confidence >= 0.7:
            quality = "medium"
            description = "中等一致，决策较为可靠"
        elif confidence >= 0.5:
            quality = "low"
            description = "一致性较低，建议人工复核"
        else:
            quality = "very_low"
            description = "一致性很差，强烈建议人工审核"
        
        return {
            'quality': quality,
            'confidence': confidence,
            'description': description,
            'needs_human_review': quality in ['low', 'very_low']
        }
