"""Testa --system-prompt-file via SystemPromptFile dict com o prompt REAL."""
import asyncio
import os
import shutil
import tempfile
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
ORIG = (Path(__file__).resolve().parent / "_diag" / "sys_prompt.txt").read_text(encoding="utf-8")


async def call_with_file():
    tf = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8")
    tf.write(ORIG)
    tf.close()
    print(f"[diag-file] sys_prompt em arquivo: {tf.name} ({len(ORIG)} chars)")
    t = time.time()
    try:
        texts = []
        async for message in query(
            prompt="Reply with: OK",
            options=ClaudeAgentOptions(
                model="claude-haiku-4-5-20251001",
                system_prompt={"type": "file", "path": tf.name},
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
        print(f"[diag-file] OK in {dt:.1f}s -> {out!r}")
    except Exception as e:
        dt = time.time() - t
        print(f"[diag-file] FAILED in {dt:.1f}s -> {type(e).__name__}: {e}")
    finally:
        try:
            os.unlink(tf.name)
        except OSError:
            pass


if __name__ == "__main__":
    asyncio.run(call_with_file())
