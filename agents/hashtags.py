"""
Hashtag Generator Agent — Step 5 in the pipeline.

Generates optimized LinkedIn hashtags:
  - Mix of high-volume and niche hashtags
  - Relevant to topic and audience
  - LinkedIn best practice: 3-5 hashtags (not 30 like Instagram)
"""

import time
from services import llm_service
from services.db_service import log_step

HASHTAG_SYSTEM = """You are a LinkedIn SEO and hashtag specialist.
You know which hashtags drive reach, which are oversaturated, and how to mix broad + niche tags effectively.
LinkedIn best practice: 3-5 targeted hashtags per post."""

# Curated seed hashtags by category
AI_HASHTAGS = [
    "#AI", "#ArtificialIntelligence", "#MachineLearning", "#DeepLearning",
    "#GenerativeAI", "#LLM", "#ChatGPT", "#OpenAI", "#AITools",
    "#NaturalLanguageProcessing", "#ComputerVision", "#MLOps",
]

TECH_HASHTAGS = [
    "#Technology", "#TechTrends", "#Innovation", "#DigitalTransformation",
    "#SoftwareDevelopment", "#DataScience", "#CloudComputing", "#Automation",
    "#FutureTech", "#Python", "#DataEngineering",
]

PROFESSIONAL_HASHTAGS = [
    "#Leadership", "#CareerGrowth", "#ProductivityTips", "#ThoughtLeadership",
    "#ProfessionalDevelopment", "#Startups", "#Entrepreneurship", "#LinkedInTips",
]


def generate_hashtags(topic: str, post_text: str) -> str:
    """
    Generate 5-7 optimized hashtags for the LinkedIn post.
    Returns: string of hashtags separated by spaces
    """
    prompt = f"""Generate exactly 5 LinkedIn hashtags for this post.

Topic: {topic}

Post excerpt:
{post_text[:400]}

Available hashtag categories for reference (pick/adapt from these or create better ones):
- AI/ML: {', '.join(AI_HASHTAGS[:8])}
- Tech: {', '.join(TECH_HASHTAGS[:8])}
- Professional: {', '.join(PROFESSIONAL_HASHTAGS[:5])}

Rules:
1. Return ONLY the hashtags, space-separated, each starting with #
2. Mix: 2 broad high-volume + 2 niche specific + 1 trending/unique
3. No explanation, no numbering — just the hashtags on one line
4. Make at least 1 hashtag very specific to the exact topic

Example output: #AI #MachineLearning #LLMOps #GenerativeAI #TechLeadership"""

    start = time.time()
    result = llm_service.fast_chat(prompt, system=HASHTAG_SYSTEM, temperature=0.3, max_tokens=100)
    duration = int((time.time() - start) * 1000)

    # Clean: ensure all words start with #
    tags = []
    for word in result.strip().split():
        word = word.strip(".,\n")
        if word and not word.startswith("#"):
            word = "#" + word
        if word.startswith("#") and len(word) > 1:
            tags.append(word)

    hashtag_str = " ".join(tags[:7])  # Cap at 7
    log_step(topic, "hashtag_generator", post_text[:300], hashtag_str, duration)
    return hashtag_str
