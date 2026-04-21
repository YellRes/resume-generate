"""
LLM Provider 抽象基类。
所有 provider 必须实现 stream_chat 方法，返回异步迭代器。
"""
from abc import ABC, abstractmethod


class BaseLLMProvider(ABC):
    """LLM 服务商抽象基类。"""

    def __init__(self, api_key: str, base_url: str = None, model: str = None):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    @abstractmethod
    async def stream_chat(self, messages: list, **kwargs):
        """
        流式对话。yield 每个 token 文本片段。
        :param messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
        :yields: str - 文本 chunk
        """
        ...

    @abstractmethod
    async def chat(self, messages: list, **kwargs) -> str:
        """
        非流式对话，返回完整响应文本。
        """
        ...
