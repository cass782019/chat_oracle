"""Diagnostico: usa o system_prompt REAL do BioSPARQLPipeline para ver se algum
caractere/padrao do prompt e o que trava o CLI.
"""
import asyncio
import os
import shutil
import sys
import time
from pathlib import Path

os.environ.pop("CLAUDECODE", None)
from claude_agent_sdk import query, ClaudeAgentOptions  # noqa: E402

DIAG_DIR = Path(__file__).resolve().parent / "_diag"


def _cli():
    env_path = os.environ.get("CLAUDE_CLI_PATH")
    if env_path and Path(env_path).is_file():
        return env_path
    return shutil.which("claude")


CLI_PATH = _cli()


async def call(label, system_prompt, user_prompt):
    print(f"\n[diag-real] {label}: system={len(system_prompt)} user={len(user_prompt)}")
    t = time.time()
    try:
        texts = []
        async for message in query(
            prompt=user_prompt,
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
                        texts.append(block.text)
        elapsed = time.time() - t
        out = "\n".join(texts).strip()
        print(f"[diag-real] {label}: OK in {elapsed:.1f}s, response={len(out)} chars; head={out[:140]!r}")
    except Exception as e:
        elapsed = time.time() - t
        print(f"[diag-real] {label}: FAILED in {elapsed:.1f}s -> {type(e).__name__}: {e}")


async def main():
    system = (DIAG_DIR / "sys_prompt.txt").read_text(encoding="utf-8")
    user = (DIAG_DIR / "user_prompt.txt").read_text(encoding="utf-8")

    # Vou testar o REAL pipeline prompt, mais variacoes pra isolar o gatilho.
    await call("real_pipeline_full", system, user)

    # Sem ```sparql code blocks
    sys_no_code = system.split("## Exemplos")[0] if "## Exemplos" in system else system
    await call("real_no_examples", sys_no_code, user)

    # Sem <angle_brackets>
    sys_no_angles = system.replace("<urn:", "[urn:").replace(">", "]")
    await call("real_no_angles", sys_no_angles, user)


if __name__ == "__main__":
    asyncio.run(main())
