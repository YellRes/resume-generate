"""
DeepSeek Provider（OpenAI 兼容接口）。
"""
from app.llm.openai_provider import OpenAIProvider

DEFAULT_BASE_URL = "https://api.deepseek.com/v1"
DEFAULT_MODEL = "deepseek-chat"


class DeepSeekProvider(OpenAIProvider):
    """DeepSeek 使用 OpenAI 兼容接口，直接复用 OpenAIProvider。"""

    def __init__(self, api_key, base_url=None, model=None):
        super().__init__(
            api_key,
            base_url or DEFAULT_BASE_URL,
            model or DEFAULT_MODEL,
        )
