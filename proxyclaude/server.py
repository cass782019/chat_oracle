"""
Claude Pro/Max Proxy Server
============================
Local OpenAI-compatible API powered by your Claude.ai subscription.

Uses the Claude Agent SDK which authenticates through the Claude Code CLI
(OAuth with your Claude.ai Pro/Max account).

Endpoint: http://localhost:8000/v1/chat/completions
Docs:     http://localhost:8000/docs
"""

import asyncio
import os
import shutil
import tempfile
import time
import uuid
from pathlib import Path
from typing import Optional

# Allow launching even inside a Claude Code session
os.environ.pop("CLAUDECODE", None)

import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from claude_agent_sdk import query, ClaudeAgentOptions


def _resolve_cli_path() -> Optional[str]:
    """Locate the system-installed Claude Code CLI.

    The SDK's bundled claude.exe failed to launch (FileNotFoundError) on this
    machine, so we point the SDK at the real installed CLI instead.
    Order: env CLAUDE_CLI_PATH → PATH lookup → known WinGet location.
    """
    env_path = os.environ.get("CLAUDE_CLI_PATH")
    if env_path and Path(env_path).is_file():
        return env_path

    found = shutil.which("claude")
    if found:
        return found

    # Fallback: WinGet install link
    winget = (
        Path(os.environ.get("LOCALAPPDATA", ""))
        / "Microsoft" / "WinGet" / "Links" / "claude.exe"
    )
    if winget.is_file():
        return str(winget)

    return None  # SDK falls back to its bundled binary


CLI_PATH = _resolve_cli_path()

# ---------------------------------------------------------------------------
# Available models (Claude Code CLI)
# ---------------------------------------------------------------------------

AVAILABLE_MODELS = [
    {"id": "claude-opus-4-6", "description": "Most powerful — ideal for complex research tasks"},
    {"id": "claude-sonnet-4-6", "description": "Balanced speed and quality"},
    {"id": "claude-haiku-4-5-20251001", "description": "Fastest responses"},
]

DEFAULT_MODEL = "claude-opus-4-6"

# ---------------------------------------------------------------------------
# Pydantic schemas (OpenAI-compatible)
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str = DEFAULT_MODEL
    messages: list[ChatMessage] = []
    temperature: Optional[float] = 1.0
    max_tokens: Optional[int] = 4096
    stream: bool = False


class Choice(BaseModel):
    index: int = 0
    message: ChatMessage
    finish_reason: str = "stop"


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    id: str = Field(default_factory=lambda: f"chatcmpl-{uuid.uuid4().hex[:12]}")
    object: str = "chat.completion"
    created: int = Field(default_factory=lambda: int(time.time()))
    model: str = ""
    choices: list[Choice] = []
    usage: Usage = Usage()


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Claude Pro/Max Proxy",
    description="Local OpenAI-compatible API powered by your Claude.ai subscription",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "name": "Claude Pro/Max Proxy",
        "version": "1.0.0",
        "endpoint": "/v1/chat/completions",
        "docs": "/docs",
        "models": [m["id"] for m in AVAILABLE_MODELS],
    }


