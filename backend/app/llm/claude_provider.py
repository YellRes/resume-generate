"""
Claude (Anthropic) Provider。
"""
import httpx
import json
from app.llm.base import BaseLLMProvider

DEFAULT_BASE_URL = "https://api.anthropic.com"
DEFAULT_MODEL = "claude-sonnet-4-20250514"


class ClaudeProvider(BaseLLMProvider):

    def __init__(self, api_key, base_url=None, model=None):
        super().__init__(api_key, base_url or DEFAULT_BASE_URL, model or DEFAULT_MODEL)

    async def stream_chat(self, messages, **kwargs):
        system_msg = ""
        chat_messages = []
        for m in messages:
            if m["role"] == "system":
                system_msg = m["content"]
            else:
                chat_messages.append(m)

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 4096,
            "stream": True,
            "messages": chat_messages,
        }
        if system_msg:
            payload["system"] = system_msg

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/v1/messages",
                headers=headers,
                json=payload,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    try:
                        chunk = json.loads(data_str)
                        if chunk.get("type") == "content_block_delta":
                            text = chunk.get("delta", {}).get("text", "")
                            if text:
                                yield text
                    except (json.JSONDecodeError, KeyError):
                        continue

    async def chat(self, messages, **kwargs):
        full = ""
        async for chunk in self.stream_chat(messages, **kwargs):
            full += chunk
        return full
