"""
Signal Room — a control-room UI for the multi-agent research pipeline.

Drop this file into the project root (next to tools.py / agents.py / pipeline.py)
and run:

    streamlit run app.py
"""

import os
import re
import html
import time
import streamlit as st

from agents import (
    build_search_agent,
    build_readere_agent,
    writer_chain,
    critic_chain,
)
from config import GROQ_API_KEY, TAVILY_API_KEY

# --------------------------------------------------------------------------- #
# Page config
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="Signal Room · Research Pipeline",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- #
# Design tokens
# --------------------------------------------------------------------------- #
# Background   #0B0D12   Surface      #12151C   Surface-alt  #181C2500
# Border       #262B36   Text         #E8EAED   Text-muted   #8B93A3
# Signal(teal) #34D6C4   Flag(amber)  #F2B84B   Alert(red)   #F2665F
#
# Display face : "Fraunces"  (used sparingly — masthead + report headings)
# Body face    : "Inter"
# Utility face : "IBM Plex Mono" (labels, stage numbers, urls, scores)

STAGES = [
    ("01", "SEARCH", "Scanning the open web for sources"),
    ("02", "READ", "Pulling deep content from the best link"),
    ("03", "DRAFT", "Synthesizing findings into a report"),
    ("04", "REVIEW", "An independent pass grades the draft"),
]

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root{
  --bg:#0B0D12;
  --surface:#12151C;
  --surface-alt:#181C25;
  --border:#242935;
  --text:#E8EAED;
  --text-muted:#8B93A3;
  --accent:#34D6C4;
  --accent-dim:rgba(52,214,196,0.14);
  --flag:#F2B84B;
  --alert:#F2665F;
}

/* ---------- App shell ---------- */
html, body, [class*="css"]{
  font-family:'Inter', sans-serif;
}
.stApp{
  background:
    radial-gradient(1200px 600px at 85% -10%, rgba(52,214,196,0.07), transparent 60%),
    radial-gradient(900px 500px at -10% 10%, rgba(242,184,75,0.05), transparent 55%),
    var(--bg);
  color:var(--text);
}
#MainMenu{visibility:hidden;}
footer{visibility:hidden;}
header[data-testid="stHeader"]{
  background:transparent !important;
}

.block-container{padding-top:1.2rem; padding-bottom:3rem; max-width:1200px;}

section[data-testid="stSidebar"]{
  background:var(--surface);
  border-right:1px solid var(--border);
}
section[data-testid="stSidebar"] .block-container{padding-top:1.6rem;}
section[data-testid="stSidebar"] *{color:var(--text);}
section[data-testid="stSidebar"] label{color:var(--text) !important;}

/* ---------- Responsive ---------- */
@media (max-width: 900px){
  .masthead-title{font-size:1.8rem;}
  .signal-rail{flex-wrap:wrap; row-gap:20px;}
  .rail-node{width:44%;}
  .rail-connector{display:none;}
  .paper{padding:26px 22px;}
}
@media (max-width: 640px){
  .rail-node{width:100%;}
  .masthead{flex-direction:column; align-items:flex-start;}
}

/* Inputs */
.stTextArea textarea, .stTextInput input{
  background:var(--surface-alt) !important;
  color:var(--text) !important;
  border:1px solid var(--border) !important;
  border-radius:8px !important;
  font-family:'Inter', sans-serif;
}
.stTextArea textarea:focus, .stTextInput input:focus{
  border-color:var(--accent) !important;
  box-shadow:0 0 0 1px var(--accent) !important;
}