@app.get("/v1/models")
async def list_models():
    """List available Claude models."""
    return {
        "object": "list",
        "data": [
            {"id": m["id"], "object": "model", "description": m["description"]}
            for m in AVAILABLE_MODELS
        ],
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """
    OpenAI-compatible chat completions. Routes through Claude Agent SDK → Claude Code CLI
    → your Pro/Max subscription.

    When ``stream=True``, returns text/event-stream with OpenAI chat.completion.chunk frames
    + a final ``data: [DONE]``. Single-shot mode otherwise.
    """
    if request.stream:
        return StreamingResponse(
            _stream_completion(request),
            media_type="text/event-stream",
        )
    # Parse messages
    system_prompt = "You are a helpful assistant."
    user_parts = []

    for msg in request.messages:
        if msg.role == "system":
            system_prompt = msg.content
        elif msg.role == "user":
            user_parts.append(msg.content)
        elif msg.role == "assistant":
            user_parts.append(f"[Previous assistant response]: {msg.content}")

    prompt = "\n\n".join(user_parts)
    if not prompt:
        raise HTTPException(status_code=400, detail="No user message found in messages")

    # Validate model
    valid_ids = {m["id"] for m in AVAILABLE_MODELS}
    model = request.model if request.model in valid_ids else DEFAULT_MODEL

    # The SDK passes system_prompt as a CLI argument (--system-prompt). Windows
    # caps a command line at ~32k chars, so a large system prompt (e.g. the
    # OMOP agent's ~51k-char prompt with few-shot examples) overflows and the
    # CLI fails to spawn ("Claude Code not found"). Above a safe threshold we
    # write it to a temp file and use --system-prompt-file instead.
    sp_option: object = system_prompt
    sp_tempfile: Optional[str] = None
    # Diagnostico F009 (diag_chars.py + diag_file.py): o CLI `claude` no
    # Windows TRAVA no handshake do canal de controle quando o system_prompt
    # passado como argv (`--system-prompt`) contem newlines. O caminho
    # `--system-prompt-file` funciona em ~4s no mesmo input. Entao usamos
    # tempfile sempre que houver newlines no system_prompt (alem do caso
    # antigo de >25k que cai no limite ~32k da linha de comando Windows).
    if "\n" in system_prompt or len(system_prompt) > 25000:
        tf = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        tf.write(system_prompt)
        tf.close()
        sp_tempfile = tf.name
        sp_option = {"type": "file", "path": sp_tempfile}

    # Call Claude via Agent SDK.
    # IMPORTANTE: a chamada do SDK roda em uma THREAD propria com seu proprio
    # asyncio.run(). Diagnostico F009 (diag_sdk.py) confirmou que o SDK +
    # claude CLI funciona perfeitamente standalone (4k chars em ~6s), mas
    # trava com "Control request timeout: initialize" quando chamado de
    # dentro do event loop do uvicorn (ProactorEventLoop no Windows interage
    # mal com o subprocess/pipes do SDK). Rodar em thread isolada com
    # asyncio.run() contorna isso sem perder compatibilidade.
    def _sdk_call_sync(call_prompt, call_options):
        async def _run():
            texts = []
            async for message in query(prompt=call_prompt, options=call_options):
                if hasattr(message, "content"):
                    for block in message.content:
                        if hasattr(block, "text"):
                            texts.append(block.text)
            return texts
        return asyncio.run(_run())

    options_obj = ClaudeAgentOptions(
        model=model,
        system_prompt=sp_option,
        max_turns=1,
        allowed_tools=[],
        cli_path=CLI_PATH,
        # SDK isolation: nao descobrir .claude/settings.json e CLAUDE.md
        # do CWD ou home -- acelera o initialize (60s default do SDK).
        setting_sources=[],
        # Nao carregar nenhuma skill -- snapshot rapido.
        skills=[],
    )

    loop = asyncio.get_event_loop()
    try:
        response_texts = await loop.run_in_executor(None, _sdk_call_sync, prompt, options_obj)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Claude SDK error: {e}")
    finally:
        if sp_tempfile:
            try:
                os.unlink(sp_tempfile)
            except OSError:
                pass

    assistant_text = "\n".join(response_texts).strip()
    if not assistant_text:
        assistant_text = "(empty response)"

    return ChatResponse(
        model=model,
        choices=[
            Choice(message=ChatMessage(role="assistant", content=assistant_text))
        ],
    )


async def _stream_completion(request: ChatRequest):
    """Yield OpenAI chat.completion.chunk SSE frames from Claude Agent SDK message stream."""
    system_prompt = "You are a helpful assistant."
    user_parts = []
    for msg in request.messages:
        if msg.role == "system":
            system_prompt = msg.content
        elif msg.role == "user":
            user_parts.append(msg.content)
        elif msg.role == "assistant":
            user_parts.append(f"[Previous assistant response]: {msg.content}")
    prompt = "\n\n".join(user_parts)
    if not prompt:
        err = {"error": {"message": "No user message", "type": "invalid_request"}}
        yield f"data: {json.dumps(err)}\n\n"
        yield "data: [DONE]\n\n"
        return

    valid_ids = {m["id"] for m in AVAILABLE_MODELS}
    model = request.model if request.model in valid_ids else DEFAULT_MODEL

    sp_option: object = system_prompt
    sp_tempfile: Optional[str] = None
    # Diagnostico F009 (diag_chars.py + diag_file.py): o CLI `claude` no
    # Windows TRAVA no handshake do canal de controle quando o system_prompt
    # passado como argv (`--system-prompt`) contem newlines. O caminho
    # `--system-prompt-file` funciona em ~4s no mesmo input. Entao usamos
    # tempfile sempre que houver newlines no system_prompt (alem do caso
    # antigo de >25k que cai no limite ~32k da linha de comando Windows).
    if "\n" in system_prompt or len(system_prompt) > 25000:
        tf = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        tf.write(system_prompt)
        tf.close()
        sp_tempfile = tf.name
        sp_option = {"type": "file", "path": sp_tempfile}

    chunk_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
    created = int(time.time())

    def envelope(delta: dict, finish: Optional[str] = None) -> str:
        payload = {
            "id": chunk_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
        }
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    yield envelope({"role": "assistant"})
    try:
        async for message in query(
            prompt=prompt,
            options=ClaudeAgentOptions(
                model=model,
                system_prompt=sp_option,
                max_turns=1,
                allowed_tools=[],
                cli_path=CLI_PATH,
                # SDK isolation: nao descobrir .claude/settings.json e CLAUDE.md
                # do CWD ou home -- acelera o initialize (60s default do SDK).
                setting_sources=[],
                # Nao carregar nenhuma skill -- snapshot rapido.
                skills=[],
            ),
        ):
            if not hasattr(message, "content"):
                continue
            for block in message.content:
                if hasattr(block, "text") and block.text:
                    yield envelope({"content": block.text})
    except Exception as e:
        yield envelope({"content": f"\n[proxy stream error] {e}"})
    finally:
        if sp_tempfile:
            try:
                os.unlink(sp_tempfile)
            except OSError:
                pass
    yield envelope({}, finish="stop")
    yield "data: [DONE]\n\n"


@app.get("/health")
async def health():
    return {"status": "ok", "default_model": DEFAULT_MODEL}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    PORT = int(os.environ.get("PORT", 8000))

    print()
    print("=" * 60)
    print("  Claude Pro/Max Proxy Server")
    print(f"  Endpoint:  http://localhost:{PORT}/v1/chat/completions")
    print(f"  Docs:      http://localhost:{PORT}/docs")
    print(f"  Default:   {DEFAULT_MODEL}")
    print("=" * 60)
    print()
    print("  Models:")
    for m in AVAILABLE_MODELS:
        print(f"    - {m['id']:40s} {m['description']}")
    print()

    uvicorn.run(app, host="0.0.0.0", port=PORT)
