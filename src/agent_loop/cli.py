"""命令行多轮对话入口：uv run agent-loop --provider deepseek"""

from __future__ import annotations

import argparse
import asyncio

from .providers import PROVIDERS, chat


async def repl(provider_name: str) -> None:
    messages: list[dict] = []
    print(f"agent-loop · provider={provider_name}（输入 /quit 或 Ctrl+C 退出）")
    while True:
        try:
            user = input("\n你 > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user or user == "/quit":
            break
        messages.append({"role": "user", "content": user})
        reply = await chat(provider_name, messages)
        messages.append({"role": "assistant", "content": reply})
        print(f"\n助手 > {reply}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="agent-loop")
    parser.add_argument(
        "--provider", choices=list(PROVIDERS), default="deepseek", help="模型提供方"
    )
    args = parser.parse_args()
    asyncio.run(repl(args.provider))
