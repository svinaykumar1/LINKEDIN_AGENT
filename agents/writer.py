"""
Writer Agent — handles two pipeline steps:
  3. Content Strategy Agent  → choose structure, tone, narrative arc
  4. LinkedIn Post Writer    → generate the actual post
"""

import time
import os
from services import llm_service
from services.db_service import log_step


# ── Step 3: Content Strategy Agent ─────────────────────────────────────────

STRATEGY_SYSTEM = """You are a LinkedIn content strategist who has helped hundreds of AI/tech professionals 
build strong personal brands. You craft content blueprints that maximize reach, engagement, and credibility."""


def build_content_strategy(topic: str, tone: str, research_synthesis: str) -> str:
    """
    Generate a content strategy blueprint for the LinkedIn post.
    Returns: strategy string
    """
    prompt = f"""Create a content strategy blueprint for a LinkedIn post.

Topic: {topic}
Desired Tone: {tone}
Research Synthesis:
{research_synthesis}

Define:
1. POST FORMAT: Choose from (Story arc, List-based, Contrarian take, Hot take + explanation, Before/After, Myth vs Reality, Lessons learned)
2. HOOK TYPE: (Shocking stat, Bold claim, Relatable pain point, Counter-intuitive statement, Question)
3. NARRATIVE ARC: Briefly describe the 3-act flow (Setup → Conflict/Insight → Resolution/CTA)
4. EMOTIONAL TRIGGER: What emotion should the reader feel? (Curiosity, FOMO, Inspiration, Validation, Urgency)
5. KEY MESSAGE: One sentence — the single most important takeaway

Be specific and actionable. This blueprint will guide the post writer."""

    start = time.time()
    result = llm_service.chat(prompt, system=STRATEGY_SYSTEM, temperature=0.6)
    duration = int((time.time() - start) * 1000)

    log_step(topic, "content_strategy", research_synthesis[:500], result, duration)
    return result


# ── Step 4: LinkedIn Post Writer ────────────────────────────────────────────

WRITER_SYSTEM = """You are a top-tier LinkedIn ghostwriter for AI and tech thought leaders.
Your posts consistently get 500+ reactions and hundreds of comments.
You write in a direct, human, slightly bold voice — never corporate, never boring."""


def write_linkedin_post(
    topic: str,
    tone: str,
    research: str,
    strategy: str,
) -> str:
    """
    Write the LinkedIn post using the research and strategy.
    Returns: raw post text (no hashtags yet)
    """
    # Load prompt template
    template_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "linkedin_prompt.txt")
    with open(template_path) as f:
        template = f.read()

    system_prompt = template.format(
        tone=tone,
        topic=topic,
        research=research,
        strategy=strategy,
    )

    user_prompt = f"""Write a compelling LinkedIn post about: {topic}

Use the strategy blueprint and research provided.
Remember: hook → context → insight → CTA
No hashtags. No markdown. Pure text with line breaks.
Tone: {tone}"""

    start = time.time()
    post = llm_service.chat(user_prompt, system=system_prompt, temperature=0.75, max_tokens=600)
    duration = int((time.time() - start) * 1000)

    log_step(topic, "post_writer", strategy[:500], post, duration)
    return post
