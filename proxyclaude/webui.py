"""
LitReview AI - Web Interface
==============================
Gradio-based UI for literature review generation using the Claude Proxy.

Prerequisites:
    1. Start the proxy:  start.bat  (port 8000)
    2. Start this UI:    python webui.py  (port 9999)

Open in browser: http://localhost:9999
"""

import re
import tempfile
import os
from pathlib import Path

import gradio as gr
import pandas as pd
import requests

# ---------------------------------------------------------------------------
# Embedded prompts (from LitLLMs prompts.json — kept here for standalone use)
# ---------------------------------------------------------------------------

ROLE_PROMPT = (
    "You are a helpful research assistant who is helping with "
    "literature review of a research idea."
)

VANILLA_PROMPT = (
    "You will be provided with an abstract of a scientific document and other "
    "references papers in triple quotes. Your task is to write the related work "
    "section of the document using only the provided abstracts and other references "
    "papers. Please write the related work section creating a cohesive storyline by "
    "doing a critical analysis of prior work comparing the strengths and weaknesses "
    "while also motivating the proposed approach. You should cite the other related "
    "documents as [#] whenever you are referring it in the related work. Do not write "
    "it as Reference #. Do not cite abstract. Do not include any extra notes or "
    "newline characters at the end. Do not copy the abstracts of reference papers "
    "directly but compare and contrast to the main work concisely. Do not provide "
    "the output in bullet points. Do not provide references at the end. Please cite "
    "all the provided reference papers. Provide the output in maximum {max_tokens} words."
)

PLAN_PROMPT = (
    "You will be provided with an abstract of a scientific document and other "
    "references papers in triple quotes. Your task is to write the related work "
    "section of the document using only the provided abstracts and other references "
    "papers. Please write the related work section creating a cohesive storyline by "
    "doing a critical analysis of prior work comparing the strengths and weaknesses "
    "while also motivating the proposed approach. You are also provided a sentence "
    "plan mentioning the total number of lines and the citations to refer in "
    "different lines. You should cite all the other related documents as [#] "
    "whenever you are referring it in the related work. Do not cite abstract. "
    "Do not include any extra notes or newline characters at the end. Do not copy "
    "the abstracts of reference papers directly but compare and contrast to the "
    "main work concisely. Do not provide the output in bullet points. Do not "
    "provide references at the end. Please cite all the provided reference papers. "
    "Please follow the plan when generating sentences, especially the number of "
    "lines to generate."
)

SUMMARIZATION_PROMPT = (
    "You will be provided with an abstract of a scientific document. Your task is "
    "to summarize the abstract in 4 words to search for related papers using "
    "Semantic Scholar API"
)

RANKING_PROMPT = (
    "You will be provided with an abstract or an idea of a scientific document and "
    "abstracts of some other relevant papers. Your task is to rank the papers based "
    "on the relevance to the query abstract. If the reference paper matches the "
    "query abstract completely, provide it a lower rank. Provide only the ranks "
    "as [] > [] > []."
)

EXAMPLE_ABSTRACT = (
    "We explore the zero-shot abilities of recent large language models (LLMs) "
    "for the task of writing the literature review of a scientific research paper "
    "conditioned on its abstract and the content of related papers."
)

# ---------------------------------------------------------------------------
# Proxy communication
# ---------------------------------------------------------------------------


def check_proxy_status(proxy_url: str) -> str:
    """Check if the Claude proxy is running."""
    try:
        r = requests.get(f"{proxy_url.rstrip('/')}/health", timeout=3)
        r.raise_for_status()
        data = r.json()
        model = data.get("default_model", "unknown")
        return (
            f'<span style="color:#22c55e;font-weight:bold">&#9679;</span> '
            f"Connected &mdash; default model: <code>{model}</code>"
        )
    except Exception:
        return (
            f'<span style="color:#ef4444;font-weight:bold">&#9679;</span> '
            f"Offline &mdash; start the proxy with <code>start.bat</code>"
        )


