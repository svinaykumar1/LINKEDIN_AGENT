"""
LinkedIn Agent — Streamlit UI (with Visual Generation + LinkedIn Posting)

Run with:  streamlit run ui/streamlit_app.py
"""

import sys
import os
import json
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from app import run_pipeline, TONES
from services.db_service import get_recent_posts

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LinkedIn AI Post Agent",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; }

.main { background: #0a0a0f; }
[data-testid="stSidebar"] { background: #111118 !important; border-right: 1px solid #1e1e2e; }

.stButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    color: white; border: none; border-radius: 10px;
    padding: 0.6rem 2rem; font-weight: 600; font-size: 1rem;
    font-family: 'Space Grotesk', sans-serif;
    transition: all 0.2s; box-shadow: 0 4px 20px rgba(99,102,241,0.35);
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 28px rgba(99,102,241,0.5); }

.pipeline-step {
    background: #14141f; border: 1px solid #1e1e30;
    border-radius: 12px; padding: 1rem 1.2rem; margin: 0.4rem 0;
    border-left: 3px solid #6366f1;
}
.pipeline-step.active { border-left-color: #22d3ee; background: #0d1929; animation: pulse 1.5s infinite; }
.pipeline-step.done   { border-left-color: #22c55e; }
.pipeline-step.error  { border-left-color: #ef4444; }

@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.7} }

.final-post-box {
    background: #ffffff; color: #1a1a2e;
    border-radius: 16px; padding: 2rem;
    font-family: 'Inter', sans-serif; font-size: 0.95rem;
    line-height: 1.7; white-space: pre-wrap;
    box-shadow: 0 20px 60px rgba(0,0,0,0.4);
}

.score-chip {
    display: inline-block; background: #1e1e30;
    border: 1px solid #2e2e45; border-radius: 8px;
    padding: 0.3rem 0.8rem; margin: 0.2rem;
    font-size: 0.82rem; color: #a5b4fc;
    font-family: 'Space Grotesk', sans-serif;
}
.score-chip.high { border-color: #22c55e; color: #86efac; }
.score-chip.mid  { border-color: #f59e0b; color: #fcd34d; }
.score-chip.low  { border-color: #ef4444; color: #fca5a5; }

.hashtag-pill {
    display: inline-block; background: #1e2d4a;
    border: 1px solid #2563eb; border-radius: 20px;
    padding: 0.25rem 0.75rem; margin: 0.2rem;
    color: #60a5fa; font-size: 0.85rem; font-weight: 500;
}

.news-card {
    background: #14141f; border: 1px solid #1e1e30;
    border-radius: 10px; padding: 0.75rem 1rem; margin: 0.3rem 0;
    font-size: 0.83rem; color: #94a3b8;
}
.news-card a { color: #818cf8; text-decoration: none; }
.news-card a:hover { color: #a5b4fc; text-decoration: underline; }

.metric-card {
    background: #14141f; border: 1px solid #1e1e30;
    border-radius: 12px; padding: 1rem; text-align: center;
}
.metric-card .metric-val {
    font-size: 2rem; font-weight: 700;
    font-family: 'Space Grotesk', sans-serif; color: #a5b4fc;
}
.metric-card .metric-label { font-size: 0.75rem; color: #64748b; margin-top: 0.2rem; }

.history-item {
    background: #14141f; border: 1px solid #1e1e30;
    border-radius: 10px; padding: 0.8rem 1rem; margin: 0.3rem 0;
    cursor: pointer; transition: border-color 0.2s;
}
.history-item:hover { border-color: #6366f1; }

.badge {
    display: inline-block; padding: 0.15rem 0.6rem;
    border-radius: 20px; font-size: 0.72rem; font-weight: 600;
    font-family: 'Space Grotesk', sans-serif;
}
.badge-tone { background: #1e1e45; color: #818cf8; }

.visual-box {
    background: #14141f; border: 1px solid #1e1e30;
    border-radius: 16px; padding: 1.2rem;
    margin: 1rem 0;
}
.visual-type-badge {
    display: inline-block; background: #1e1e45;
    border: 1px solid #6366f1; border-radius: 6px;
    padding: 0.2rem 0.7rem; font-size: 0.78rem;
    color: #a5b4fc; font-family: 'Space Grotesk', sans-serif;
    margin-bottom: 0.5rem;
}
.linkedin-post-btn > button {
    background: linear-gradient(135deg, #0A66C2 0%, #0077B5 100%) !important;
    box-shadow: 0 4px 20px rgba(10,102,194,0.4) !important;
}
.post-success-box {
    background: #0d2b1a; border: 1px solid #22c55e;
    border-radius: 12px; padding: 1rem 1.5rem; margin: 0.5rem 0;
    color: #86efac;
}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🚀 LinkedIn AI Agent")
    st.markdown("<small style='color:#64748b'>Powered by Groq LLaMA-3.3-70B</small>", unsafe_allow_html=True)
    st.divider()

    st.markdown("### ⚙️ Settings")
    tone = st.selectbox("Post Tone", TONES, index=0)

    st.markdown("**Visual Style**")
    visual_palette = st.selectbox(
        "Visual Palette",
        ["dark_tech", "linkedin_blue"],
        format_func=lambda x: "🌑 Dark Tech" if x == "dark_tech" else "🔵 LinkedIn Blue",
    )

    st.markdown("**Generate Visual**")
    #generate_visual = st.checkbox("Auto-generate diagram/infographic", value=True)
    should_generate_visual = st.checkbox("Auto-generate diagram/infographic", value=True)

    st.markdown("---")
    st.markdown("### 📚 Recent Posts")

    try:
        history = get_recent_posts(limit=8)
        if history:
            for post in history:
                score_text = ""
                try:
                    pipeline = json.loads(post.get("pipeline") or "{}")
                    scores   = pipeline.get("review_scores", {})
                    overall  = scores.get("overall", 0)
                    if overall:
                        score_text = f" · ⭐{overall}/10"
                except Exception:
                    pass
                label = post["topic"][:32] + ("…" if len(post["topic"]) > 32 else "")
                if st.button(f"📄 {label}{score_text}", key=f"hist_{post['id']}", use_container_width=True):
                    st.session_state["history_post"] = post
        else:
            st.markdown("<small style='color:#64748b'>No posts yet.</small>", unsafe_allow_html=True)
    except Exception as e:
        st.markdown(f"<small style='color:#ef4444'>DB: {e}</small>", unsafe_allow_html=True)

    st.divider()
    st.markdown("""
<small style='color:#64748b'>
<b>Free APIs used:</b><br>
🟢 Groq (LLM)<br>
🟢 Google News RSS<br>
🟢 TechCrunch RSS<br>
🟢 Hacker News API<br>
🟢 Tavily / Reddit API<br>
🟡 NewsAPI (optional)
</small>""", unsafe_allow_html=True)


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_generate, tab_history, tab_about = st.tabs(["✨ Generate Post", "📋 History", "ℹ️ About"])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — Generate
# ════════════════════════════════════════════════════════════════════════════
with tab_generate:
    st.markdown("## ✨ Generate LinkedIn Post")
    st.markdown("<p style='color:#64748b'>Enter any AI/tech topic — the 7-step agent pipeline crafts a viral post + visual diagram.</p>", unsafe_allow_html=True)

    # ── Input Row ────────────────────────────────────────────────────────────
    col_input, col_example = st.columns([3, 1])
    with col_input:
        user_prompt = st.text_area(
            "Topic",
            placeholder=(
                "e.g.  'How AI agents are replacing junior developers in 2025'\n"
                "       'The hidden risks of using LLMs in production'\n"
                "       'Why RAG is dying and what comes next'"
            ),
            height=110,
            label_visibility="collapsed",
        )
    with col_example:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Quick topics:**")
        examples = [
            "AI agents replacing devs",
            "Prompt engineering is dead",
            "Open source LLMs vs GPT-4",
            "RAG vs Fine-tuning",
        ]
        for ex in examples:
            if st.button(f"💡 {ex}", key=f"ex_{ex}", use_container_width=True):
                st.session_state["quick_topic"] = ex

    if "quick_topic" in st.session_state:
        user_prompt = st.session_state.pop("quick_topic")

    generate_btn = st.button("🚀 Generate LinkedIn Post", use_container_width=False)

    # ── Pipeline visualization placeholders ──────────────────────────────────
    pipeline_placeholder = st.empty()
    result_placeholder   = st.empty()

    PIPELINE_STEPS = [
        ("🔍 Topic Analyzer",     "Extracting angle, audience, and key themes"),
        ("📰 Research Agent",     "Fetching news, trends, and synthesizing insights"),
        ("🎯 Content Strategy",   "Choosing format, tone, narrative arc"),
        ("✍️  Post Writer",        "Drafting the LinkedIn post"),
        ("🏷️  Hashtag Generator",  "Selecting 5 optimized hashtags"),
        ("🔎 Quality Reviewer",   "Polishing grammar, hook, and flow"),
        ("🎨 Visual Generator",   "Creating diagram / infographic"),
        ("✅ Final Assembly",      "Combining post + hashtags + visual"),
    ]

    def render_pipeline(current_step: int, status: str = "running") -> str:
        html = "<div style='margin:1rem 0'>"
        for i, (name, desc) in enumerate(PIPELINE_STEPS):
            if i < current_step:
                cls, icon = "done", "✅"
            elif i == current_step:
                if status == "running":
                    cls, icon = "active", "⏳"
                elif status == "done":
                    cls, icon = "done", "✅"
                else:
                    cls, icon = "error", "❌"
            else:
                cls, icon = "", "○"
            html += (
                f"<div class='pipeline-step {cls}'>"
                f"<span style='font-family:Space Grotesk;font-weight:600;color:#e2e8f0'>{icon} {name}</span>"
                f"<span style='color:#475569;font-size:0.8rem;margin-left:0.5rem'>— {desc}</span>"
                f"</div>"
            )
        html += "</div>"
        return html

    # ── Run pipeline ─────────────────────────────────────────────────────────
    if generate_btn and user_prompt.strip():
        current_step = [0]

        def progress_cb(step_name: str, pct: int):
            idx = min(int(pct / 100 * len(PIPELINE_STEPS)), len(PIPELINE_STEPS) - 1)
            current_step[0] = idx
            pipeline_placeholder.markdown(render_pipeline(idx, "running"), unsafe_allow_html=True)

        pipeline_placeholder.markdown(render_pipeline(0, "running"), unsafe_allow_html=True)

        with st.spinner(""):
            result = run_pipeline(
                user_prompt.strip(),
                tone=tone,
                progress_callback=progress_cb,
            )

        # ── Error state ───────────────────────────────────────────────────
        if result.error:
            pipeline_placeholder.markdown(
                render_pipeline(current_step[0], "error"), unsafe_allow_html=True
            )
            st.error(f"Pipeline failed: {result.error}")

        # ── Success state ─────────────────────────────────────────────────
        else:
            pipeline_placeholder.markdown(
                render_pipeline(len(PIPELINE_STEPS) - 1, "done"), unsafe_allow_html=True
            )
            st.success(f"✅ Post generated in {result.total_duration_s}s · Saved as Post #{result.post_id}")

            # ── Quality scores ────────────────────────────────────────────
            scores = result.review.get("scores", {})
            m1, m2, m3, m4, m5 = st.columns(5)

            def _score_col(col, label, key):
                val = scores.get(key, 0)
                color = "#86efac" if val >= 8 else "#fcd34d" if val >= 6 else "#fca5a5"
                col.markdown(
                    f"<div class='metric-card'>"
                    f"<div class='metric-val' style='color:{color}'>{val:.1f}</div>"
                    f"<div class='metric-label'>{label}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

            _score_col(m1, "Hook",       "hook")
            _score_col(m2, "Clarity",    "clarity")
            _score_col(m3, "Value",      "value")
            _score_col(m4, "Engagement", "engagement")
            _score_col(m5, "Overall",    "overall")

            if result.review.get("feedback"):
                st.info(f"💡 Reviewer note: {result.review['feedback']}")

            st.markdown("---")

            # ── Two-column layout: Post (left) + Visual (right) ───────────
            col_post, col_visual = st.columns([3, 2])

            with col_post:
                st.markdown("### 📝 Your LinkedIn Post")
                st.markdown(
                    f"<div class='final-post-box'>{result.final_post}</div>",
                    unsafe_allow_html=True,
                )

                # Copy-friendly code block
                with st.expander("📋 Copy post text"):
                    st.code(result.final_post, language=None)

                # Hashtags
                st.markdown("### 🏷️ Hashtags")
                hashtag_html = " ".join(
                    f"<span class='hashtag-pill'>{h}</span>"
                    for h in result.hashtags.split()
                )
                st.markdown(hashtag_html, unsafe_allow_html=True)

            # ── Visual block ──────────────────────────────────────────────
            with col_visual:
                st.markdown("### 🎨 Visual Diagram")

                # Generate visual (or use cached from pipeline if visual_path exists)
                visual_path = getattr(result, "visual_path", "")

                if should_generate_visual and not visual_path:
                    with st.spinner("Generating visual..."):
                        try:
                            from services.visual_service import generate_visual_for_post
                            visual_path = generate_visual_for_post(
                                post_text=result.final_post,
                                topic=result.topic,
                                visual_type="auto",
                                palette=visual_palette,
                                post_id=result.post_id,
                            )
                        except ImportError:
                            st.warning("visual_service.py not found. Add it to services/.")
                            visual_path = None
                        except Exception as e:
                            st.warning(f"Visual generation failed: {e}")
                            visual_path = None

                if visual_path and os.path.exists(visual_path):
                    st.markdown(
                        f"<div class='visual-type-badge'>Auto-detected: "
                        f"{os.path.basename(visual_path).split('_')[2] if '_' in os.path.basename(visual_path) else 'diagram'}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    st.image(visual_path, use_column_width=True)

                    # Regenerate with different palette
                    regen_col, dl_col = st.columns(2)
                    with regen_col:
                        new_palette = st.selectbox(
                            "Palette",
                            ["dark_tech", "linkedin_blue"],
                            key="regen_palette",
                            format_func=lambda x: "🌑 Dark" if x == "dark_tech" else "🔵 Blue",
                            label_visibility="collapsed",
                        )
                        if st.button("🔄 Regenerate", use_container_width=True):
                            with st.spinner("Regenerating..."):
                                try:
                                    from services.visual_service import generate_visual_for_post
                                    new_path = generate_visual_for_post(
                                        post_text=result.final_post,
                                        topic=result.topic,
                                        visual_type="auto",
                                        palette=new_palette,
                                        post_id=result.post_id,
                                    )
                                    if new_path and os.path.exists(new_path):
                                        visual_path = new_path
                                        st.image(new_path, use_column_width=True)
                                except Exception as e:
                                    st.error(f"Regeneration failed: {e}")

                    with dl_col:
                        with open(visual_path, "rb") as f:
                            st.download_button(
                                "⬇️ Download",
                                f.read(),
                                file_name="linkedin_visual.png",
                                mime="image/png",
                                use_container_width=True,
                            )

                elif should_generate_visual:
                    st.info("Visual could not be generated. Install matplotlib and Pillow:\n```\npip install matplotlib pillow\n```")
                else:
                    st.markdown(
                        "<div style='color:#475569;font-size:0.9rem;padding:1rem'>"
                        "Enable 'Auto-generate diagram' in the sidebar to create a visual."
                        "</div>",
                        unsafe_allow_html=True,
                    )

            st.markdown("---")

            # ── Post to LinkedIn ──────────────────────────────────────────
            st.markdown("### 📤 Post to LinkedIn")

            li_token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
            if not li_token:
                st.warning(
                    "No LinkedIn access token found. Add `LINKEDIN_ACCESS_TOKEN` to your `.env` file. "
                    "See the About tab for setup instructions."
                )
            else:
                post_col, preview_col = st.columns([1, 2])
                with post_col:
                    include_visual = st.checkbox(
                        "Attach visual image",
                        value=bool(visual_path and os.path.exists(visual_path or "")),
                        disabled=not bool(visual_path and os.path.exists(visual_path or "")),
                    )
                    st.markdown("<div class='linkedin-post-btn'>", unsafe_allow_html=True)
                    post_btn = st.button("🔗 Post to LinkedIn", use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)

                with preview_col:
                    char_count = len(result.final_post)
                    color = "#86efac" if char_count < 1300 else "#fcd34d" if char_count < 2000 else "#fca5a5"
                    st.markdown(
                        f"<div style='color:{color};font-size:0.85rem'>"
                        f"📏 {char_count} characters "
                        f"({'✅ Good length' if char_count < 1300 else '⚠️ Getting long' if char_count < 2000 else '❌ Too long'})"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

                if post_btn:
                    with st.spinner("Posting to LinkedIn..."):
                        try:
                            from services.linkedin_service import (
                                post_to_linkedin,
                                post_to_linkedin_with_image,
                            )
                            if include_visual and visual_path and os.path.exists(visual_path):
                                li_result = post_to_linkedin_with_image(
                                    post_text=result.final_post,
                                    image_path=visual_path,
                                    access_token=li_token,
                                )
                            else:
                                li_result = post_to_linkedin(
                                    post_text=result.final_post,
                                    access_token=li_token,
                                )

                            if li_result.get("success"):
                                st.markdown(
                                    f"<div class='post-success-box'>"
                                    f"✅ <b>Posted successfully!</b><br>"
                                    f"<a href='{li_result.get('url', '#')}' target='_blank' style='color:#86efac'>"
                                    f"View on LinkedIn →</a>"
                                    f"</div>",
                                    unsafe_allow_html=True,
                                )
                            else:
                                st.error(f"Post failed: {li_result.get('error', 'Unknown error')}")
                        except ImportError:
                            st.error("linkedin_service.py not found. Add it to services/.")
                        except Exception as e:
                            st.error(f"LinkedIn posting error: {e}")

            st.markdown("---")

            # ── Pipeline deep dive ────────────────────────────────────────
            with st.expander("🔬 Pipeline Deep Dive"):
                sub_tabs = st.tabs(["📊 Topic Analysis", "📰 Research", "🎯 Strategy", "📝 Raw Draft"])

                with sub_tabs[0]:
                    st.markdown(f"```\n{result.topic_analysis}\n```")

                with sub_tabs[1]:
                    col_n, col_r = st.columns(2)
                    with col_n:
                        st.markdown("**📰 News Articles**")
                        for art in result.research.get("news_articles", [])[:8]:
                            st.markdown(
                                f"<div class='news-card'>"
                                f"<b><a href='{art['url']}' target='_blank'>{art['title']}</a></b><br>"
                                f"<small>{art['source']}</small><br>"
                                f"{art['summary'][:120]}…"
                                f"</div>",
                                unsafe_allow_html=True,
                            )
                    with col_r:
                        st.markdown("**💬 Web / Reddit Research**")
                        for rpost in result.research.get("reddit_posts", [])[:5]:
                            st.markdown(
                                f"<div class='news-card'>"
                                f"<b><a href='{rpost['url']}' target='_blank'>{rpost['title']}</a></b><br>"
                                f"<small>{rpost.get('subreddit', 'web')} · ↑{rpost.get('score', 0)}</small>"
                                f"</div>",
                                unsafe_allow_html=True,
                            )
                    st.markdown("**🔬 Research Synthesis**")
                    st.markdown(f"```\n{result.research.get('synthesis', '')}\n```")

                with sub_tabs[2]:
                    st.markdown(f"```\n{result.strategy}\n```")

                with sub_tabs[3]:
                    st.text_area("Raw draft (before review)", result.raw_post, height=300)

    elif generate_btn:
        st.warning("Please enter a topic or prompt.")

    # ── History recall from sidebar ───────────────────────────────────────────
    if "history_post" in st.session_state:
        hp = st.session_state.pop("history_post")
        st.markdown("---")
        st.markdown(f"### 📄 Recalled Post: *{hp['topic']}*")
        st.markdown(
            f"<div class='final-post-box'>{hp['final_post']}</div>",
            unsafe_allow_html=True,
        )
        try:
            pipeline = json.loads(hp.get("pipeline") or "{}")
            scores   = pipeline.get("review_scores", {})
            if scores:
                chips = " ".join(
                    f"<span class='score-chip {'high' if v >= 8 else 'mid' if v >= 6 else 'low'}'>"
                    f"{k.title()}: {v}/10</span>"
                    for k, v in scores.items() if isinstance(v, (int, float))
                )
                st.markdown(chips, unsafe_allow_html=True)
        except Exception:
            pass


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — History
# ════════════════════════════════════════════════════════════════════════════
with tab_history:
    st.markdown("## 📋 Post History")
    try:
        posts = get_recent_posts(limit=30)
        if not posts:
            st.info("No posts generated yet. Go to **Generate Post** to create your first one!")
        else:
            for p in posts:
                try:
                    pipeline = json.loads(p.get("pipeline") or "{}")
                    scores   = pipeline.get("review_scores", {})
                    overall  = scores.get("overall", "–")
                except Exception:
                    overall = "–"

                with st.expander(f"#{p['id']} · {p['topic'][:60]} · ⭐{overall} · {p['created_at'][:16]}"):
                    col_l, col_r = st.columns([3, 1])
                    with col_l:
                        st.markdown(
                            f"<div class='final-post-box' style='font-size:0.88rem'>{p['final_post']}</div>",
                            unsafe_allow_html=True,
                        )
                    with col_r:
                        st.markdown(f"**Tone:** {p.get('tone', '–')}")
                        st.markdown("**Hashtags:**")
                        st.markdown(p.get("hashtags", ""))
                        if isinstance(overall, (int, float)):
                            st.metric("Overall Score", f"{overall}/10")

                        # Check for saved visual
                        visual_dir = os.path.join(
                            os.path.dirname(__file__), "..", "db", "visuals"
                        )
                        visuals = []
                        if os.path.exists(visual_dir):
                            visuals = [
                                f for f in os.listdir(visual_dir)
                                if f.startswith(f"visual_{p['id']}_")
                            ]
                        if visuals:
                            vpath = os.path.join(visual_dir, visuals[-1])
                            st.markdown("**Visual:**")
                            st.image(vpath, use_column_width=True)
    except Exception as e:
        st.error(f"Could not load history: {e}")


# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — About
# ════════════════════════════════════════════════════════════════════════════
with tab_about:
    st.markdown("## ℹ️ About LinkedIn AI Agent")
    st.markdown("""
This app uses an **8-step multi-agent pipeline** to generate high-quality LinkedIn posts with visual diagrams.

### 🏗️ Pipeline Architecture

```
User Prompt
    ↓
[1] Topic Analyzer Agent     — Extracts angle, audience, themes, timeliness
    ↓
[2] Research Agent           — Fetches live news + web/Reddit discussions
    ↓
[3] Content Strategy Agent   — Chooses format, narrative arc, emotional hook
    ↓
[4] LinkedIn Post Writer     — Drafts the post using strategy + research
    ↓
[5] Hashtag Generator        — Selects 5 optimized hashtags (broad + niche mix)
    ↓
[6] Quality/Grammar Reviewer — Polishes the post, scores across 5 dimensions
    ↓
[7] Visual Generator         — Auto-generates process flow / stats / comparison / timeline
    ↓
[8] Final Assembly           — Post + Hashtags + Visual → ready to publish
```

### 🆓 Free Resources Used

| Service | Purpose | Cost |
|---------|---------|------|
| [Groq](https://console.groq.com) | LLM API (LLaMA-3.3-70B) | Free |
| Google News RSS | Tech headlines | Free |
| TechCrunch / MIT Tech Review RSS | Tech news | Free |
| Hacker News API | Dev community trends | Free |
| Tavily / Reddit JSON API | Web research | Free |
| NewsAPI.org | Additional news | Free (100/day) |
| matplotlib + Pillow | Visual generation | Free |
| SQLite | Post storage | Free |
| Streamlit | UI | Free |

### 🔗 LinkedIn API Setup

1. Create app at https://www.linkedin.com/developers/apps
2. Enable **Share on LinkedIn** + **Sign In with LinkedIn** products
3. Run `python get_linkedin_token.py` to get your access token
4. Add to `.env`:
```
LINKEDIN_CLIENT_ID=your_id
LINKEDIN_CLIENT_SECRET=your_secret
LINKEDIN_ACCESS_TOKEN=your_token
```

### 🚀 Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add GROQ_API_KEY to .env
streamlit run ui/streamlit_app.py
```
""")