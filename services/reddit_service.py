"""
Tavily Search Service — replaces Reddit for research.
Get free API key at https://tavily.com
"""

import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

def fetch_tavily_results(topic: str, limit: int = 8) -> list[dict]:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return []
    
    client = TavilyClient(api_key=api_key)
    response = client.search(
        query=topic[:200],  # Truncate to 200 chars for better search results
        search_depth="advanced",
        max_results=limit,
    )
    
    posts = []
    for r in response.get("results", []):
        posts.append({
            "title":     r.get("title", ""),
            "summary":   r.get("content", "")[:300],
            "url":       r.get("url", ""),
            "subreddit": r.get("source", "web"),
            "score":     0,
            "comments":  0,
        })
    return posts


def format_reddit_for_prompt(posts: list[dict]) -> str:
    if not posts:
        return "No web research found."
    lines = []
    for i, p in enumerate(posts, 1):
        lines.append(f"{i}. [{p['subreddit']}] {p['title']}")
        if p["summary"]:
            lines.append(f"   {p['summary'][:200]}")
    return "\n".join(lines)