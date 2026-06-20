"""
LinkedIn Agent — Main Pipeline Orchestrator

Flow:
  User Prompt
    ↓ Topic Analyzer Agent
    ↓ Research Agent
    ↓ Content Strategy Agent
    ↓ LinkedIn Post Writer Agent
    ↓ Hashtag Generator
    ↓ Quality/Grammar Reviewer
    ↓ Final LinkedIn Post
"""

from dataclasses import dataclass, field
from typing import Callable
import time

from dotenv import find_dotenv, load_dotenv
from services.llm_service import get_client

from agents.researcher import analyze_topic, research_topic
from agents.writer     import build_content_strategy, write_linkedin_post
from agents.hashtags   import generate_hashtags
from agents.reviewer   import review_post, assemble_final_post
from services.db_service import save_post
from services.visual_service import generate_visual_for_post, generate_visual

load_dotenv(find_dotenv())


def _get_groq_client():
    return get_client()


@dataclass
class PipelineResult:
    topic:            str      = ""
    tone:             str      = ""
    topic_analysis:   str      = ""
    research:         dict     = field(default_factory=dict)
    strategy:         str      = ""
    raw_post:         str      = ""
    hashtags:         str      = ""
    review:           dict     = field(default_factory=dict)
    final_post:       str      = ""
    post_id:          int      = 0
    total_duration_s: float    = 0.0
    visual_path:      str      = ""
    visual_type:      str      = ""
    error:            str      = ""


TONES = [
    "Thought Leadership",
    "Educational / How-To",
    "Inspirational",
    "Controversial / Hot Take",
    "Storytelling",
    "Data-Driven",
    "Conversational",
]

def run_pipeline(
    user_prompt: str,
    tone: str = "Thought Leadership",
    progress_callback: Callable[[str, int], None] | None = None,
) -> PipelineResult:
    """
    Run the full LinkedIn post generation pipeline.

    Args:
        user_prompt:       The topic/idea from the user.
        tone:              One of the TONES list.
        progress_callback: Optional fn(step_name, percent) for UI progress.

    Returns:
        PipelineResult with all intermediate outputs and the final post.
    """
    result = PipelineResult(topic=user_prompt, tone=tone)
    overall_start = time.time()

    def _progress(step: str, pct: int):
        if progress_callback:
            progress_callback(step, pct)

    try:
        # ── Step 1: Topic Analyzer ──────────────────────────────────────
        _progress("🔍 Analyzing topic...", 10)
        analysis = analyze_topic(user_prompt)
        result.topic_analysis = analysis["raw"]

        # ── Step 2: Research Agent ──────────────────────────────────────
        _progress("📰 Researching news and trends...", 25)
        research = research_topic(user_prompt, result.topic_analysis)
        result.research = research

        # ── Step 3: Content Strategy ────────────────────────────────────
        _progress("🎯 Building content strategy...", 45)
        strategy = build_content_strategy(
            topic=user_prompt,
            tone=tone,
            research_synthesis=research["synthesis"],
        )
        result.strategy = strategy

        # ── Step 4: Post Writer ─────────────────────────────────────────
        _progress("✍️  Writing LinkedIn post...", 60)
        raw_post = write_linkedin_post(
            topic=user_prompt,
            tone=tone,
            research=research["synthesis"],
            strategy=strategy,
        )
        result.raw_post = raw_post

        # ── Step 5: Hashtag Generator ───────────────────────────────────
        _progress("🏷️  Generating hashtags...", 75)
        hashtags = generate_hashtags(user_prompt, raw_post)
        result.hashtags = hashtags

        # ── Step 6: Quality Reviewer ────────────────────────────────────
        _progress("🔎 Reviewing and polishing...", 88)
        review = review_post(user_prompt, raw_post)
        result.review = review

        # ── Step 7: Assemble Final Post ─────────────────────────────────
        _progress("✅ Assembling final post...", 95)
        final = assemble_final_post(review["improved_post"], hashtags)
        result.final_post = final

        # ── Save to DB ──────────────────────────────────────────────────
        pipeline_snapshot = {
            "topic_analysis": result.topic_analysis,
            "research_synthesis": research["synthesis"],
            "strategy": strategy,
            "raw_post": raw_post,
            "hashtags": hashtags,
            "review_scores": review.get("scores", {}),
            "review_feedback": review.get("feedback", ""),
        }
        result.post_id = save_post(
            topic=user_prompt,
            final_post=final,
            hashtags=hashtags,
            tone=tone,
            pipeline=pipeline_snapshot,
        )

        # ── Step 8: Generate Visual ─────────────────────────────────────
        _progress("🎨 Generating visual...", 97)
        visual_result = generate_visual(
            post_text=result.final_post,
            llm_client=_get_groq_client(),
        )
        result.visual_path = visual_result.get("visual_path") or ""
        result.visual_type = visual_result.get("visual_type") or "none"

        result.total_duration_s = round(time.time() - overall_start, 1) 
        _progress("🎉 Done!", 100)    


    except Exception as e:
        result.error = str(e)
        _progress(f"❌ Error: {e}", 100)

    return result


if __name__ == "__main__":
    # Quick CLI test
    import sys
    topic = " ".join(sys.argv[1:]) or "The impact of AI agents on software development jobs in 2025"
    print(f"\n🚀 Running pipeline for: {topic}\n")

    def _cb(step, pct):
        print(f"  [{pct:3d}%] {step}")

    r = run_pipeline(topic, tone="Thought Leadership", progress_callback=_cb)

    if r.error:
        print(f"\n❌ Error: {r.error}")
    else:
        print(f"\n{'='*60}")
        print("📝 FINAL LINKEDIN POST")
        print("="*60)
        print(r.final_post)
        print(f"\n⏱  Total time: {r.total_duration_s}s | Post ID: {r.post_id}")
        print(f"📊 Score: {r.review.get('overall_score', 'N/A')}/10")