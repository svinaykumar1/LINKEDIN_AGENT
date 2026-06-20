"""
News Service — fetches recent AI/tech headlines from free sources.

Sources (all free, no key required unless noted):
  • Google News RSS
  • TechCrunch RSS
  • MIT Technology Review RSS
  • Hacker News top stories (JSON API)
  • NewsAPI.org (optional, free tier — 100 req/day)
"""

import os
import json
import requests
import feedparser
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

RSS_FEEDS = {
    "Google News AI":        "https://news.google.com/rss/search?q=artificial+intelligence&hl=en-US&gl=US&ceid=US:en",
    "TechCrunch":            "https://techcrunch.com/feed/",
    "MIT Tech Review":       "https://www.technologyreview.com/feed/",
    "VentureBeat AI":        "https://venturebeat.com/category/ai/feed/",
    "The Verge Tech":        "https://www.theverge.com/tech/rss/index.xml",
}

HN_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{}.json"


def _parse_rss(feed_url: str, limit: int = 5) -> list[dict]:
    """Parse an RSS feed and return a list of article dicts."""
    try:
        feed = feedparser.parse(feed_url)
        articles = []
        for entry in feed.entries[:limit]:
            articles.append({
                "title":   entry.get("title", ""),
                "summary": entry.get("summary", entry.get("description", ""))[:400],
                "url":     entry.get("link", ""),
                "source":  feed.feed.get("title", feed_url),
            })
        return articles
    except Exception:
        return []


def fetch_rss_news(topic: str, limit_per_feed: int = 3) -> list[dict]:
    """Fetch from all RSS feeds and filter by topic keywords."""
    keywords = topic.lower().split()
    all_articles: list[dict] = []

    for name, url in RSS_FEEDS.items():
        articles = _parse_rss(url, limit=10)
        for a in articles:
            text = (a["title"] + " " + a["summary"]).lower()
            if any(k in text for k in keywords) or not keywords:
                all_articles.append(a)
                if len(all_articles) >= limit_per_feed * len(RSS_FEEDS):
                    break

    # Deduplicate by title
    seen, unique = set(), []
    for a in all_articles:
        if a["title"] not in seen:
            seen.add(a["title"])
            unique.append(a)

    return unique[:15]


def fetch_hackernews(topic: str, limit: int = 5) -> list[dict]:
    """Fetch top Hacker News stories related to a topic."""
    try:
        ids = requests.get(HN_URL, timeout=5).json()[:50]
        articles = []
        for story_id in ids:
            item = requests.get(HN_ITEM.format(story_id), timeout=5).json()
            title = item.get("title", "")
            if any(k in title.lower() for k in topic.lower().split()):
                articles.append({
                    "title":   title,
                    "summary": f"HN score: {item.get('score', 0)} | Comments: {item.get('descendants', 0)}",
                    "url":     item.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
                    "source":  "Hacker News",
                })
            if len(articles) >= limit:
                break
        return articles
    except Exception:
        return []


def fetch_newsapi(topic: str, limit: int = 5) -> list[dict]:
    """Fetch from NewsAPI (optional). Requires NEWS_API_KEY env var."""
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        return []
    try:
        url = (
            f"https://newsapi.org/v2/everything"
            f"?q={requests.utils.quote(topic)}"
            f"&sortBy=publishedAt&pageSize={limit}&language=en"
            f"&apiKey={api_key}"
        )
        data = requests.get(url, timeout=5).json()
        articles = []
        for art in data.get("articles", []):
            articles.append({
                "title":   art.get("title", ""),
                "summary": art.get("description", "")[:400],
                "url":     art.get("url", ""),
                "source":  art.get("source", {}).get("name", "NewsAPI"),
            })
        return articles
    except Exception:
        return []


def fetch_all_news(topic: str) -> list[dict]:
    """Aggregate news from all available free sources."""
    results = []
    results.extend(fetch_rss_news(topic, limit_per_feed=3))
    results.extend(fetch_hackernews(topic, limit=5))
    results.extend(fetch_newsapi(topic, limit=5))

    # Final dedup
    seen, unique = set(), []
    for a in results:
        key = a["title"].strip().lower()
        if key and key not in seen:
            seen.add(key)
            unique.append(a)

    return unique[:20]


def format_news_for_prompt(articles: list[dict]) -> str:
    """Format articles list into a compact string for LLM prompts."""
    if not articles:
        return "No recent news found. Use general knowledge."
    lines = []
    for i, a in enumerate(articles, 1):
        lines.append(f"{i}. [{a['source']}] {a['title']}")
        if a["summary"]:
            lines.append(f"   {a['summary'][:200]}")
    return "\n".join(lines)
