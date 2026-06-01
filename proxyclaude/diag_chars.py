"""Diagnostico: isola se newlines, aspas duplas ou outro char e o gatilho do hang."""
import asyncio
import os
import shutil
import time
from pathlib import Path

os.environ.pop("CLAUDECODE", None)

from claude_agent_sdk import query, ClaudeAgentOptions  # noqa: E402


def _cli():
    env = os.environ.get("CLAUDE_CLI_PATH")
    if env and Path(env).is_file():
        return env
    return shutil.which("claude")


CLI = _cli()
DIAG = Path(__file__).resolve().parent / "_diag"
ORIG = (DIAG / "sys_prompt.txt").read_text(encoding="utf-8")


async def call(label: str, system_prompt: str):
    print(f"\n[diag] {label}: system={len(system_prompt)} chars")
    t = time.time()
    try:
        texts = []
        async for message in query(
            prompt="Reply with: OK",
            options=ClaudeAgentOptions(
                model="claude-haiku-4-5-20251001",
                system_prompt=system_prompt,
                max_turns=1,
                allowed_tools=[],
                cli_path=CLI,
                setting_sources=[],
                skills=[],
            ),
        ):
            if hasattr(message, "content"):
                for block in message.content:
                    if hasattr(block, "text"):
                        texts.append(block.text)
        dt = time.time() - t
        out = "\n".join(texts).strip()[:80]
        print(f"[diag] {label}: OK in {dt:.1f}s -> {out!r}")
    except Exception as e:
        dt = time.time() - t
        print(f"[diag] {label}: FAILED in {dt:.1f}s -> {type(e).__name__}: {e}")


async def main():
    # Sem newlines (substituidos por espacos)
    no_nl = " ".join(line.strip() for line in ORIG.splitlines() if line.strip())
    await call("orig_no_newlines", no_nl)

    # Sem aspas duplas
    no_quotes = ORIG.replace('"', "")
    await call("orig_no_quotes", no_quotes)

    # Sem newlines E sem aspas
    no_both = no_nl.replace('"', "")
    await call("orig_no_nl_no_quotes", no_both)

    # ASCII only (sem caracteres > 127)
    ascii_only = ORIG.encode("ascii", errors="ignore").decode("ascii")
    await call("ascii_only", ascii_only)


if __name__ == "__main__":
    asyncio.run(main())