def call_llm(
    proxy_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 4096,
) -> str:
    """Send a chat completion request to the Claude proxy."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    r = requests.post(
        f"{proxy_url.rstrip('/')}/v1/chat/completions",
        json=payload,
        timeout=300,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


# ---------------------------------------------------------------------------
# Semantic Scholar helpers (ported from gradio_app.py)
# ---------------------------------------------------------------------------


def parse_arxiv_id(url: str) -> str:
    arxiv_id = url.split("/")[-1]
    if arxiv_id.endswith(".pdf"):
        arxiv_id = arxiv_id[:-4]
    return arxiv_id


def search_s2(query: str, num_papers: int = 20, api_key: str | None = None) -> list[dict]:
    """Search Semantic Scholar for papers matching *query*."""
    fields = "title,url,abstract,citationCount,year"
    headers = {"X-API-KEY": api_key} if api_key else {}
    r = requests.get(
        "https://api.semanticscholar.org/graph/v1/paper/search",
        headers=headers,
        params={"query": query, "limit": num_papers, "fields": fields},
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    return data.get("data", [])


def get_recommendations_s2(url: str, num_papers: int = 20) -> list[dict]:
    """Get paper recommendations from S2 based on a seed paper URL."""
    fields = "title,url,abstract,citationCount,year"
    arxiv_id = parse_arxiv_id(url)
    query_id = f"ArXiv:{arxiv_id}"
    r = requests.post(
        "https://api.semanticscholar.org/recommendations/v1/papers/",
        json={"positivePaperIds": [query_id]},
        params={"fields": fields, "limit": num_papers},
        timeout=15,
    )
    r.raise_for_status()
    return r.json().get("recommendedPapers", [])


def sort_papers(papers: list[dict], sort_by: str) -> list[dict]:
    if not papers:
        return papers
    df = pd.DataFrame(papers)
    if sort_by == "Citations" and "citationCount" in df.columns:
        df = df.sort_values(by="citationCount", ascending=False)
    elif sort_by == "Year" and "year" in df.columns:
        df = df.sort_values(by="year", ascending=False)
    return df.to_dict(orient="records")


def format_papers_markdown(papers: list[dict]) -> str:
    if not papers:
        return "*No papers found.*"
    lines = ["### Retrieved Papers\n"]
    for i, p in enumerate(papers, 1):
        title = p.get("title", "No title")
        url = p.get("url", "")
        year = p.get("year", "?")
        cites = p.get("citationCount", 0)
        abstract = (p.get("abstract") or "")[:200]
        if abstract:
            abstract = abstract + "..."
        link = f"[{title}]({url})" if url else title
        lines.append(f"**[{i}]** {link} ({year}) — cited by {cites}")
        if abstract:
            lines.append(f"> {abstract}\n")
    return "\n".join(lines)


def format_abstracts_as_references(papers: list[dict]) -> str:
    parts = []
    for i, p in enumerate(papers, 1):
        abstract = p.get("abstract") or "Abstract not available"
        parts.append(f"[{i}]: {abstract}")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Prompt building & generation
# ---------------------------------------------------------------------------


def summarize_to_keywords(
    proxy_url: str, model: str, abstract: str, temperature: float, max_tokens: int
) -> str:
    prompt = f"{SUMMARIZATION_PROMPT}\n```Abstract: {abstract}```"
    return call_llm(proxy_url, model, ROLE_PROMPT, prompt, temperature, min(max_tokens, 100))


def rerank_papers(
    proxy_url: str,
    model: str,
    abstract: str,
    cite_text: str,
    papers: list[dict],
    temperature: float,
) -> list[dict]:
    prompt = (
        f"{ROLE_PROMPT} {RANKING_PROMPT}\n"
        f"```Abstract: {abstract}\n{cite_text}```"
    )
    try:
        response = call_llm(proxy_url, model, ROLE_PROMPT, prompt, temperature, 500)
        new_order = [int(s) for s in re.findall(r"\d+", response) if 1 <= int(s) <= len(papers)]
        if new_order:
            seen = set()
            unique = []
            for idx in new_order:
                if idx not in seen:
                    seen.add(idx)
                    unique.append(idx)
            papers = [papers[i - 1] for i in unique if i <= len(papers)]
    except Exception:
        pass  # fall back to original order
    return papers


def build_review_prompt(
    abstract: str, cite_text: str, plan: str = "", max_tokens: int = 4096
) -> str:
    if plan:
        data = f"Abstract: {abstract}\n{cite_text}\nPlan: {plan}"
        return f"{PLAN_PROMPT}\n```{data}```"
    else:
        prompt = VANILLA_PROMPT.format(max_tokens=max_tokens)
        data = f"Abstract: {abstract}\n{cite_text}"
        return f"{prompt}\n```{data}```"


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------


def run_pipeline(
    abstract: str,
    keywords: str,
    seed_url: str,
    plan: str,
    proxy_url: str,
    model: str,
    temperature: float,
    max_tokens: int,
    num_papers: int,
    sort_by: str,
    rerank: bool,
    s2_api_key: str,
):
    """Main pipeline: search papers → (rerank) → generate review."""
    if not abstract.strip():
        gr.Warning("Please enter an abstract.")
        return "*Enter an abstract to start.*", "", ""

    # Check proxy
    try:
        requests.get(f"{proxy_url.rstrip('/')}/health", timeout=3).raise_for_status()
    except Exception:
        gr.Error(f"Proxy not reachable at {proxy_url}. Run start.bat first!")
        return "*Proxy offline.*", "", ""

    api_key = s2_api_key.strip() or None

    # --- Step 1: Find papers ---
    papers = []
    try:
        if seed_url.strip():
            gr.Info("Fetching recommendations from Semantic Scholar...")
            papers = get_recommendations_s2(seed_url.strip(), int(num_papers) * 4)
        elif keywords.strip():
            gr.Info(f"Searching S2 for: {keywords.strip()}")
            papers = search_s2(keywords.strip(), int(num_papers) * 4, api_key)
        else:
            gr.Info("Extracting keywords from abstract...")
            kw = summarize_to_keywords(proxy_url, model, abstract, temperature, max_tokens)
            gr.Info(f"Searching S2 for: {kw}")
            papers = search_s2(kw, int(num_papers) * 4, api_key)
    except Exception as e:
        gr.Warning(f"Paper search failed: {e}")
        return "*Paper search failed. Try providing keywords manually.*", "", ""

    if not papers:
        gr.Warning("No papers found. Try different keywords or a seed paper URL.")
        return "*No papers found.*", "", ""

    # --- Step 2: Sort & rerank ---
    papers = sort_papers(papers, sort_by)

    if rerank and len(papers) > 1:
        gr.Info("Reranking papers with LLM...")
        cite_text_full = format_abstracts_as_references(papers[:int(num_papers) * 2])
        papers = rerank_papers(proxy_url, model, abstract, cite_text_full, papers, temperature)

    papers = papers[: int(num_papers)]

    # --- Step 3: Format ---
    papers_md = format_papers_markdown(papers)
    cite_text = format_abstracts_as_references(papers)

    # --- Step 4: Generate review ---
    gr.Info("Generating literature review...")
    try:
        user_prompt = build_review_prompt(abstract, cite_text, plan, int(max_tokens))
        review = call_llm(proxy_url, model, ROLE_PROMPT, user_prompt, temperature, int(max_tokens))
    except Exception as e:
        gr.Warning(f"Generation failed: {e}")
        return papers_md, f"*Generation error: {e}*", cite_text

    return papers_md, review, cite_text


def regenerate_review(
    abstract: str,
    cite_text: str,
    plan: str,
    proxy_url: str,
    model: str,
    temperature: float,
    max_tokens: int,
):
    """Re-generate the review without re-searching papers."""
    if not cite_text:
        gr.Warning("No papers loaded. Click 'Generate Review' first.")
        return "*Run a search first.*"

    try:
        user_prompt = build_review_prompt(abstract, cite_text, plan, int(max_tokens))
        review = call_llm(proxy_url, model, ROLE_PROMPT, user_prompt, temperature, int(max_tokens))
        return review
    except Exception as e:
        return f"*Regeneration error: {e}*"


def export_file(review_text: str, fmt: str = "md"):
    """Save review to a temp file and return its path for download."""
    if not review_text.strip():
        gr.Warning("Nothing to export.")
        return None
    suffix = f".{fmt}"
    tmp = tempfile.NamedTemporaryFile(
        delete=False, suffix=suffix, prefix="litreview_", mode="w", encoding="utf-8"
    )
    tmp.write(review_text)
    tmp.close()
    return tmp.name


# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------


def build_app() -> gr.Blocks:
    with gr.Blocks(
        title="LitReview AI",
        theme=gr.themes.Soft(),
        css="""
        #header { text-align: center; margin-bottom: 0.5em; }
        #review_box { min-height: 350px; }
        """,
    ) as app:

        # --- State ---
        cite_text_state = gr.State("")

        # --- Header ---
        gr.Markdown(
            "# LitReview AI\n"
            "### Literature Review Generator powered by Claude",
            elem_id="header",
        )

        with gr.Tabs():
            # =============================================================
            # TAB 1: Research
            # =============================================================
            with gr.Tab("Research", id="research"):
                with gr.Row():
                    # -- Left column: inputs --
                    with gr.Column(scale=4):
                        abstract_input = gr.Textbox(
                            lines=8,
                            label="Abstract",
                            placeholder="Paste the abstract of your paper here...",
                            value="",
                        )
                        with gr.Accordion("Advanced options", open=False):
                            keywords_input = gr.Textbox(
                                label="Keywords (optional)",
                                placeholder="e.g. multi-document summarization",
                            )
                            seed_url_input = gr.Textbox(
                                label="Seed Paper URL (optional)",
                                placeholder="https://arxiv.org/abs/2412.15249",
                            )
                            plan_input = gr.Textbox(
                                label="Sentence Plan (optional)",
                                placeholder="Generate 5 sentences. Cite [1] on line 2...",
                            )
                        generate_btn = gr.Button(
                            "Generate Review", variant="primary", size="lg"
                        )

                        gr.Markdown("**Example abstract** (click to use):")
                        example_btn = gr.Button(EXAMPLE_ABSTRACT[:80] + "...", size="sm")

                    # -- Right column: outputs --
                    with gr.Column(scale=6):
                        papers_display = gr.Markdown(
                            value="*Papers will appear here after you click Generate.*",
                            label="Retrieved Papers",
                        )
                        gr.Markdown("---")
                        review_output = gr.Markdown(
                            value="*Literature review will appear here.*",
                            label="Generated Review",
                            elem_id="review_box",
                        )
                        with gr.Row():
                            regenerate_btn = gr.Button("Regenerate")
                            export_md_btn = gr.Button("Export .md")
                            export_txt_btn = gr.Button("Export .txt")
                        export_file_out = gr.File(label="Download", visible=False)

            # =============================================================
            # TAB 2: Settings
            # =============================================================
            with gr.Tab("Settings", id="settings"):
                gr.Markdown("### Proxy Connection")
                with gr.Row():
                    proxy_url = gr.Textbox(
                        value="http://localhost:8000",
                        label="Proxy URL",
                        scale=3,
                    )
                    check_btn = gr.Button("Check Connection", scale=1)
                proxy_status = gr.HTML(value="Checking...")

                gr.Markdown("### Model")
                model_select = gr.Dropdown(
                    choices=[
                        "claude-opus-4-6",
                        "claude-sonnet-4-6",
                        "claude-haiku-4-5-20251001",
                    ],
                    value="claude-sonnet-4-6",
                    label="Model",
                    allow_custom_value=True,
                )

                gr.Markdown("### Generation")
                with gr.Row():
                    temperature = gr.Slider(
                        0.0, 1.0, value=0.2, step=0.05, label="Temperature"
                    )
                    max_tokens = gr.Slider(
                        100, 8192, value=4096, step=128, label="Max Tokens"
                    )

                gr.Markdown("### Paper Search")
                with gr.Row():
                    num_papers = gr.Slider(
                        1, 20, value=5, step=1, label="Number of Papers"
                    )
                    sort_by = gr.Dropdown(
                        ["Relevance", "Citations", "Year"],
                        value="Relevance",
                        label="Sort by",
                    )
                with gr.Row():
                    rerank_toggle = gr.Checkbox(
                        label="LLM Reranking (uses an extra LLM call)",
                        value=False,
                    )
                    s2_api_key = gr.Textbox(
                        label="Semantic Scholar API Key (optional)",
                        type="password",
                        placeholder="Optional — improves rate limits",
                    )

            # =============================================================
            # TAB 3: About
            # =============================================================
            with gr.Tab("About", id="about"):
                gr.Markdown(
                    """
### LitReview AI

Literature review generator powered by your **Claude.ai Pro/Max subscription**
via the local proxy server.

**How it works:**
1. You provide an abstract of your research
2. The system searches Semantic Scholar for related papers
3. Optionally reranks them using Claude
4. Generates a literature review citing the found papers

**Architecture:**
```
This UI (port 9999)  →  Claude Proxy (port 8000)  →  Claude Code SDK  →  Claude.ai
                     →  Semantic Scholar API
```

**Based on:** [LitLLMs for Literature Review (TMLR)](https://arxiv.org/abs/2412.15249)

**Proxy project:** See `proxyclaude/README.md` for full documentation.
"""
                )

        # =============================================================
        # Event wiring
        # =============================================================

        # Auto-check proxy on load
        app.load(fn=check_proxy_status, inputs=[proxy_url], outputs=[proxy_status])
        check_btn.click(fn=check_proxy_status, inputs=[proxy_url], outputs=[proxy_status])

        # Example button
        example_btn.click(fn=lambda: EXAMPLE_ABSTRACT, outputs=[abstract_input])

        # Generate
        generate_btn.click(
            fn=run_pipeline,
            inputs=[
                abstract_input, keywords_input, seed_url_input, plan_input,
                proxy_url, model_select, temperature, max_tokens,
                num_papers, sort_by, rerank_toggle, s2_api_key,
            ],
            outputs=[papers_display, review_output, cite_text_state],
        )

        # Regenerate
        regenerate_btn.click(
            fn=regenerate_review,
            inputs=[
                abstract_input, cite_text_state, plan_input,
                proxy_url, model_select, temperature, max_tokens,
            ],
            outputs=[review_output],
        )

        # Export
        export_md_btn.click(
            fn=lambda text: export_file(text, "md"),
            inputs=[review_output],
            outputs=[export_file_out],
        ).then(fn=lambda: gr.update(visible=True), outputs=[export_file_out])

        export_txt_btn.click(
            fn=lambda text: export_file(text, "txt"),
            inputs=[review_output],
            outputs=[export_file_out],
        ).then(fn=lambda: gr.update(visible=True), outputs=[export_file_out])

    return app


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    PORT = int(os.environ.get("WEBUI_PORT", 9999))
    print()
    print("=" * 60)
    print("  LitReview AI — Web Interface")
    print(f"  URL: http://localhost:{PORT}")
    print("=" * 60)
    print()
    print("  Make sure the Claude Proxy is running (start.bat)")
    print()

    app = build_app()
    app.launch(server_name="0.0.0.0", server_port=PORT)
