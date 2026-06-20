"""
Quality / Grammar Reviewer Agent — Step 6 in the pipeline.

Performs:
  • Grammar & spelling correction
  • Hook strength check + rewrite if weak
  • Flow and readability improvement
  • LinkedIn best-practice enforcement
  • Engagement score estimation
"""

import time
import os
from services import llm_service
from services.db_service import log_step

REVIEWER_SYSTEM = """You are a senior LinkedIn content editor with 10+ years of experience.
You have an eye for what makes posts go viral vs. what gets buried.
You edit with a light but decisive hand — preserve the author's voice, fix what's broken."""


def review_post(topic: str, post_text: str) -> dict:
    """
    Review and improve the LinkedIn post.
    Returns: { improved_post, score, feedback }
    """
    # Load reviewer prompt template
    template_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "reviewer_prompt.txt")
    with open(template_path) as f:
        reviewer_template = f.read()

    # Step A: Improve the post
    improve_prompt = reviewer_template.format(post=post_text)

    start = time.time()
    improved = llm_service.chat(
        improve_prompt,
        system=REVIEWER_SYSTEM,
        temperature=0.4,
        max_tokens=700,
    )

    # Step B: Score and give feedback
    score_prompt = f"""Rate this LinkedIn post on a scale of 1-10 across these dimensions:
- Hook strength (does line 1 demand attention?)
- Clarity (easy to read and understand?)
- Value (does it teach, inspire, or inform?)
- Engagement potential (will people comment or share?)
- Authenticity (does it feel human, not AI-generated?)

Post:
{improved}

Respond in this exact format:
HOOK: X/10
CLARITY: X/10
VALUE: X/10
ENGAGEMENT: X/10
AUTHENTICITY: X/10
OVERALL: X/10
ONE_LINE_FEEDBACK: [one sentence of the most important improvement made or remaining]"""

    scores_raw = llm_service.fast_chat(score_prompt, temperature=0.2, max_tokens=200)
    duration = int((time.time() - start) * 1000)

    # Parse scores
    scores = {}
    for line in scores_raw.strip().split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip()
            if key == "ONE_LINE_FEEDBACK":
                scores["feedback"] = val
            else:
                try:
                    scores[key.lower()] = float(val.split("/")[0].strip())
                except (ValueError, IndexError):
                    pass

    log_step(topic, "quality_reviewer", post_text[:500], improved[:500], duration)

    return {
        "improved_post": improved,
        "scores":        scores,
        "feedback":      scores.get("feedback", ""),
        "overall_score": scores.get("overall", 0.0),
    }


def assemble_final_post(post_text: str, hashtags: str) -> str:
    """Combine the reviewed post with hashtags into the final LinkedIn post."""
    post = post_text.strip()
    if hashtags:
        post = post + "\n\n" + hashtags
    return post
