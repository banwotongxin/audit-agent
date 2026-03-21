"""
获取国际商户审核信息工具 - 支持本地文件和MCP协议

提供从本地文件或MCP协议获取商户信息的能力。
"""

from typing import Dict, Any, Optional
from langchain.tools import Tool
from ..mcp_client import MerchantMCPClient
from .local_data_loader import LocalDataLoader


def fetch_international_merchant_func(
    merchant_id: str,
    mcp_client: Optional[MerchantMCPClient] = None,
    use_local: bool = True,
    local_loader: Optional[LocalDataLoader] = None
) -> Dict[str, Any]:
    """
    获取国际商户审核信息
    
    Args:
        merchant_id: 商户ID
        mcp_client: MCP客户端实例（可选）
        use_local: 是否使用本地数据（默认True）
        local_loader: 本地数据加载器（可选）
        
    Returns:
        商户审核信息字典
    """
    # 优先使用本地数据
    if use_local:
        loader = local_loader or LocalDataLoader()
        merchant_data = loader.get_merchant_by_id(merchant_id)
        
        if merchant_data:
            print(f"从本地文件加载商户数据: {merchant_id}")
            return merchant_data
        else:
            print(f"本地未找到商户: {merchant_id}，尝试MCP协议")
    
    # 如果有MCP客户端，使用真实数据
    if mcp_client and mcp_client.connected:
        return mcp_client.get_merchant_audit_info(merchant_id)
    
    # 如果既没有本地数据也没有MCP客户端，返回Mock数据
    print(f"使用Mock数据: {merchant_id}")
    return {
        "merchant_id": merchant_id,
        "audit_fields": [
            "company_registration_number",
            "legal_entity_name",
            "company_type",
            "country_of_registration",
            "tax_id",
            "business_category",
            "business_description",
            "registered_address",
            "contact_phone",
            "email",
            "director_name",
            "shareholders",
            "registered_capital",
            "date_of_establishment",
            "business_license_valid",
            "operating_regions"
        ],
        "audit_data": {
            "company_registration_number": f"MOCK{merchant_id}",
            "legal_entity_name": f"Mock Company {merchant_id}",
            "company_type": "LLC",
            "country_of_registration": "United States",
            "tax_id": "US123456789",
            "business_category": "Technology",
            "business_description": "Mock company for testing purposes. This is a placeholder description for demonstration.",
            "registered_address": "123 Mock Street, Suite 100, New York, NY 10001, United States",
            "contact_phone": "+12125551234",
            "email": f"contact@{merchant_id.lower()}.com",
            "director_name": "John Doe",
            "shareholders": [
                {
                    "name": "John Doe",
                    "ownership_percentage": 100,
                    "country": "United States"
                }
            ],
            "registered_capital": 100000,
            "date_of_establishment": "2020-01-01",
            "business_license_valid": True,
            "operating_regions": ["United States"]
        },
        "metadata": {
            "submit_time": "2024-01-15 10:30:00",
            "merchant_type": "SME",
            "business_category": "Technology",
            "region": "North America",
            "verification_level": "Standard",
            "risk_level": "Low"
        }
    }


# 创建全局实例
_mcp_client: Optional[MerchantMCPClient] = None
_local_loader: Optional[LocalDataLoader] = None
_use_local: bool = True


def set_mcp_client(client: Optional[MerchantMCPClient]):
    """设置全局MCP客户端"""
    global _mcp_client
    _mcp_client = client


def set_local_loader(loader: Optional[LocalDataLoader]):
    """设置全局本地数据加载器"""
    global _local_loader
    _local_loader = loader


def set_use_local(use_local: bool):
    """设置是否使用本地数据"""
    global _use_local
    _use_local = use_local


def _fetch_international_merchant_wrapper(merchant_id: str) -> Dict[str, Any]:
    """包装函数，使用全局配置"""
    return fetch_international_merchant_func(
        merchant_id=merchant_id,
        mcp_client=_mcp_client,
        use_local=_use_local,
        local_loader=_local_loader
    )


# 创建LangChain Tool
fetch_international_merchant_tool = Tool(
    name="fetch_international_merchant_info",
    description="从本地文件或MCP协议获取国际商户审核信息",
    func=_fetch_international_merchant_wrapper
)


# 批量获取商户信息
def fetch_multiple_merchants(
    merchant_ids: list,
    use_local: bool = True
) -> Dict[str, Dict[str, Any]]:
    """
    批量获取商户信息
    
    Args:
        merchant_ids: 商户ID列表
        use_local: 是否使用本地数据
        
    Returns:
        商户信息字典 {merchant_id: merchant_data}
    """
    loader = LocalDataLoader() if use_local else None
    results = {}
    
    for merchant_id in merchant_ids:
        results[merchant_id] = fetch_international_merchant_func(
            merchant_id=merchant_id,
            use_local=use_local,
            local_loader=loader
        )
    
    return results


# 按地区获取商户
def fetch_merchants_by_region(region: str) -> list:
    """
    按地区获取商户列表
    
    Args:
        region: 地区名称
        
    Returns:
        商户列表
    """
    loader = LocalDataLoader()
    return loader.get_merchants_by_region(region)


# 按业务类别获取商户
def fetch_merchants_by_category(category: str) -> list:
    """
    按业务类别获取商户列表
    
    Args:
        category: 业务类别
        
    Returns:
        商户列表
    """
    loader = LocalDataLoader()
    return loader.get_merchants_by_category(category)


# 使用示例
if __name__ == "__main__":
    # 示例1: 使用默认设置（本地数据）
    print("=== 示例1: 从本地文件加载商户数据 ===")
    merchant = fetch_international_merchant_func("INT_M001")
    print(f"商户名称: {merchant['audit_data']['legal_entity_name']}")
    print(f"国家: {merchant['audit_data']['country_of_registration']}")
    
    # 示例2: 批量获取商户
    print("\n=== 示例2: 批量获取商户 ===")
    merchant_ids = ["INT_M001", "INT_M002", "INT_M003"]
    merchants = fetch_multiple_merchants(merchant_ids)
    for mid, mdata in merchants.items():
        print(f"{mid}: {mdata['audit_data']['legal_entity_name']}")
    
    # 示例3: 按地区获取商户
    print("\n=== 示例3: 按地区获取商户 ===")
    eu_merchants = fetch_merchants_by_region("Europe")
    print(f"欧洲商户数量: {len(eu_merchants)}")
    for m in eu_merchants:
        print(f"  - {m['merchant_id']}: {m['audit_data']['legal_entity_name']}")
    
    # 示例4: 按业务类别获取商户
    print("\n=== 示例4: 按业务类别获取商户 ===")
    tech_merchants = fetch_merchants_by_category("Technology")
    print(f"科技类商户数量: {len(tech_merchants)}")
    for m in tech_merchants:
        print(f"  - {m['merchant_id']}: {m['audit_data']['legal_entity_name']}")