.stButton > button{
  background:var(--accent) !important;
  color:#08110F !important;
  border:none !important;
  border-radius:8px !important;
  font-weight:600 !important;
  letter-spacing:.02em;
  padding:0.55rem 1.1rem !important;
  transition:transform .12s ease, box-shadow .12s ease;
}
.stButton > button:hover{
  transform:translateY(-1px);
  box-shadow:0 6px 18px rgba(52,214,196,0.25);
}
.stDownloadButton > button{
  background:transparent !important;
  color:var(--accent) !important;
  border:1px solid var(--accent) !important;
  border-radius:8px !important;
  font-weight:600 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"]{gap:4px;}
.stTabs [data-baseweb="tab"]{
  background:var(--surface-alt);
  border-radius:8px 8px 0 0;
  color:var(--text-muted);
  font-family:'IBM Plex Mono', monospace;
  font-size:0.8rem;
  letter-spacing:.04em;
}
.stTabs [aria-selected="true"]{
  color:var(--accent) !important;
  background:var(--surface) !important;
}

/* ---------- Masthead ---------- */
.masthead{
  display:flex;
  align-items:flex-end;
  justify-content:space-between;
  border-bottom:1px solid var(--border);
  padding-bottom:20px;
  margin-bottom:34px;
  flex-wrap:wrap;
  gap:14px;
}
.masthead-eyebrow{
  font-family:'IBM Plex Mono', monospace;
  color:var(--accent);
  font-size:0.72rem;
  letter-spacing:.18em;
  text-transform:uppercase;
  margin-bottom:6px;
}
.masthead-title{
  font-family:'Fraunces', serif;
  font-size:2.4rem;
  font-weight:600;
  line-height:1.05;
  color:var(--text);
}
.masthead-sub{
  color:var(--text-muted);
  font-size:0.92rem;
  max-width:520px;
  margin-top:6px;
}
.status-chip{
  font-family:'IBM Plex Mono', monospace;
  font-size:0.72rem;
  letter-spacing:.06em;
  padding:6px 12px;
  border-radius:20px;
  border:1px solid var(--border);
  color:var(--text-muted);
  white-space:nowrap;
}
.status-chip.live{ color:var(--accent); border-color:rgba(52,214,196,0.35); background:var(--accent-dim); }
.status-chip.live::before{
  content:"";
  display:inline-block;
  width:6px; height:6px; border-radius:50%;
  background:var(--accent);
  margin-right:7px;
  box-shadow:0 0 0 0 rgba(52,214,196,0.6);
  animation:pulse-dot 1.6s infinite;
}
@keyframes pulse-dot{
  0%{box-shadow:0 0 0 0 rgba(52,214,196,0.55);}
  70%{box-shadow:0 0 0 7px rgba(52,214,196,0);}
  100%{box-shadow:0 0 0 0 rgba(52,214,196,0);}
}

/* ---------- Signal rail (pipeline stepper) ---------- */
.signal-rail{
  display:flex;
  align-items:flex-start;
  margin:8px 0 30px 0;
}
.rail-node{
  display:flex;
  flex-direction:column;
  align-items:center;
  text-align:center;
  width:140px;
  flex-shrink:0;
}
.rail-dot{
  width:44px; height:44px;
  border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  border:1.5px solid var(--border);
  background:var(--surface);
  font-family:'IBM Plex Mono', monospace;
  font-size:0.78rem;
  color:var(--text-muted);
  transition:all .3s ease;
  position:relative;
}
.rail-node.active .rail-dot{
  border-color:var(--accent);
  color:var(--accent);
  box-shadow:0 0 0 5px var(--accent-dim);
}
.rail-node.active .rail-dot::after{
  content:"";
  position:absolute; inset:-8px;
  border-radius:50%;
  border:1.5px solid var(--accent);
  opacity:0.5;
  animation:ring 1.4s ease-out infinite;
}
@keyframes ring{
  0%{ transform:scale(0.8); opacity:0.6;}
  100%{ transform:scale(1.35); opacity:0;}
}
.rail-node.done .rail-dot{
  border-color:var(--accent);
  background:var(--accent);
  color:#08110F;
}
.rail-node.error .rail-dot{
  border-color:var(--alert);
  color:var(--alert);
}
.rail-label{
  font-family:'IBM Plex Mono', monospace;
  font-size:0.72rem;
  letter-spacing:.1em;
  margin-top:10px;
  color:var(--text);
}
.rail-node.pending .rail-label{color:var(--text-muted);}
.rail-desc{
  font-size:0.72rem;
  color:var(--text-muted);
  margin-top:3px;
  line-height:1.3;
  padding:0 4px;
}
.rail-connector{
  flex:1;
  height:1.5px;
  background:var(--border);
  margin-top:22px;
  position:relative;
  overflow:hidden;
  min-width:20px;
}
.rail-connector.done{background:var(--accent);}

/* ---------- Console ---------- */
.console{
  background:#090B0F;
  border:1px solid var(--border);
  border-radius:10px;
  padding:14px 16px;
  font-family:'IBM Plex Mono', monospace;
  font-size:0.78rem;
  color:#B9F5EC;
  max-height:260px;
  overflow-y:auto;
  line-height:1.75;
}
.console-line{white-space:pre-wrap; word-break:break-word;}
.console-caret{color:var(--accent); margin-right:8px;}
.console-line.muted{color:var(--text-muted);}
.console-line.err{color:var(--alert);}

/* ---------- Cards ---------- */
.card{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:12px;
  padding:20px 22px;
  height:100%;
}
.card-title{
  font-family:'IBM Plex Mono', monospace;
  font-size:0.72rem;
  letter-spacing:.12em;
  color:var(--text-muted);
  text-transform:uppercase;
  margin-bottom:12px;
  display:flex;
  align-items:center;
  gap:8px;
}
.card-title::before{
  content:"";
  width:6px; height:6px;
  background:var(--accent);
  display:inline-block;
  border-radius:1px;
}

/* ---------- Report paper ---------- */
.paper{
  background:linear-gradient(180deg, #14171F, #12151C);
  border:1px solid var(--border);
  border-radius:14px;
  padding:44px 52px;
  font-family:'Inter', sans-serif;
  color:#DDE1E7;
  line-height:1.7;
}
.paper h1{
  font-family:'Fraunces', serif;
  font-size:1.9rem;
  font-weight:600;
  color:var(--text);
  border-bottom:1px solid var(--border);
  padding-bottom:10px;
  margin:0 0 18px 0;
}
.paper h2{
  font-family:'Fraunces', serif;
  font-size:1.3rem;
  font-weight:600;
  color:var(--accent);
  margin:28px 0 10px 0;
}
.paper p{margin:0 0 12px 0; font-size:0.95rem;}
.paper ul{margin:0 0 14px 22px; padding:0;}
.paper li{margin-bottom:6px; font-size:0.95rem;}
.paper a{color:var(--accent); text-decoration:none; border-bottom:1px dotted var(--accent);}
.paper strong{color:var(--text);}

/* ---------- Gauge ---------- */
.gauge-wrap{display:flex; flex-direction:column; align-items:center; padding:6px 0 4px 0;}
.gauge{
  width:132px; height:132px;
  border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  position:relative;
}
.gauge-inner{
  width:100px; height:100px;
  background:var(--surface);
  border-radius:50%;
  display:flex; flex-direction:column;
  align-items:center; justify-content:center;
}
.gauge-score{font-family:'Fraunces', serif; font-size:2rem; color:var(--text); line-height:1;}
.gauge-max{font-family:'IBM Plex Mono', monospace; font-size:0.7rem; color:var(--text-muted); margin-top:2px;}
.verdict{
  font-family:'Fraunces', serif;
  font-style:italic;
  color:var(--text);
  font-size:1.02rem;
  text-align:center;
  margin-top:14px;
  padding:0 6px;
}
.pill-list{list-style:none; margin:0; padding:0;}
.pill-list li{
  font-size:0.86rem;
  color:var(--text-muted);
  padding:7px 0;
  border-bottom:1px solid var(--border);
  display:flex;
  gap:8px;
}
.pill-list li:last-child{border-bottom:none;}
.pill-list.good li::before{content:"＋"; color:var(--accent); font-weight:700;}
.pill-list.bad li::before{content:"–"; color:var(--flag); font-weight:700;}

.empty-state{
  border:1px dashed var(--border);
  border-radius:12px;
  padding:60px 30px;
  text-align:center;
  color:var(--text-muted);
}
.empty-state .glyph{font-size:2rem; margin-bottom:10px;}
.empty-state .lead{font-family:'Fraunces', serif; font-size:1.2rem; color:var(--text); margin-bottom:6px;}

hr{border-color:var(--border) !important;}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Tiny markdown -> html (writer output is predictable: #, ##, -, plain text)
# --------------------------------------------------------------------------- #
def report_to_html(md_text: str) -> str:
    lines = md_text.replace("\r\n", "\n").split("\n")
    out, in_ul = [], False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    def inline(t: str) -> str:
        t = html.escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(https?://\S+)", r'<a href="\1" target="_blank">\1</a>', t)
        return t

    for raw in lines:
        line = raw.strip()
        if not line:
            close_ul()
            continue
        if line.startswith("# "):
            close_ul()
            out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "):
            close_ul()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith(("- ", "* ")):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline(line[2:])}</li>")
        else:
            close_ul()
            out.append(f"<p>{inline(line)}</p>")
    close_ul()
    return "\n".join(out)


def parse_critic(text: str) -> dict:
    score_m = re.search(r"Score:\s*([\d.]+)\s*/\s*10", text)
    strengths_m = re.search(r"Strengths:\s*(.*?)(?:Areas to Improve:|One-line Verdict:|$)", text, re.S)
    improve_m = re.search(r"Areas to Improve:\s*(.*?)(?:One-line Verdict:|$)", text, re.S)
    verdict_m = re.search(r"One-line Verdict:\s*(.*)", text, re.S)

    def to_items(block):
        if not block:
            return []
        items = []
        for l in block.strip().splitlines():
            l = l.strip(" -•\t")
            if l:
                items.append(l)
        return items

    return {
        "score": float(score_m.group(1)) if score_m else None,
        "strengths": to_items(strengths_m.group(1)) if strengths_m else [],
        "improvements": to_items(improve_m.group(1)) if improve_m else [],
        "verdict": verdict_m.group(1).strip() if verdict_m else "",
    }


# --------------------------------------------------------------------------- #
# Rail + console renderers
# --------------------------------------------------------------------------- #
def render_rail(states):
    nodes_html = ""
    for i, ((num, label, desc), state) in enumerate(zip(STAGES, states)):
        nodes_html += f"""
        <div class="rail-node {state}">
          <div class="rail-dot">{num if state != 'done' else '✓'}</div>
          <div class="rail-label">{label}</div>
          <div class="rail-desc">{desc}</div>
        </div>
        """
        if i < len(STAGES) - 1:
            connector_state = "done" if states[i] == "done" else ""
            nodes_html += f'<div class="rail-connector {connector_state}"></div>'
    return f'<div class="signal-rail">{nodes_html}</div>'


def render_console(lines):
    rows = ""
    for kind, text in lines:
        cls = {"muted": "muted", "err": "err"}.get(kind, "")
        rows += f'<div class="console-line {cls}"><span class="console-caret">›</span>{html.escape(text)}</div>'
    return f'<div class="console">{rows}</div>'


def render_gauge(score):
    pct = (score / 10) * 100 if score is not None else 0
    deg = pct * 3.6
    display_score = f"{score:g}" if score is not None else "–"
    return f"""
    <div class="gauge-wrap">
      <div class="gauge" style="background:conic-gradient(var(--accent) {deg}deg, var(--surface-alt) {deg}deg);">
        <div class="gauge-inner">
          <div class="gauge-score">{display_score}</div>
          <div class="gauge-max">OUT OF 10</div>
        </div>
      </div>
    </div>
    """


# --------------------------------------------------------------------------- #
# Session state
# --------------------------------------------------------------------------- #
defaults = {
    "log": [],
    "search_results": None,
    "scraped_content": None,
    "report": None,
    "feedback": None,
    "running": False,
    "error": None,
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)


def reset_run():
    for k in defaults:
        st.session_state[k] = defaults[k]


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown(
        '<div class="masthead-eyebrow">MISSION CONTROL</div>'
        '<div style="font-family:Fraunces,serif;font-size:1.3rem;color:#E8EAED;margin-bottom:4px;">'
        "New assignment</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="color:#8B93A3;font-size:0.83rem;margin-bottom:18px;">'
        "Give the desk a topic. Search, Read, Draft and Review run in sequence."
        "</div>",
        unsafe_allow_html=True,
    )

    topic = st.text_area(
        "Research topic",
        placeholder="e.g. The state of solid-state EV batteries in 2026",
        height=100,
        label_visibility="collapsed",
    )

    run_clicked = st.button("▶  Run pipeline", use_container_width=True)
    clear_clicked = st.button("Clear results", use_container_width=True)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown(
        '<div class="masthead-eyebrow">EXAMPLE ASSIGNMENTS</div>',
        unsafe_allow_html=True,
    )
    examples = [
        "Recent breakthroughs in fusion energy",
        "Impact of AI agents on software engineering jobs",
        "Global chip shortage: current status",
    ]
    example_clicked = None
    for ex in examples:
        if st.button(ex, key=f"ex_{ex}", use_container_width=True):
            example_clicked = ex

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown('<div class="masthead-eyebrow">SYSTEM STATUS</div>', unsafe_allow_html=True)
    tavily_ok = bool(TAVILY_API_KEY)
    groq_ok = bool(GROQ_API_KEY)
    for name, ok in [("TAVILY_API_KEY", tavily_ok), ("GROQ_API_KEY", groq_ok)]:
        dot = "🟢" if ok else "🔴"
        st.markdown(
            f'<div style="font-family:IBM Plex Mono,monospace;font-size:0.78rem;color:#8B93A3;padding:3px 0;">{dot}&nbsp;&nbsp;{name}</div>',
            unsafe_allow_html=True,
        )

if clear_clicked:
    reset_run()
    st.rerun()

if example_clicked:
    topic = example_clicked
    run_clicked = True

# --------------------------------------------------------------------------- #
# Masthead
# --------------------------------------------------------------------------- #
live = st.session_state.running
status_html = (
    '<div class="status-chip live">LIVE RUN</div>' if live else '<div class="status-chip">IDLE</div>'
)
st.markdown(
    f"""
    <div class="masthead">
      <div>
        <div class="masthead-eyebrow">MULTI-AGENT RESEARCH DESK</div>
        <div class="masthead-title">Signal Room</div>
        <div class="masthead-sub">Search agent, reading agent, staff writer and an in-house critic —
        four specialists, one topic, one report.</div>
      </div>
      {status_html}
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Rail placeholder (always visible)
# --------------------------------------------------------------------------- #
rail_ph = st.empty()


def stage_states(current):
    """current: index of active stage, or 4 for all done, or -1 for none started, or ('error', idx)"""
    if isinstance(current, tuple) and current[0] == "error":
        idx = current[1]
        return ["done"] * idx + ["error"] + ["pending"] * (len(STAGES) - idx - 1)
    if current < 0:
        return ["pending"] * len(STAGES)
    return ["done"] * current + ["active"] * (1 if current < len(STAGES) else 0) + \
           ["pending"] * max(0, len(STAGES) - current - 1)


if st.session_state.feedback:
    rail_ph.markdown(render_rail(stage_states(4)), unsafe_allow_html=True)
elif st.session_state.error:
    rail_ph.markdown(render_rail(stage_states(st.session_state.error)), unsafe_allow_html=True)
else:
    rail_ph.markdown(render_rail(stage_states(-1)), unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Run the pipeline
# --------------------------------------------------------------------------- #
if run_clicked:
    if not topic or not topic.strip():
        st.warning("Give the desk a topic before running the pipeline.")
    elif not (tavily_ok and groq_ok):
        st.error("Missing API keys. Set TAVILY_API_KEY and GROQ_API_KEY in your .env file (local) or in the app's Secrets settings (Streamlit Cloud).")
    else:
        reset_run()
        st.session_state.running = True
        log_ph = st.empty()

        def log(kind, text):
            st.session_state.log.append((kind, text))
            log_ph.markdown(render_console(st.session_state.log), unsafe_allow_html=True)

        try:
            # ---- Stage 1: search ----
            rail_ph.markdown(render_rail(stage_states(0)), unsafe_allow_html=True)
            log("muted", f'Assignment received: "{topic}"')
            with st.spinner("Search agent is scanning the web..."):
                search_agent = build_search_agent()
                search_result = search_agent.invoke(
                    {"messages": [("user", f"find recent, reliable and detailed information about: {topic}")]}
                )
            st.session_state.search_results = search_result["messages"][-1].content
            log("ok", "Search agent returned candidate sources.")

            # ---- Stage 2: read ----
            rail_ph.markdown(render_rail(stage_states(1)), unsafe_allow_html=True)
            with st.spinner("Reader agent is scraping the most relevant link..."):
                reader_agent = build_readere_agent()
                reader_result = reader_agent.invoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": (
                                    f"Based on the following search results about '{topic}', "
                                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                                    f"Search Results:\n{st.session_state.search_results[:800]}"
                                ),
                            }
                        ]
                    }
                )
            st.session_state.scraped_content = reader_result["messages"][-1].content
            log("ok", "Reader agent extracted deeper content from the top source.")

            # ---- Stage 3: write ----
            rail_ph.markdown(render_rail(stage_states(2)), unsafe_allow_html=True)
            research_combined = (
                f"SEARCH RESULTS:\n{st.session_state.search_results}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{st.session_state.scraped_content}"
            )
            with st.spinner("Staff writer is drafting the report..."):
                st.session_state.report = writer_chain.invoke(
                    {"topic": topic, "research": research_combined}
                )
            log("ok", "Draft report is ready.")

            # ---- Stage 4: critique ----
            rail_ph.markdown(render_rail(stage_states(3)), unsafe_allow_html=True)
            with st.spinner("Critic is reviewing the draft..."):
                st.session_state.feedback = critic_chain.invoke({"report": st.session_state.report})
            log("ok", "Review complete.")
            rail_ph.markdown(render_rail(stage_states(4)), unsafe_allow_html=True)

        except Exception as e:
            failed_idx = len(
                [
                    x
                    for x in [
                        st.session_state.search_results,
                        st.session_state.scraped_content,
                        st.session_state.report,
                        st.session_state.feedback,
                    ]
                    if x
                ]
            )
            st.session_state.error = ("error", failed_idx)
            rail_ph.markdown(render_rail(stage_states(st.session_state.error)), unsafe_allow_html=True)
            log("err", f"Pipeline stopped: {e}")
            st.error(f"Something went wrong at stage {failed_idx + 1}: {e}")
        finally:
            st.session_state.running = False

# --------------------------------------------------------------------------- #
# Live console (persist after run too)
# --------------------------------------------------------------------------- #
if st.session_state.log:
    st.markdown('<div class="card-title">AGENT TRANSCRIPT</div>', unsafe_allow_html=True)
    st.markdown(render_console(st.session_state.log), unsafe_allow_html=True)
    st.write("")

# --------------------------------------------------------------------------- #
# Raw agent outputs
# --------------------------------------------------------------------------- #
if st.session_state.search_results or st.session_state.scraped_content:
    tab1, tab2 = st.tabs(["SEARCH RESULTS", "SCRAPED CONTENT"])
    with tab1:
        st.markdown(
            f'<div class="card"><div style="font-family:IBM Plex Mono,monospace;font-size:0.82rem;'
            f'color:#B9C0CC;white-space:pre-wrap;line-height:1.6;">{html.escape(st.session_state.search_results or "")}</div></div>',
            unsafe_allow_html=True,
        )
    with tab2:
        st.markdown(
            f'<div class="card"><div style="font-family:IBM Plex Mono,monospace;font-size:0.82rem;'
            f'color:#B9C0CC;white-space:pre-wrap;line-height:1.6;">{html.escape(st.session_state.scraped_content or "")}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")

# --------------------------------------------------------------------------- #
# Report + Critique
# --------------------------------------------------------------------------- #
if st.session_state.report:
    col_report, col_critic = st.columns([2.1, 1], gap="large")

    with col_report:
        st.markdown('<div class="card-title">FINAL REPORT</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="paper">{report_to_html(st.session_state.report)}</div>', unsafe_allow_html=True)
        st.download_button(
            "⤓  Download report as Markdown",
            data=st.session_state.report,
            file_name="research_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with col_critic:
        st.markdown('<div class="card-title">EDITOR\'S REVIEW</div>', unsafe_allow_html=True)
        if st.session_state.feedback:
            parsed = parse_critic(st.session_state.feedback)
            gauge_html = render_gauge(parsed["score"])
            strengths_html = "".join(f"<li>{html.escape(s)}</li>" for s in parsed["strengths"])
            improve_html = "".join(f"<li>{html.escape(s)}</li>" for s in parsed["improvements"])
            st.markdown(
                f"""
                <div class="card">
                  {gauge_html}
                  <div class="verdict">“{html.escape(parsed['verdict'])}”</div>
                  <hr/>
                  <div class="card-title" style="margin-top:14px;">Strengths</div>
                  <ul class="pill-list good">{strengths_html}</ul>
                  <div class="card-title" style="margin-top:14px;">To improve</div>
                  <ul class="pill-list bad">{improve_html}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="card" style="display:flex;align-items:center;justify-content:center;color:#8B93A3;font-size:0.85rem;">'
                "Awaiting review…</div>",
                unsafe_allow_html=True,
            )

elif not st.session_state.running:
    st.markdown(
        """
        <div class="empty-state">
          <div class="glyph">🛰️</div>
          <div class="lead">The desk is quiet.</div>
          <div>Enter a topic in the sidebar and press <strong style="color:#E8EAED;">Run pipeline</strong> to send the agents to work.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )