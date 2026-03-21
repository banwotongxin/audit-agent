"""
获取商户审核信息工具 - LangChain Tool
"""

from mcp_client.merchant_mcp import MerchantMCPClient


from typing import Dict, Any, Optional
from langchain.tools import Tool
from ..mcp_client import MerchantMCPClient


def fetch_merchant_func(merchant_id: str, 
                        mcp_client: Optional[MerchantMCPClient] = None) -> Dict[str, Any]:
    """
    获取商户审核信息
    
    Args:
        merchant_id: 商户ID
        mcp_client: MCP客户端实例（可选）
        
    Returns:
        商户审核信息字典
    """
    # 如果有MCP客户端，使用真实数据
    if mcp_client and mcp_client.connected:
        return mcp_client.get_merchant_audit_info(merchant_id)
    
    # 否则返回Mock数据
    return {
        "merchant_id": merchant_id,
        "audit_fields": [
            "营业执照号",
            "法人姓名",
            "经营范围",
            "注册地址",
            "联系电话"
        ],
        "audit_data": {
            "营业执照号": "91110000MA001234XX",
            "法人姓名": "张三",
            "经营范围": ["餐饮服务", "食品销售", "烟草制品零售"],
            "注册地址": "北京市朝阳区XX街道XX号",
            "联系电话": "13800138000"
        },
        "metadata": {
            "submit_time": "2024-01-15 10:30:00",
            "merchant_type": "企业",
            "business_category": "餐饮"
        }
    }


# 创建全局MCP客户端
_mcp_client: Optional[MerchantMCPClient] = None


def set_mcp_client(client: Optional[MerchantMCPClient]):
    """设置全局MCP客户端"""
    global _mcp_client
    _mcp_client: MerchantMCPClient | None = client


def _fetch_merchant_wrapper(merchant_id: str) -> Dict[str, Any]:
    """包装函数，使用全局MCP客户端"""
    return fetch_merchant_func(merchant_id, _mcp_client)


# 创建LangChain Tool
fetch_merchant_tool = Tool(
    name="fetch_merchant_info",
    description="通过MCP协议获取商户审核信息",
    func=_fetch_merchant_wrapper
)
