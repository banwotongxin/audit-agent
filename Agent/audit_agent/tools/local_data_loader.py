"""
本地数据加载器 - 从本地JSON文件加载审核规则和商户信息

支持从本地文件系统加载国际商户审核数据，便于测试和演示。
"""

import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path


class LocalDataLoader:
    """
    本地数据加载器
    
    从本地JSON文件加载审核规则和商户信息
    """
    
    def __init__(self, 
                 rules_file: Optional[str] = None,
                 merchants_file: Optional[str] = None):
        """
        初始化本地数据加载器
        
        Args:
            rules_file: 审核规则文件路径
            merchants_file: 商户信息文件路径
        """
        # 默认路径
        base_path = Path(__file__).parent.parent / "knowledge_base"
        
        self.rules_file = rules_file or str(base_path / "audit_rules_international.json")
        self.merchants_file = merchants_file or str(base_path / "merchant_data_international.json")
        
        # 缓存数据
        self._rules_cache: Optional[Dict] = None
        self._merchants_cache: Optional[Dict] = None
        
        print(f"本地数据加载器初始化:")
        print(f"  - 规则文件: {self.rules_file}")
        print(f"  - 商户文件: {self.merchants_file}")
    
    def load_rules(self) -> Dict[str, Any]:
        """
        加载审核规则
        
        Returns:
            审核规则字典
        """
        if self._rules_cache:
            return self._rules_cache
        
        if not os.path.exists(self.rules_file):
            raise FileNotFoundError(f"审核规则文件不存在: {self.rules_file}")
        
        try:
            with open(self.rules_file, 'r', encoding='utf-8') as f:
                self._rules_cache = json.load(f)
            
            rules_count = len(self._rules_cache.get('rules', []))
            print(f"成功加载 {rules_count} 条审核规则")
            
            return self._rules_cache
        except Exception as e:
            raise RuntimeError(f"加载审核规则失败: {e}")
    
    def load_merchants(self) -> Dict[str, Any]:
        """
        加载商户信息
        
        Returns:
            商户信息字典
        """
        if self._merchants_cache:
            return self._merchants_cache
        
        if not os.path.exists(self.merchants_file):
            raise FileNotFoundError(f"商户信息文件不存在: {self.merchants_file}")
        
        try:
            with open(self.merchants_file, 'r', encoding='utf-8') as f:
                self._merchants_cache = json.load(f)
            
            merchants_count = len(self._merchants_cache.get('merchants', []))
            print(f"成功加载 {merchants_count} 个商户信息")
            
            return self._merchants_cache
        except Exception as e:
            raise RuntimeError(f"加载商户信息失败: {e}")
    
    def get_merchant_by_id(self, merchant_id: str) -> Optional[Dict[str, Any]]:
        """
        根据商户ID获取商户信息
        
        Args:
            merchant_id: 商户ID
            
        Returns:
            商户信息字典，如果不存在返回None
        """
        merchants_data = self.load_merchants()
        merchants = merchants_data.get('merchants', [])
        
        for merchant in merchants:
            if merchant.get('merchant_id') == merchant_id:
                return merchant
        
        return None
    
    def get_all_merchant_ids(self) -> List[str]:
        """
        获取所有商户ID列表
        
        Returns:
            商户ID列表
        """
        merchants_data = self.load_merchants()
        merchants = merchants_data.get('merchants', [])
        
        return [m.get('merchant_id') for m in merchants if m.get('merchant_id')]
    
    def get_merchants_by_region(self, region: str) -> List[Dict[str, Any]]:
        """
        根据地区获取商户列表
        
        Args:
            region: 地区名称
            
        Returns:
            商户列表
        """
        merchants_data = self.load_merchants()
        merchants = merchants_data.get('merchants', [])
        
        return [
            m for m in merchants 
            if m.get('metadata', {}).get('region') == region
        ]
    
    def get_merchants_by_category(self, category: str) -> List[Dict[str, Any]]:
        """
        根据业务类别获取商户列表
        
        Args:
            category: 业务类别
            
        Returns:
            商户列表
        """
        merchants_data = self.load_merchants()
        merchants = merchants_data.get('merchants', [])
        
        return [
            m for m in merchants 
            if m.get('metadata', {}).get('business_category') == category
        ]
    
    def add_merchant(self, merchant_data: Dict[str, Any]) -> bool:
        """
        添加新商户信息
        
        Args:
            merchant_data: 商户数据
            
        Returns:
            是否添加成功
        """
        try:
            merchants_data = self.load_merchants()
            merchants = merchants_data.get('merchants', [])
            
            # 检查是否已存在
            merchant_id = merchant_data.get('merchant_id')
            if any(m.get('merchant_id') == merchant_id for m in merchants):
                print(f"商户ID已存在: {merchant_id}")
                return False
            
            # 添加商户
            merchants.append(merchant_data)
            merchants_data['merchants'] = merchants
            
            # 保存到文件
            with open(self.merchants_file, 'w', encoding='utf-8') as f:
                json.dump(merchants_data, f, ensure_ascii=False, indent=2)
            
            # 清除缓存
            self._merchants_cache = None
            
            print(f"成功添加商户: {merchant_id}")
            return True
        except Exception as e:
            print(f"添加商户失败: {e}")
            return False
    
    def update_merchant(self, merchant_id: str, updates: Dict[str, Any]) -> bool:
        """
        更新商户信息
        
        Args:
            merchant_id: 商户ID
            updates: 更新数据
            
        Returns:
            是否更新成功
        """
        try:
            merchants_data = self.load_merchants()
            merchants = merchants_data.get('merchants', [])
            
            # 查找商户
            for i, merchant in enumerate(merchants):
                if merchant.get('merchant_id') == merchant_id:
                    # 更新数据
                    merchants[i].update(updates)
                    merchants_data['merchants'] = merchants
                    
                    # 保存到文件
                    with open(self.merchants_file, 'w', encoding='utf-8') as f:
                        json.dump(merchants_data, f, ensure_ascii=False, indent=2)
                    
                    # 清除缓存
                    self._merchants_cache = None
                    
                    print(f"成功更新商户: {merchant_id}")
                    return True
            
            print(f"商户不存在: {merchant_id}")
            return False
        except Exception as e:
            print(f"更新商户失败: {e}")
            return False
    
    def delete_merchant(self, merchant_id: str) -> bool:
        """
        删除商户信息
        
        Args:
            merchant_id: 商户ID
            
        Returns:
            是否删除成功
        """
        try:
            merchants_data = self.load_merchants()
            merchants = merchants_data.get('merchants', [])
            
            # 查找并删除商户
            original_count = len(merchants)
            merchants = [m for m in merchants if m.get('merchant_id') != merchant_id]
            
            if len(merchants) == original_count:
                print(f"商户不存在: {merchant_id}")
                return False
            
            merchants_data['merchants'] = merchants
            
            # 保存到文件
            with open(self.merchants_file, 'w', encoding='utf-8') as f:
                json.dump(merchants_data, f, ensure_ascii=False, indent=2)
            
            # 清除缓存
            self._merchants_cache = None
            
            print(f"成功删除商户: {merchant_id}")
            return True
        except Exception as e:
            print(f"删除商户失败: {e}")
            return False
    
    def get_rules_by_type(self, rule_type: str) -> List[Dict[str, Any]]:
        """
        按类型获取规则
        
        Args:
            rule_type: 规则类型 (field/business/risk)
            
        Returns:
            规则列表
        """
        rules_data = self.load_rules()
        rules = rules_data.get('rules', [])
        
        return [r for r in rules if r.get('rule_type') == rule_type]
    
    def get_rules_by_priority(self, priority: str) -> List[Dict[str, Any]]:
        """
        按优先级获取规则
        
        Args:
            priority: 优先级 (high/medium/low)
            
        Returns:
            规则列表
        """
        rules_data = self.load_rules()
        rules = rules_data.get('rules', [])
        
        return [r for r in rules if r.get('priority') == priority]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        merchants_data = self.load_merchants()
        rules_data = self.load_rules()
        
        merchants = merchants_data.get('merchants', [])
        rules = rules_data.get('rules', [])
        
        # 统计商户
        merchants_by_region = {}
        merchants_by_category = {}
        merchants_by_risk = {}
        
        for m in merchants:
            metadata = m.get('metadata', {})
            
            region = metadata.get('region', 'Unknown')
            merchants_by_region[region] = merchants_by_region.get(region, 0) + 1
            
            category = metadata.get('business_category', 'Unknown')
            merchants_by_category[category] = merchants_by_category.get(category, 0) + 1
            
            risk = metadata.get('risk_level', 'Unknown')
            merchants_by_risk[risk] = merchants_by_risk.get(risk, 0) + 1
        
        # 统计规则
        rules_by_type = {}
        rules_by_priority = {}
        
        for r in rules:
            rule_type = r.get('rule_type', 'Unknown')
            rules_by_type[rule_type] = rules_by_type.get(rule_type, 0) + 1
            
            priority = r.get('priority', 'Unknown')
            rules_by_priority[priority] = rules_by_priority.get(priority, 0) + 1
        
        return {
            'merchants': {
                'total': len(merchants),
                'by_region': merchants_by_region,
                'by_category': merchants_by_category,
                'by_risk': merchants_by_risk
            },
            'rules': {
                'total': len(rules),
                'by_type': rules_by_type,
                'by_priority': rules_by_priority
            }
        }
    
    def reload(self):
        """
        重新加载数据（清除缓存）
        """
        self._rules_cache = None
        self._merchants_cache = None
        print("数据缓存已清除，下次访问时将重新加载")


# 使用示例
if __name__ == "__main__":
    # 创建数据加载器
    loader = LocalDataLoader()
    
    # 获取统计信息
    stats = loader.get_statistics()
    
    print("\n=== 数据统计 ===")
    print(f"商户总数: {stats['merchants']['total']}")
    print(f"规则总数: {stats['rules']['total']}")
    
    print("\n商户按地区分布:")
    for region, count in stats['merchants']['by_region'].items():
        print(f"  - {region}: {count}")
    
    print("\n商户按业务类别分布:")
    for category, count in stats['merchants']['by_category'].items():
        print(f"  - {category}: {count}")
    
    print("\n规则按类型分布:")
    for rule_type, count in stats['rules']['by_type'].items():
        print(f"  - {rule_type}: {count}")
    
    print("\n规则按优先级分布:")
    for priority, count in stats['rules']['by_priority'].items():
        print(f"  - {priority}: {count}")
    
    # 获取所有商户ID
    merchant_ids = loader.get_all_merchant_ids()
    print(f"\n所有商户ID: {merchant_ids}")
    
    # 获取单个商户
    merchant = loader.get_merchant_by_id("INT_M001")
    if merchant:
        print(f"\n商户 INT_M001: {merchant['legal_entity_name']}")
