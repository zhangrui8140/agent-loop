"""OpenAI 兼容 provider 层：deepseek / qwen / glm 一键切换。"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    api_key_env: str
    default_model: str


PROVIDERS: dict[str, Provider] = {
    "deepseek": Provider(
        "deepseek", "https://api.deepseek.com", "DEEPSEEK_API_KEY", "deepseek-chat"
    ),
    "qwen": Provider(
        "qwen",
        "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "DASHSCOPE_API_KEY",
        "qwen-plus",
    ),
    "glm": Provider(
        "glm", "https://open.bigmodel.cn/api/paas/v4", "ZHIPU_API_KEY", "glm-4-flash"
    ),
}


def get_client(provider_name: str) -> tuple[AsyncOpenAI, str]:
    """返回 (客户端, 模型名)。模型名可用 <PROVIDER>_MODEL 环境变量覆盖。"""
    if provider_name not in PROVIDERS:
        raise KeyError(f"未知 provider：{provider_name}，可选：{list(PROVIDERS)}")
    p = PROVIDERS[provider_name]
    api_key = os.getenv(p.api_key_env)
    if not api_key:
        raise RuntimeError(f"缺少环境变量 {p.api_key_env}（复制 .env.example 为 .env 并填入）")
    model = os.getenv(f"{provider_name.upper()}_MODEL", p.default_model)
    return AsyncOpenAI(base_url=p.base_url, api_key=api_key), model


async def chat(provider_name: str, messages: list[dict]) -> str:
    """单次对话调用，返回助手回复文本。W1-W3 将在此之上叠加工具循环。"""
    client, model = get_client(provider_name)
    resp = await client.chat.completions.create(model=model, messages=messages)
    return resp.choices[0].message.content or ""
