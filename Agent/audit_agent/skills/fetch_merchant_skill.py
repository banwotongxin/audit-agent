"""
获取商户审核信息技能
"""

from typing import Any, Optional
from .base_skill import BaseSkill, SkillResult, SkillStatus

# 使用 TYPE_CHECKING 避免循环导入
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..mcp_client import MerchantMCPClient


class FetchMerchantSkill(BaseSkill):
    """获取商户审核信息技能"""
    
    def __init__(self, mcp_client: Optional["MerchantMCPClient"] = None):
        """
        初始化技能
        
        Args:
            mcp_client: MCP客户端实例
        """
        super().__init__(
            name="fetch_merchant_info",
            description="通过MCP协议获取商户审核信息"
        )
        self.mcp_client = mcp_client
    
    def execute(self, merchant_id: str, *args, **kwargs) -> SkillResult:
        """
        执行获取商户信息
        
        Args:
            merchant_id: 商户ID
            **kwargs: 其他参数
            
        Returns:
            商户审核信息
        """
        try:
            if self.mcp_client:
                # 通过MCP客户端获取商户信息
                merchant_info = self.mcp_client.get_merchant_audit_info(merchant_id)
                
                return SkillResult(
                    status=SkillStatus.SUCCESS,
                    data=merchant_info,
                    message=f"成功获取商户 {merchant_id} 的审核信息"
                )
            else:
                # Mock数据（用于测试）
                mock_data = self._get_mock_data(merchant_id)
                
                return SkillResult(
                    status=SkillStatus.SUCCESS,
                    data=mock_data,
                    message=f"成功获取商户 {merchant_id} 的审核信息(Mock)"
                )
        except Exception as e:
            return SkillResult(
                status=SkillStatus.FAILED,
                data=None,
                message=f"获取商户信息失败",
                error=str(e)
            )
    
    def _get_mock_data(self, merchant_id: str) -> dict[str, Any]:
        """获取Mock数据（用于测试）"""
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
    
    def validate_params(self, merchant_id: str, *args, **kwargs) -> bool:
        """验证参数"""
        return merchant_id is not None and len(merchant_id) > 0
