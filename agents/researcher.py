"""
Research Agent — combines Topic Analysis and Research steps.

Pipeline steps handled:
  1. Topic Analyzer  → extracts angle, audience, key themes
  2. Research Agent  → gathers and synthesizes news + Reddit context
"""

import time
from services import llm_service, news_service, reddit_service
from services.db_service import log_step


# ── Step 1: Topic Analyzer ──────────────────────────────────────────────────

TOPIC_ANALYZER_SYSTEM = """You are a strategic content analyst specializing in AI and technology topics for LinkedIn.
When given a topic or prompt, you identify:
- The most compelling angle for a LinkedIn professional audience
- The target audience persona
- 3-5 key themes or sub-topics to explore
- What makes this topic timely and relevant right now
Respond in a structured but concise format."""


def analyze_topic(user_prompt: str) -> dict:
    """
    Analyze the user's topic and return structured context.
    Returns: { angle, audience, themes, relevance, refined_topic }
    """
    prompt = f"""Analyze this LinkedIn post topic for a professional AI/tech audience:

Topic: "{user_prompt}"

Provide:
1. REFINED TOPIC: A sharper, more specific version of the topic
2. BEST ANGLE: The most compelling angle for LinkedIn (thought leadership, practical tips, trend analysis, cautionary tale, success story, etc.)
3. TARGET AUDIENCE: Who specifically will find this most valuable
4. KEY THEMES: 3-5 specific themes/sub-topics to cover
5. TIMELINESS: Why this matters RIGHT NOW (1-2 sentences)

Be concise and specific. No fluff."""

    start = time.time()
    result = llm_service.chat(prompt, system=TOPIC_ANALYZER_SYSTEM, temperature=0.5)
    duration = int((time.time() - start) * 1000)

    log_step(user_prompt, "topic_analyzer", user_prompt, result, duration)
    return {"raw": result, "original_topic": user_prompt}


# ── Step 2: Research Agent ──────────────────────────────────────────────────

RESEARCH_SYSTEM = """You are a research analyst who synthesizes news, trends, and community discussions 
into sharp, credible insights for LinkedIn content creation.
Focus on facts, numbers, and specific examples. Avoid vague generalities."""


def research_topic(topic: str, topic_analysis: str) -> dict:
    """
    Fetch real-time data and synthesize research for the topic.
    Returns: { news_articles, reddit_posts, synthesis }
    """
    # Fetch from free sources
    news = news_service.fetch_all_news(topic)
    reddit = reddit_service.fetch_tavily_results(topic, limit=8)

    news_text   = news_service.format_news_for_prompt(news)
    reddit_text = reddit_service.format_reddit_for_prompt(reddit)

    # Ask LLM to synthesize
    synthesis_prompt = f"""You are preparing research for a LinkedIn post about: "{topic}"

Topic Analysis Context:
{topic_analysis}

Recent News Headlines:
{news_text}

Reddit Discussions (community sentiment):
{reddit_text}

Synthesize the most relevant, credible, and interesting findings into:
1. TOP 3 KEY FACTS OR DATA POINTS (specific, citable)
2. CURRENT SENTIMENT (what people in the community are saying/feeling)
3. EMERGING TRENDS (what's new or changing)
4. BEST STORY HOOK (one surprising or counter-intuitive finding)

Keep it punchy and focused. This will be used to write a LinkedIn post."""

    start = time.time()
    synthesis = llm_service.chat(synthesis_prompt, system=RESEARCH_SYSTEM, temperature=0.4)
    duration = int((time.time() - start) * 1000)

    log_step(topic, "research_agent", topic_analysis, synthesis, duration)

    return {
        "news_articles": news,
        "reddit_posts":  reddit,
        "news_text":     news_text,
        "reddit_text":   reddit_text,
        "synthesis":     synthesis,
    }
