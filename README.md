# 🚀 LinkedIn AI Post Agent

A multi-agent pipeline that generates viral LinkedIn posts on any AI/tech topic using **100% free APIs**.

## Architecture

```
User Prompt
    ↓  Topic Analyzer Agent
    ↓  Research Agent          ← RSS + HN + Reddit (live data)
    ↓  Content Strategy Agent
    ↓  LinkedIn Post Writer
    ↓  Hashtag Generator
    ↓  Quality/Grammar Reviewer
    ↓  Final LinkedIn Post
```

## Quick Start

### 1. Clone & Install
```bash
git clone <your-repo>
cd linkedin-agent
pip install -r requirements.txt
```

### 2. Get a Free Groq API Key
1. Go to https://console.groq.com
2. Sign up (free, no credit card)
3. Create an API key

### 3. Configure Environment
```bash
cp .env.example .env
```
Edit `.env`:
```
GROQ_API_KEY=gsk_your_key_here
```

### 4. Run the App
```bash
streamlit run ui/streamlit_app.py
```

## Optional: More Data Sources

### Reddit (improves research quality)
1. Go to https://reddit.com/prefs/apps
2. Create a "script" app (free)
3. Add to `.env`:
```
REDDIT_CLIENT_ID=your_id
REDDIT_CLIENT_SECRET=your_secret
```

### NewsAPI (100 requests/day free)
1. Sign up at https://newsapi.org
2. Add to `.env`:
```
NEWS_API_KEY=your_key
```

## CLI Usage
```bash
python app.py "Why AI agents will replace software engineers by 2026"
```

## Project Structure
```
linkedin-agent/
├── app.py                  # Main pipeline orchestrator
├── agents/
│   ├── researcher.py       # Steps 1-2: Topic Analyzer + Research
│   ├── writer.py           # Steps 3-4: Strategy + Post Writer
│   ├── hashtags.py         # Step 5: Hashtag Generator
│   └── reviewer.py         # Step 6-7: Quality Reviewer + Assembly
├── services/
│   ├── llm_service.py      # Groq API wrapper
│   ├── news_service.py     # RSS + HN + NewsAPI
│   ├── reddit_service.py   # Reddit JSON API
│   └── db_service.py       # SQLite storage
├── prompts/
│   ├── linkedin_prompt.txt # Writer system prompt
│   └── reviewer_prompt.txt # Reviewer instructions
├── ui/
│   └── streamlit_app.py    # Full Streamlit UI
└── db/
    └── posts.db            # Auto-created SQLite database
```

## Free Resources
| Service | What it provides | Limit |
|---------|-----------------|-------|
| Groq LLaMA-3.3-70B | LLM completions | ~14,400 req/day |
| Google News RSS | Headlines | Unlimited |
| TechCrunch RSS | Tech news | Unlimited |
| Hacker News API | Dev community | Unlimited |
| Reddit JSON API | Discussions | ~60 req/min |
| NewsAPI.org | News search | 100/day (free) |
