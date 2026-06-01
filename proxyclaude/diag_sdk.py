"""Diagnostico isolado: claude_agent_sdk.query() direto, sem FastAPI/uvicorn.

Roda 3 system_prompts (empty / 100 / 4000 chars) e mede o tempo de cada um para
identificar onde o initialize do SDK comeca a travar.
"""
import asyncio
import os
import shutil
import time
from pathlib import Path

os.environ.pop("CLAUDECODE", None)

from claude_agent_sdk import query, ClaudeAgentOptions  # noqa: E402


def _resolve_cli_path():
    env_path = os.environ.get("CLAUDE_CLI_PATH")
    if env_path and Path(env_path).is_file():
        return env_path
    found = shutil.which("claude")
    if found:
        return found
    winget = (
        Path(os.environ.get("LOCALAPPDATA", ""))
        / "Microsoft" / "WinGet" / "Links" / "claude.exe"
    )
    return str(winget) if winget.is_file() else None


CLI_PATH = _resolve_cli_path()
print(f"[diag] cli_path = {CLI_PATH}")


async def run_one(label: str, system_prompt: str):
    print(f"\n[diag] {label}: system_prompt={len(system_prompt)} chars")
    t = time.time()
    try:
        chunks = []
        async for message in query(
            prompt="Reply with exactly: DIAG_OK",
            options=ClaudeAgentOptions(
                model="claude-haiku-4-5-20251001",
                system_prompt=system_prompt,
                max_turns=1,
                allowed_tools=[],
                cli_path=CLI_PATH,
                setting_sources=[],
                skills=[],
            ),
        ):
            if hasattr(message, "content"):
                for block in message.content:
                    if hasattr(block, "text"):
                        chunks.append(block.text)
        elapsed = time.time() - t
        text = "\n".join(chunks).strip()[:100]
        print(f"[diag] {label}: OK in {elapsed:.1f}s -> {text!r}")
    except Exception as e:
        elapsed = time.time() - t
        print(f"[diag] {label}: FAILED in {elapsed:.1f}s -> {type(e).__name__}: {e}")


async def main():
    cases = [
        ("empty", ""),
        ("tiny_100",  "You are a helpful assistant. Reply only with what is asked. " * 2),
        ("medium_1k", "REGRAS: 1. Be concise. 2. Reply only with what is asked. " * 18),
        ("large_4k", "REGRAS: 1. Be concise. 2. Reply only with what is asked. " * 70),
    ]
    for label, sp in cases:
        await run_one(label, sp)


if __name__ == "__main__":
    asyncio.run(main())
