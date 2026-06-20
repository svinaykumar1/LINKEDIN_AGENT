# services/visual_service.py
"""
Visual generation service using Mermaid + Kroki.io.
Kroki.io accepts raw Mermaid syntax via HTTP POST and returns a PNG.
No API key required.
"""

import os
import re
import httpx
import hashlib
from pathlib import Path
from datetime import datetime

# ── Constants ────────────────────────────────────────────────────────────────
KROKI_URL   = "https://kroki.io/mermaid/png"
VISUALS_DIR = Path("db/visuals")
VISUALS_DIR.mkdir(parents=True, exist_ok=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _extract_mermaid(raw: str) -> str:
    """Strip markdown fences if the LLM wrapped the diagram in them."""
    raw = raw.strip()
    match = re.search(r"```(?:mermaid)?\s*([\s\S]+?)```", raw)
    return match.group(1).strip() if match else raw


def _render_png(mermaid_code: str, timeout: int = 20) -> bytes:
    """
    POST plain Mermaid syntax to Kroki.io and return PNG bytes.
    Content-Type must be 'text/plain'; the body is the raw diagram text.
    """
    response = httpx.post(
        KROKI_URL,
        content=mermaid_code.encode("utf-8"),
        headers={"Content-Type": "text/plain"},
        timeout=timeout,
    )
    response.raise_for_status()   # raises httpx.HTTPStatusError on 4xx/5xx
    return response.content


def _save_png(png_bytes: bytes, slug: str = "visual") -> str:
    """Persist PNG to db/visuals/ with a timestamped filename."""
    ts     = datetime.now().strftime("%Y%m%d_%H%M%S")
    digest = hashlib.sha1(png_bytes).hexdigest()[:8]
    path   = VISUALS_DIR / f"{slug}_{ts}_{digest}.png"
    path.write_bytes(png_bytes)
    return str(path)


# ── LLM prompt ───────────────────────────────────────────────────────────────

def _build_prompt(post_text: str) -> str:
    return f"""You are a technical diagram expert.

Given the LinkedIn post below, create ONE Mermaid diagram that visually
summarises the core idea.

STRICT RULES:
- Output ONLY valid Mermaid syntax. No prose, no markdown fences, no backticks.
- Prefer `flowchart LR` or `graph TD`. Use `sequenceDiagram` only for clear
  step-by-step processes.
- Max 8 nodes / steps. Keep labels short (≤5 words each).
- No subgraphs, no click events, no style blocks.

LinkedIn post:
\"\"\"
{post_text}
\"\"\"

Mermaid diagram:"""


# ── Public API ────────────────────────────────────────────────────────────────

def generate_visual(post_text: str, llm_client, model: str = "llama-3.3-70b-versatile") -> dict:
    """
    Generate a Mermaid diagram from post_text and render it to PNG via Kroki.io.

    Parameters
    ----------
    post_text  : The finished LinkedIn post string.
    llm_client : A Groq client instance (already initialised with your API key).
    model      : Groq model to use for diagram generation.

    Returns
    -------
    dict with keys:
        "visual_path"  – absolute path to the saved PNG (str), or None on failure
        "visual_type"  – "mermaid" on success, "none" on failure
        "mermaid_code" – the raw Mermaid source (useful for debugging)
        "error"        – error message string, or None
    """
    result = {
        "visual_path":  None,
        "visual_type":  "none",
        "mermaid_code": "",
        "error":        None,
    }

    # ── Step 1: Ask the LLM to write Mermaid code ────────────────────────────
    try:
        completion = llm_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": _build_prompt(post_text)}],
            temperature=0.3,
            max_tokens=512,
        )
        raw_mermaid = completion.choices[0].message.content or ""
        mermaid_code = _extract_mermaid(raw_mermaid)
        result["mermaid_code"] = mermaid_code
    except Exception as e:
        result["error"] = f"LLM diagram generation failed: {e}"
        return result

    if not mermaid_code:
        result["error"] = "LLM returned empty Mermaid code."
        return result

    # ── Step 2: Render via Kroki.io ──────────────────────────────────────────
    try:
        png_bytes = _render_png(mermaid_code)
    except httpx.HTTPStatusError as e:
        result["error"] = f"Kroki.io HTTP error {e.response.status_code}: {e.response.text[:200]}"
        return result
    except httpx.RequestError as e:
        result["error"] = f"Kroki.io connection error: {e}"
        return result

    # ── Step 3: Save and return ──────────────────────────────────────────────
    try:
        path = _save_png(png_bytes, slug="linkedin")
        result["visual_path"] = path
        result["visual_type"] = "mermaid"
    except Exception as e:
        result["error"] = f"Failed to save PNG: {e}"

    return result

def generate_visual_for_post(post_text, topic, visual_type="auto", palette="dark_tech", post_id=0):
    from services.llm_service import get_client  # however you access groq client
    client = get_client()
    result = generate_visual(post_text=post_text, llm_client=client)
    return result.get("visual_path")