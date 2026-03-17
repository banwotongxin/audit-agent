"""
知识库管理器 - 管理审核规则
"""

import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path


class KnowledgeBaseManager:
    """知识库管理器"""
    
    def __init__(self, rules_file: str = None):
        """
        初始化知识库管理器
        
        Args:
            rules_file: 规则文件路径
        """
        self.rules: Dict[str, Dict[str, Any]] = {}  # {field_name: rule}
        self.rules_by_id: Dict[str, Dict[str, Any]] = {}  # {rule_id: rule}
        
        if rules_file:
            self.load_rules(rules_file)
    
    def load_rules(self, filepath: str):
        """
        从文件加载规则
        
        Args:
            filepath: 规则文件路径
        """
        if not os.path.exists(filepath):
            # 如果文件不存在，尝试从默认路径加载
            default_path = Path(__file__).parent / "audit_rules.json"
            if default_path.exists():
                filepath = str(default_path)
            else:
                print(f"警告: 规则文件不存在: {filepath}")
                return
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            rules = data.get('rules', [])
            
            for rule in rules:
                field_name = rule.get('field_name')
                rule_id = rule.get('rule_id')
                
                if field_name:
                    self.rules[field_name] = rule
                if rule_id:
                    self.rules_by_id[rule_id] = rule
            
            print(f"成功加载 {len(rules)} 条审核规则")
        except Exception as e:
            print(f"加载规则文件失败: {e}")
    
    def query_rule(self, field_name: str) -> Optional[Dict[str, Any]]:
        """
        查询字段的审核规则
        
        Args:
            field_name: 字段名称
            
        Returns:
            审核规则字典，如果不存在返回None
        """
        return self.rules.get(field_name)
    
    def query_rule_by_id(self, rule_id: str) -> Optional[Dict[str, Any]]:
        """
        通过规则ID查询规则
        
        Args:
            rule_id: 规则ID
            
        Returns:
            审核规则字典
        """
        return self.rules_by_id.get(rule_id)
    
    def add_rule(self, rule: Dict[str, Any]) -> bool:
        """
        添加新规则
        
        Args:
            rule: 规则字典
            
        Returns:
            是否添加成功
        """
        try:
            field_name = rule.get('field_name')
            rule_id = rule.get('rule_id')
            
            if field_name:
                self.rules[field_name] = rule
            if rule_id:
                self.rules_by_id[rule_id] = rule
            
            return True
        except Exception as e:
            print(f"添加规则失败: {e}")
            return False
    
    def update_rule(self, rule_id: str, rule: Dict[str, Any]) -> bool:
        """
        更新规则
        
        Args:
            rule_id: 规则ID
            rule: 新的规则字典
            
        Returns:
            是否更新成功
        """
        if rule_id not in self.rules_by_id:
            return False
        
        old_rule = self.rules_by_id[rule_id]
        old_field_name = old_rule.get('field_name')
        
        # 删除旧的字段映射
        if old_field_name and old_field_name in self.rules:
            del self.rules[old_field_name]
        
        # 更新规则
        new_field_name = rule.get('field_name')
        if new_field_name:
            self.rules[new_field_name] = rule
        self.rules_by_id[rule_id] = rule
        
        return True
    
    def delete_rule(self, rule_id: str) -> bool:
        """
        删除规则
        
        Args:
            rule_id: 规则ID
            
        Returns:
            是否删除成功
        """
        if rule_id not in self.rules_by_id:
            return False
        
        rule = self.rules_by_id[rule_id]
        field_name = rule.get('field_name')
        
        # 删除映射
        if field_name and field_name in self.rules:
            del self.rules[field_name]
        del self.rules_by_id[rule_id]
        
        return True
    
    def get_all_rules(self) -> List[Dict[str, Any]]:
        """
        获取所有规则
        
        Returns:
            规则列表
        """
        return list(self.rules_by_id.values())
    
    def get_rules_by_type(self, rule_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取规则
        
        Args:
            rule_type: 规则类型 (field/business/risk)
            
        Returns:
            规则列表
        """
        return [
            rule for rule in self.rules_by_id.values()
            if rule.get('rule_type') == rule_type
        ]
    
    def save_rules(self, filepath: str):
        """
        保存规则到文件
        
        Args:
            filepath: 文件路径
        """
        data = {
            "rules": list(self.rules_by_id.values())
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def search_rules(self, keyword: str) -> List[Dict[str, Any]]:
        """
        搜索规则
        
        Args:
            keyword: 关键词
            
        Returns:
            匹配的规则列表
        """
        keyword_lower = keyword.lower()
        results = []
        
        for rule in self.rules_by_id.values():
            # 搜索字段名
            if keyword_lower in rule.get('field_name', '').lower():
                results.append(rule)
                continue
            
            # 搜索描述
            if keyword_lower in rule.get('description', '').lower():
                results.append(rule)
                continue
            
            # 搜索错误消息
            if keyword_lower in rule.get('error_message', '').lower():
                results.append(rule)
                continue
        
        return results
    
    def __len__(self) -> int:
        """规则数量"""
        return len(self.rules_by_id)
    
    def __repr__(self) -> str:
        return f"KnowledgeBaseManager({len(self.rules_by_id)} rules)"
