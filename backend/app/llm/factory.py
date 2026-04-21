"""
LLM Provider 工厂：策略模式 + BYOK 支持。
根据 LLMConfig 动态创建对应的 Provider 实例。
"""
from app.models.schemas import LLMConfig
from app.llm.base import BaseLLMProvider
from app.llm.openai_provider import OpenAIProvider
from app.llm.claude_provider import ClaudeProvider
from app.llm.deepseek_provider import DeepSeekProvider

PROVIDER_MAP = {
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
    "deepseek": DeepSeekProvider,
}


def create_provider(config: LLMConfig) -> BaseLLMProvider:
    """
    根据配置创建 LLM Provider。
    
    - 已知 provider (openai/claude/deepseek): 使用对应类
    - byok: 使用 OpenAI 兼容接口 + 用户自定义 base_url
    - 其他: 当作 OpenAI 兼容接口处理
    """
    if isinstance(config, dict):
        config = LLMConfig(**config)

    provider_name = config.provider.lower().strip()

    if provider_name == "byok":
        if not config.base_url:
            raise ValueError("BYOK 模式必须提供 base_url")
        return OpenAIProvider(
            api_key=config.api_key,
            base_url=config.base_url,
            model=config.model or "gpt-4o-mini",
        )

    provider_class = PROVIDER_MAP.get(provider_name, OpenAIProvider)

    return provider_class(
        api_key=config.api_key,
        base_url=config.base_url,
        model=config.model,
    )
