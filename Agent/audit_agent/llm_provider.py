"""
LLM Provider抽象层 - 支持多种LLM提供者

提供统一的LLM调用接口，支持OpenAI、Anthropic等多种LLM提供者。
实现单例模式的LLM管理器，方便全局管理LLM实例。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
import os


@dataclass
class LLMConfig:
    """LLM配置"""
    model_name: str = "gpt-4-turbo-preview"
    temperature: float = 0.0
    max_tokens: int = 2000
    api_key: Optional[str] = None
    base_url: Optional[str] = None


class LLMProvider(ABC):
    """LLM提供者抽象基类"""
    
    @abstractmethod
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        调用LLM
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示（可选）
            
        Returns:
            LLM响应文本
        """
        pass
    
    @abstractmethod
    def invoke_with_structured_output(
        self, 
        prompt: str, 
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        调用LLM并返回结构化输出
        
        Args:
            prompt: 用户提示
            schema: 输出模式定义
            system_prompt: 系统提示（可选）
            
        Returns:
            结构化输出字典
        """
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI提供者"""
    
    def __init__(self, config: LLMConfig):
        """
        初始化OpenAI提供者
        
        Args:
            config: LLM配置
        """
        try:
            from langchain_openai import ChatOpenAI
            from langchain.schema import HumanMessage, SystemMessage
        except ImportError:
            raise ImportError(
                "请安装langchain-openai: pip install langchain-openai"
            )
        
        self.config = config
        
        # 初始化ChatOpenAI
        self.llm = ChatOpenAI(
            model=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            openai_api_key=config.api_key or os.getenv("OPENAI_API_KEY"),
            openai_api_base=config.base_url
        )
        
        self.HumanMessage = HumanMessage
        self.SystemMessage = SystemMessage
    
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用LLM"""
        messages = []
        
        if system_prompt:
            messages.append(self.SystemMessage(content=system_prompt))
        
        messages.append(self.HumanMessage(content=prompt))
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            # 如果调用失败，返回错误信息
            return f"LLM调用失败: {str(e)}"
    
    def invoke_with_structured_output(
        self, 
        prompt: str, 
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """使用function calling返回结构化输出"""
        try:
            from langchain.output_parsers import PydanticOutputParser
            from pydantic import BaseModel, create_model
        except ImportError:
            raise ImportError(
                "请安装pydantic: pip install pydantic"
            )
        
        # 动态创建Pydantic模型
        fields = {}
        for key, value in schema.items():
            if isinstance(value, type):
                fields[key] = (value, ...)
            else:
                fields[key] = (str, ...)
        
        OutputModel = create_model('OutputModel', **fields)
        
        parser = PydanticOutputParser(pydantic_object=OutputModel)
        
        messages = []
        if system_prompt:
            messages.append(self.SystemMessage(content=system_prompt))
        
        messages.append(self.SystemMessage(content=parser.get_format_instructions()))
        messages.append(self.HumanMessage(content=prompt))
        
        try:
            response = self.llm.invoke(messages)
            parsed = parser.parse(response.content)
            return parsed.model_dump()
        except Exception as e:
            # 如果解析失败，返回基本结构
            return {
                "error": str(e),
                "raw_response": str(response.content) if 'response' in locals() else None
            }


class AnthropicProvider(LLMProvider):
    """Anthropic提供者"""
    
    def __init__(self, config: LLMConfig):
        """
        初始化Anthropic提供者
        
        Args:
            config: LLM配置
        """
        try:
            from langchain_anthropic import ChatAnthropic
            from langchain.schema import HumanMessage, SystemMessage
        except ImportError:
            raise ImportError(
                "请安装langchain-anthropic: pip install langchain-anthropic"
            )
        
        self.config = config
        
        # 初始化ChatAnthropic
        self.llm = ChatAnthropic(
            model=config.model_name,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            anthropic_api_key=config.api_key or os.getenv("ANTHROPIC_API_KEY")
        )
        
        self.HumanMessage = HumanMessage
        self.SystemMessage = SystemMessage
    
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用LLM"""
        messages = []
        
        if system_prompt:
            messages.append(self.SystemMessage(content=system_prompt))
        
        messages.append(self.HumanMessage(content=prompt))
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"LLM调用失败: {str(e)}"
    
    def invoke_with_structured_output(
        self, 
        prompt: str, 
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """返回结构化输出"""
        # Anthropic的结构化输出实现
        # 这里使用简化的实现，实际应使用Anthropic的structured output功能
        response_text = self.invoke(prompt, system_prompt)
        
        # 尝试解析JSON
        try:
            import json
            # 尝试从响应中提取JSON
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
        except:
            pass
        
        # 返回基本结构
        return {
            "response": response_text,
            "structured": False
        }


class MockLLMProvider(LLMProvider):
    """
    Mock LLM提供者 - 用于测试和演示
    
    不需要真实的API密钥，返回模拟的审核分析结果
    """
    
    def __init__(self, config: Optional[LLMConfig] = None):
        """初始化Mock提供者"""
        self.config = config or LLMConfig()
    
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """返回模拟的LLM响应"""
        # 根据提示内容返回不同的模拟响应
        if "分析审核需求" in prompt or "分析字段" in prompt:
            return """
根据字段分析：
1. 该字段重要性：高
2. 验证策略：格式验证 + 内容验证
3. 潜在风险点：格式不符合标准、内容异常
建议：严格执行规则验证，确保字段格式和内容符合要求。
"""
        elif "判断" in prompt or "误判" in prompt:
            return """
经过分析判断：
该字段验证未通过规则检查，但可能存在特殊情况。
建议：标记为需补充材料，要求提供额外证明文件。
"""
        elif "审核结论" in prompt or "生成结论" in prompt:
            return """
审核结论：
字段验证过程完整，规则应用正确。
最终结论：需补充材料
原因：字段值存在特殊情况，需要提供额外证明。
"""
        elif "反思" in prompt or "检查" in prompt:
            return """
审核过程反思：
1. 验证过程完整：是
2. 遗漏检查点：无
3. 结论合理性：合理
4. 潜在误判风险：低
"""
        else:
            return "已接收您的请求，正在进行审核分析。"
    
    def invoke_with_structured_output(
        self, 
        prompt: str, 
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """返回模拟的结构化输出"""
        # 根据schema返回模拟数据
        result = {}
        for key in schema.keys():
            if 'valid' in key.lower() or 'pass' in key.lower():
                result[key] = True
            elif 'confidence' in key.lower():
                result[key] = 0.95
            elif 'importance' in key.lower() or 'priority' in key.lower():
                result[key] = "high"
            elif 'risk' in key.lower():
                result[key] = "low"
            else:
                result[key] = f"mock_value_{key}"
        
        return result


class LLMManager:
    """
    LLM管理器 - 单例模式
    
    管理多个LLM提供者实例，支持按需切换和回退。
    """
    
    _instance = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._providers = {}
            cls._instance._default_provider = None
        return cls._instance
    
    def register_provider(self, name: str, provider: LLMProvider, is_default: bool = False):
        """
        注册LLM提供者
        
        Args:
            name: 提供者名称
            provider: LLM提供者实例
            is_default: 是否设为默认提供者
        """
        self._providers[name] = provider
        
        if is_default or self._default_provider is None:
            self._default_provider = name
    
    def get_provider(self, name: Optional[str] = None) -> LLMProvider:
        """
        获取LLM提供者
        
        Args:
            name: 提供者名称（可选，默认使用default）
            
        Returns:
            LLM提供者实例
            
        Raises:
            ValueError: 提供者不存在
        """
        provider_name = name or self._default_provider
        
        if provider_name is None:
            raise ValueError("未注册任何LLM提供者")
        
        if provider_name not in self._providers:
            raise ValueError(f"提供者 '{provider_name}' 不存在")
        
        return self._providers[provider_name]
    
    def list_providers(self) -> list:
        """列出所有已注册的提供者"""
        return list(self._providers.keys())
    
    def remove_provider(self, name: str):
        """移除提供者"""
        if name in self._providers:
            del self._providers[name]
            
            if self._default_provider == name:
                self._default_provider = list(self._providers.keys())[0] if self._providers else None


def create_llm_provider(provider_type: str, config: LLMConfig) -> LLMProvider:
    """
    创建LLM提供者的工厂函数
    
    Args:
        provider_type: 提供者类型 ('openai', 'anthropic', 'mock')
        config: LLM配置
        
    Returns:
        LLM提供者实例
    """
    if provider_type == "openai":
        return OpenAIProvider(config)
    elif provider_type == "anthropic":
        return AnthropicProvider(config)
    elif provider_type == "mock":
        return MockLLMProvider(config)
    else:
        raise ValueError(f"不支持的提供者类型: {provider_type}")
