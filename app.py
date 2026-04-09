"""
app.py — AI Resume Analyzer · Streamlit UI
Powered by LangChain + Mistral AI
"""

import os
import json
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from resume_parser import parse_resume
from ai_analyzer import (
    get_llm,
    structure_resume,
    analyze_resume,
    compare_with_job_description,
    suggest_matching_jobs,
)

# ──────────────────────────────────────────────
# Page config — must be first Streamlit call
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Global CSS — luxury dark editorial theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;900&family=DM+Sans:wght@300;400;500&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root palette ── */
:root {
  --bg:       #09090f;
  --surface:  #111120;
  --surface2: #181830;
  --border:   #2a2a50;
  --gold:     #c9a84c;
  --gold-lt:  #e8c97a;
  --gold-dk:  #8a6820;
  --teal:     #2dd4bf;
  --red:      #f87171;
  --green:    #4ade80;
  --text:     #e8e8f0;
  --muted:    #8888aa;
  --radius:   12px;
}

/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stSidebar"] {
  background: var(--surface) !important;
  border-right: 1px solid var(--border) !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Typography ── */
h1, h2, h3 {
  font-family: 'Playfair Display', serif !important;
  color: var(--gold) !important;
  letter-spacing: -0.02em;
}

/* ── Buttons ── */
.stButton > button {
  background: linear-gradient(135deg, var(--gold-dk), var(--gold)) !important;
  color: #09090f !important;
  font-family: 'DM Sans', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  letter-spacing: 0.04em !important;
  border: none !important;
  border-radius: var(--radius) !important;
  padding: 0.6rem 1.4rem !important;
  transition: all 0.2s ease !important;
  box-shadow: 0 4px 20px rgba(201,168,76,0.25) !important;
}
.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 30px rgba(201,168,76,0.4) !important;
  background: linear-gradient(135deg, var(--gold), var(--gold-lt)) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── File uploader ── */
[data-testid="stFileUploader"] {
  background: var(--surface2) !important;
  border: 2px dashed var(--border) !important;
  border-radius: var(--radius) !important;
  transition: border-color 0.2s;
}
[data-testid="stFileUploader"]:hover {
  border-color: var(--gold-dk) !important;
}

/* ── Text area ── */
textarea {
  background: var(--surface2) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 0.9rem !important;
}
textarea:focus {
  border-color: var(--gold-dk) !important;
  box-shadow: 0 0 0 2px rgba(201,168,76,0.15) !important;
}

/* ── Text input ── */
input[type="text"], input[type="password"] {
  background: var(--surface2) !important;
  color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  font-family: 'DM Sans', sans-serif !important;
}
input:focus {
  border-color: var(--gold-dk) !important;
  box-shadow: 0 0 0 2px rgba(201,168,76,0.15) !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] button {
  font-family: 'DM Sans', sans-serif !important;
  color: var(--muted) !important;
  font-weight: 500 !important;
  font-size: 0.9rem !important;
  letter-spacing: 0.03em !important;
  border-bottom: 2px solid transparent !important;
  transition: all 0.2s;
}
[data-testid="stTabs"] button[aria-selected="true"] {
  color: var(--gold) !important;
  border-bottom: 2px solid var(--gold) !important;
  background: transparent !important;
}
[data-testid="stTabs"] [role="tablist"] {
  border-bottom: 1px solid var(--border) !important;
  gap: 0.5rem;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 1rem 1.2rem !important;
}
[data-testid="stMetricLabel"] {
  color: var(--muted) !important;
  font-size: 0.75rem !important;
  letter-spacing: 0.06em !important;
  text-transform: uppercase !important;
  font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stMetricValue"] {
  color: var(--gold) !important;
  font-family: 'Playfair Display', serif !important;
  font-size: 2rem !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
}
[data-testid="stExpander"] summary {
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif !important;
  font-weight: 500 !important;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
  background: var(--surface2) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  color: var(--text) !important;
}

/* ── Progress bar ── */
[data-testid="stProgress"] > div > div {
  background: linear-gradient(90deg, var(--gold-dk), var(--gold)) !important;
}
[data-testid="stProgress"] > div {
  background: var(--surface2) !important;
  border-radius: 99px !important;
}

/* ── Alerts ── */
[data-testid="stAlert"] {
  border-radius: var(--radius) !important;
  font-family: 'DM Sans', sans-serif !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Sidebar labels ── */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
  color: var(--text) !important;
  font-family: 'DM Sans', sans-serif !important;
}

/* ── Code blocks ── */
code {
  background: var(--surface2) !important;
  color: var(--teal) !important;
  font-family: 'JetBrains Mono', monospace !important;
  border-radius: 4px !important;
  padding: 2px 6px !important;
}

/* ── Markdown ── */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span {
  font-family: 'DM Sans', sans-serif !important;
  color: var(--text) !important;
  line-height: 1.7 !important;
}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
  font-family: 'Playfair Display', serif !important;
  color: var(--gold) !important;
}
[data-testid="stMarkdownContainer"] strong {
  color: var(--gold-lt) !important;
}
[data-testid="stMarkdownContainer"] a {
  color: var(--teal) !important;
}

/* ── Custom card components ── */
.ra-card {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.4rem 1.6rem;
  margin-bottom: 1rem;
}
.ra-card-gold {
  border-left: 3px solid var(--gold);
}
.ra-card-teal {
  border-left: 3px solid var(--teal);
}
.ra-card-red {
  border-left: 3px solid var(--red);
}
.ra-card-green {
  border-left: 3px solid var(--green);
}

.ra-hero {
  background: linear-gradient(135deg, #09090f 0%, #111130 50%, #09090f 100%);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 2.5rem 3rem;
  text-align: center;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}
.ra-hero::before {
  content: '';
  position: absolute;
  top: -60px; left: 50%; transform: translateX(-50%);
  width: 300px; height: 300px;
  background: radial-gradient(circle, rgba(201,168,76,0.08) 0%, transparent 70%);
  pointer-events: none;
}
.ra-hero h1 {
  font-family: 'Playfair Display', serif;
  font-size: 2.8rem;
  font-weight: 900;
  color: var(--gold) !important;
  margin: 0 0 0.5rem;
  letter-spacing: -0.03em;
}
.ra-hero p {
  color: var(--muted);
  font-size: 1rem;
  font-family: 'DM Sans', sans-serif;
  margin: 0;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.ra-badge {
  display: inline-block;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 99px;
  padding: 3px 12px;
  font-size: 0.75rem;
  font-family: 'DM Sans', sans-serif;
  color: var(--muted);
  letter-spacing: 0.04em;
  margin: 2px;
}
.ra-badge-gold {
  background: rgba(201,168,76,0.1);
  border-color: var(--gold-dk);
  color: var(--gold);
}
.ra-badge-teal {
  background: rgba(45,212,191,0.1);
  border-color: var(--teal);
  color: var(--teal);
}
.ra-badge-red {
  background: rgba(248,113,113,0.1);
  border-color: var(--red);
  color: var(--red);
}

.ra-score-ring {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: var(--surface2);
  border: 2px solid var(--gold-dk);
  border-radius: 50%;
  width: 120px; height: 120px;
  margin: 0 auto 1rem;
}
.ra-score-ring .score-num {
  font-family: 'Playfair Display', serif;
  font-size: 2.2rem;
  font-weight: 900;
  color: var(--gold);
  line-height: 1;
}
.ra-score-ring .score-label {
  font-size: 0.65rem;
  color: var(--muted);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.ra-section-title {
  font-family: 'Playfair Display', serif;
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--gold);
  letter-spacing: -0.01em;
  margin-bottom: 0.8rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.ra-contact-item {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.4rem 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.88rem;
  color: var(--text);
}
.ra-contact-item:last-child { border-bottom: none; }
.ra-contact-key {
  color: var(--muted);
  min-width: 80px;
  font-size: 0.75rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.ra-exp-item {
  padding: 0.9rem 0;
  border-bottom: 1px solid var(--border);
}
.ra-exp-item:last-child { border-bottom: none; }
.ra-exp-title {
  font-family: 'DM Sans', sans-serif;
  font-weight: 600;
  color: var(--text);
  font-size: 0.95rem;
}
.ra-exp-company {
  color: var(--gold);
  font-size: 0.85rem;
  margin: 2px 0;
}
.ra-exp-duration {
  color: var(--muted);
  font-size: 0.78rem;
  letter-spacing: 0.03em;
}

.ra-skill-chip {
  display: inline-block;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text);
  border-radius: 6px;
  padding: 3px 10px;
  font-size: 0.78rem;
  font-family: 'JetBrains Mono', monospace;
  margin: 3px;
}

.ra-step {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 0.8rem 0;
  border-bottom: 1px solid var(--border);
}
.ra-step:last-child { border-bottom: none; }
.ra-step-num {
  background: linear-gradient(135deg, var(--gold-dk), var(--gold));
  color: #09090f;
  width: 28px; height: 28px;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.8rem;
  flex-shrink: 0;
}

.stSpinner > div { border-top-color: var(--gold) !important; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Session state defaults
# ──────────────────────────────────────────────
defaults = {
    "parsed": None,
    "structured": None,
    "analysis": None,
    "job_comparison": None,
    "job_suggestions": None,
    "llm": None,
    "api_key_valid": False,
    "active_tab": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ──────────────────────────────────────────────
# Helper — get or create LLM
# ──────────────────────────────────────────────
def get_or_init_llm(api_key: str):
    if not api_key:
        return None
    try:
        os.environ["MISTRAL_API_KEY"] = api_key
        llm = get_llm(temperature=0.3)
        st.session_state.llm = llm
        st.session_state.api_key_valid = True
        return llm
    except Exception as e:
        st.session_state.api_key_valid = False
        return None


# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 1.2rem 0 0.5rem;">
      <div style="font-family:'Playfair Display',serif;font-size:1.4rem;font-weight:700;color:#c9a84c;letter-spacing:-0.02em;">
        🎯 Resume Analyzer
      </div>
      <div style="font-size:0.72rem;color:#8888aa;letter-spacing:0.08em;text-transform:uppercase;margin-top:2px;">
        Powered by LangChain + Mistral AI
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # API Key
    st.markdown('<div style="font-size:0.78rem;color:#8888aa;letter-spacing:0.06em;text-transform:uppercase;margin-bottom:6px;">Mistral API Key</div>', unsafe_allow_html=True)
    env_key = os.environ.get("MISTRAL_API_KEY", "")
    api_key_input = st.text_input(
        "API Key",
        value=env_key,
        type="password",
        placeholder="Enter your Mistral API key…",
        label_visibility="collapsed",
    )

    if api_key_input:
        if not st.session_state.api_key_valid:
            llm = get_or_init_llm(api_key_input)
            if llm:
                st.success("✅ API key connected")
            else:
                st.error("❌ Invalid API key")
        else:
            st.success("✅ API key connected")
    else:
        st.markdown('<div style="font-size:0.78rem;color:#c9a84c;">Get your key at console.mistral.ai</div>', unsafe_allow_html=True)

    st.markdown("---")

    # File upload
    st.markdown('<div style="font-size:0.78rem;color:#8888aa;letter-spacing:0.06em;text-transform:uppercase;margin-bottom:6px;">Upload Resume</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Resume file",
        type=["pdf", "docx", "doc"],
        label_visibility="collapsed",
        help="Supported: PDF, DOCX, DOC",
    )

    if uploaded_file and st.session_state.api_key_valid:
        if st.button("⚡ Parse & Analyze Resume", use_container_width=True):
            with st.spinner("Reading resume…"):
                suffix = Path(uploaded_file.name).suffix
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name
                try:
                    parsed = parse_resume(tmp_path)
                    st.session_state.parsed = parsed
                    # Reset previous results
                    st.session_state.structured = None
                    st.session_state.analysis = None
                    st.session_state.job_comparison = None
                    st.session_state.job_suggestions = None
                except Exception as e:
                    st.error(f"Parse error: {e}")
                    st.stop()

            with st.spinner("Structuring with AI…"):
                try:
                    llm = st.session_state.llm
                    structured = structure_resume(llm, parsed["raw_text"])
                    st.session_state.structured = structured
                except Exception as e:
                    st.error(f"Structure error: {e}")

            st.success("✅ Resume loaded!")
            st.rerun()

    elif uploaded_file and not st.session_state.api_key_valid:
        st.warning("Enter a valid API key first.")

    st.markdown("---")

    # Status panel
    if st.session_state.parsed:
        p = st.session_state.parsed
        st.markdown(f"""
        <div style="background:#181830;border:1px solid #2a2a50;border-radius:10px;padding:0.9rem 1rem;font-size:0.8rem;">
          <div style="color:#c9a84c;font-weight:600;margin-bottom:0.5rem;">📄 {p['file_name']}</div>
          <div style="color:#8888aa;">{p['file_type']} · {p['word_count']:,} words</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style="position:fixed;bottom:1.5rem;left:0;width:240px;text-align:center;font-size:0.7rem;color:#444466;letter-spacing:0.04em;">
      AI Resume Analyzer · LangChain + Mistral
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# HERO HEADER
# ──────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,#09090f 0%,#111130 50%,#09090f 100%);border:1px solid #2a2a50;border-radius:16px;padding:2.5rem 3rem;text-align:center;margin-bottom:2rem;"><div style="font-family:'Playfair Display',serif;font-size:2.6rem;font-weight:900;color:#c9a84c;margin:0 0 0.4rem;letter-spacing:-0.03em;">AI Resume Analyzer</div><div style="color:#8888aa;font-size:0.85rem;letter-spacing:0.08em;text-transform:uppercase;">Analyze &middot; Compare &middot; Improve &middot; Get Hired</div></div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# LANDING / EMPTY STATE
# ──────────────────────────────────────────────
if not st.session_state.parsed:
    col1, col2, col3 = st.columns(3)
    cards = [
        ("📊", "Deep Analysis", "Get a scored breakdown of your resume with specific, actionable improvement tips."),
        ("🎯", "Job Matching", "Paste any job description and see how well your resume stacks up — with ATS scoring."),
        ("💼", "Career Guidance", "Discover matching job titles, salary ranges, and a personalized career roadmap."),
    ]
    CARD_S = "background:#181830;border:1px solid #2a2a50;border-left:3px solid #c9a84c;border-radius:12px;padding:1.4rem 1.6rem;"
    for col, (icon, title, desc) in zip([col1, col2, col3], cards):
        with col:
            st.markdown(
                f'<div style="{CARD_S}">'
                f'<div style="font-size:2rem;margin-bottom:0.6rem;">{icon}</div>'
                f'<div style="font-family:Playfair Display,serif;font-size:1.1rem;color:#c9a84c;margin-bottom:0.5rem;">{title}</div>'
                f'<div style="font-size:0.85rem;color:#8888aa;line-height:1.6;">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("""
    <div style="text-align:center;padding:2rem 0 1rem;">
      <div style="font-family:'Playfair Display',serif;font-size:1.4rem;color:#c9a84c;margin-bottom:0.8rem;">How to Get Started</div>
    </div>
    """, unsafe_allow_html=True)

    steps_col1, steps_col2 = st.columns([1, 1])
    BOX = "background:#181830;border:1px solid #2a2a50;border-radius:12px;padding:1rem 1.2rem;"
    SROW = "display:flex;align-items:flex-start;gap:1rem;padding:0.7rem 0;border-bottom:1px solid #2a2a50;"
    SROW_LAST = "display:flex;align-items:flex-start;gap:1rem;padding:0.7rem 0;"
    SNUM = "background:linear-gradient(135deg,#8a6820,#c9a84c);color:#09090f;min-width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:0.78rem;flex-shrink:0;"
    with steps_col1:
        st.markdown(
            f'<div style="{BOX}">'
            f'<div style="{SROW}"><div style="{SNUM}">1</div><div><strong style="color:#e8e8f0;">Enter API Key</strong><br><span style="color:#8888aa;font-size:0.82rem;">Add your Mistral API key in the sidebar. Get one free at console.mistral.ai</span></div></div>'
            f'<div style="{SROW_LAST}"><div style="{SNUM}">2</div><div><strong style="color:#e8e8f0;">Upload Resume</strong><br><span style="color:#8888aa;font-size:0.82rem;">Upload your PDF or DOCX resume using the sidebar uploader.</span></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with steps_col2:
        st.markdown(
            f'<div style="{BOX}">'
            f'<div style="{SROW}"><div style="{SNUM}">3</div><div><strong style="color:#e8e8f0;">Click Parse &amp; Analyze</strong><br><span style="color:#8888aa;font-size:0.82rem;">The AI will read, structure, and prepare your resume for analysis.</span></div></div>'
            f'<div style="{SROW_LAST}"><div style="{SNUM}">4</div><div><strong style="color:#e8e8f0;">Explore Results</strong><br><span style="color:#8888aa;font-size:0.82rem;">Browse the tabs for feedback, job matching, career suggestions, and more.</span></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    st.stop()


# ──────────────────────────────────────────────
# MAIN TABS (resume loaded)
# ──────────────────────────────────────────────
parsed = st.session_state.parsed
structured = st.session_state.structured or {}
llm = st.session_state.llm

tab_overview, tab_analysis, tab_jd, tab_jobs, tab_export = st.tabs([
    "📋  Overview",
    "📊  Analysis",
    "🎯  Job Match",
    "💼  Career Paths",
    "💾  Export",
])


# ══════════════════════════════
# TAB 1 — OVERVIEW
# ══════════════════════════════
with tab_overview:
    contact = structured.get("contact_info", {}) or {}
    skills  = structured.get("skills", {}) or {}
    exps    = structured.get("experience", []) or []
    edus    = structured.get("education", []) or []
    projs   = structured.get("projects", []) or []
    certs   = structured.get("certifications", []) or []

    # ── Top metrics ──
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Word Count",   f"{parsed['word_count']:,}")
    m2.metric("Experience",   f"{len(exps)} roles")
    m3.metric("Skills Found", f"{len(skills.get('technical', [])) + len(skills.get('tools', []))}")
    m4.metric("Education",    f"{len(edus)} entries")

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.6])

    # ════════════════ LEFT COLUMN ════════════════
    with left:

        # ── Contact Info ──
        if contact:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#c9a84c;margin-bottom:0.6rem;border-left:3px solid #c9a84c;padding-left:0.6rem;">'
                '👤 Contact Information</div>',
                unsafe_allow_html=True,
            )
            contact_fields = [
                ("Name",     contact.get("name",     "")),
                ("Email",    contact.get("email",    "")),
                ("Phone",    contact.get("phone",    "")),
                ("Location", contact.get("location", "")),
                ("LinkedIn", contact.get("linkedin", "")),
                ("GitHub",   contact.get("github",   "")),
                ("Website",  contact.get("website",  "")),
            ]
            for label, val in contact_fields:
                if val:
                    c1, c2 = st.columns([1, 2])
                    c1.markdown(f'<span style="color:#8888aa;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.05em;">{label}</span>', unsafe_allow_html=True)
                    c2.markdown(f'<span style="color:#e8e8f0;font-size:0.88rem;">{val}</span>', unsafe_allow_html=True)
            st.markdown('<hr style="border-color:#2a2a50;margin:0.8rem 0;">', unsafe_allow_html=True)

        # ── Summary ──
        summary = structured.get("summary", "")
        if summary:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#2dd4bf;margin-bottom:0.6rem;border-left:3px solid #2dd4bf;padding-left:0.6rem;">'
                '📝 Professional Summary</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div style="font-size:0.87rem;color:#c8c8d8;line-height:1.75;background:#181830;'
                f'border:1px solid #2a2a50;border-radius:10px;padding:1rem;">{summary}</div>',
                unsafe_allow_html=True,
            )
            st.markdown('<br>', unsafe_allow_html=True)

        # ── Certifications ──
        if certs:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#c9a84c;margin-bottom:0.6rem;border-left:3px solid #c9a84c;padding-left:0.6rem;">'
                '🏆 Certifications</div>',
                unsafe_allow_html=True,
            )
            for cert in certs:
                st.markdown(
                    f'<span style="display:inline-block;background:rgba(201,168,76,0.1);border:1px solid #8a6820;'
                    f'color:#c9a84c;border-radius:99px;padding:3px 14px;font-size:0.78rem;margin:3px;">{cert}</span>',
                    unsafe_allow_html=True,
                )
            st.markdown('<br>', unsafe_allow_html=True)

    # ════════════════ RIGHT COLUMN ════════════════
    with right:

        # ── Work Experience ──
        if exps:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#c9a84c;margin-bottom:0.8rem;border-left:3px solid #c9a84c;padding-left:0.6rem;">'
                '💼 Work Experience</div>',
                unsafe_allow_html=True,
            )
            for e in exps:
                title    = e.get("title", "—")
                company  = e.get("company", "")
                duration = e.get("duration", "")
                resps    = e.get("responsibilities", [])[:3]

                st.markdown(
                    f'<div style="background:#181830;border:1px solid #2a2a50;border-radius:10px;'
                    f'padding:0.9rem 1.1rem;margin-bottom:0.7rem;">'
                    f'<div style="font-weight:600;color:#e8e8f0;font-size:0.95rem;">{title}</div>'
                    f'<div style="color:#c9a84c;font-size:0.83rem;margin:3px 0;">{company}</div>'
                    f'<div style="color:#8888aa;font-size:0.76rem;letter-spacing:0.03em;">{duration}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if resps:
                    for r in resps:
                        st.markdown(
                            f'<div style="padding:2px 0 2px 1.2rem;color:#9999bb;font-size:0.8rem;">'
                            f'• {r}</div>',
                            unsafe_allow_html=True,
                        )
                    st.markdown('<div style="margin-bottom:0.4rem;"></div>', unsafe_allow_html=True)

            st.markdown('<hr style="border-color:#2a2a50;margin:0.5rem 0 1rem;">', unsafe_allow_html=True)

        # ── Skills ──
        skill_sections = [
            ("⚙️ Technical", skills.get("technical", []) or [], "#2dd4bf", "rgba(45,212,191,0.1)", "#2dd4bf"),
            ("🛠️ Tools",     skills.get("tools", []) or [],     "#c9a84c", "rgba(201,168,76,0.1)",  "#8a6820"),
            ("🤝 Soft Skills",skills.get("soft", []) or [],     "#e8e8f0", "rgba(232,232,240,0.07)","#2a2a50"),
            ("🗣️ Languages", skills.get("languages", []) or [], "#f87171", "rgba(248,113,113,0.1)", "#f87171"),
        ]
        has_skills = any(items for _, items, *_ in skill_sections)
        if has_skills:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#c9a84c;margin-bottom:0.8rem;border-left:3px solid #c9a84c;padding-left:0.6rem;">'
                '🛠️ Skills</div>',
                unsafe_allow_html=True,
            )
            for label, items, color, bg, border in skill_sections:
                if items:
                    st.markdown(
                        f'<div style="font-size:0.7rem;color:#8888aa;text-transform:uppercase;'
                        f'letter-spacing:0.06em;margin-bottom:4px;">{label}</div>',
                        unsafe_allow_html=True,
                    )
                    chips_html = "".join(
                        f'<span style="display:inline-block;background:{bg};border:1px solid {border};'
                        f'color:{color};border-radius:6px;padding:3px 10px;font-size:0.76rem;'
                        f'font-family:\'JetBrains Mono\',monospace;margin:2px;">{s}</span>'
                        for s in items[:12]
                    )
                    st.markdown(
                        f'<div style="margin-bottom:0.7rem;">{chips_html}</div>',
                        unsafe_allow_html=True,
                    )
            st.markdown('<hr style="border-color:#2a2a50;margin:0.5rem 0 1rem;">', unsafe_allow_html=True)

        # ── Education ──
        if edus:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#2dd4bf;margin-bottom:0.8rem;border-left:3px solid #2dd4bf;padding-left:0.6rem;">'
                '🎓 Education</div>',
                unsafe_allow_html=True,
            )
            for edu in edus:
                degree  = edu.get("degree", "—")
                inst    = edu.get("institution", "")
                year    = edu.get("year", "")
                gpa_val = edu.get("gpa", "")
                meta    = " · ".join(filter(None, [year, f"GPA {gpa_val}" if gpa_val else ""]))
                st.markdown(
                    f'<div style="background:#181830;border:1px solid #2a2a50;border-left:3px solid #2dd4bf;'
                    f'border-radius:10px;padding:0.9rem 1.1rem;margin-bottom:0.7rem;">'
                    f'<div style="font-weight:600;color:#e8e8f0;font-size:0.93rem;">{degree}</div>'
                    f'<div style="color:#2dd4bf;font-size:0.83rem;margin:3px 0;">{inst}</div>'
                    f'<div style="color:#8888aa;font-size:0.76rem;">{meta}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            st.markdown('<hr style="border-color:#2a2a50;margin:0.5rem 0 1rem;">', unsafe_allow_html=True)

        # ── Projects ──
        if projs:
            st.markdown(
                '<div style="font-family:\'Playfair Display\',serif;font-size:1rem;font-weight:700;'
                'color:#c9a84c;margin-bottom:0.8rem;border-left:3px solid #c9a84c;padding-left:0.6rem;">'
                '🚀 Projects</div>',
                unsafe_allow_html=True,
            )
            for p in projs[:4]:
                name  = p.get("name", "—")
                desc  = p.get("description", "")[:140]
                techs = p.get("technologies", [])[:7]
                tech_chips = "".join(
                    f'<span style="display:inline-block;background:#111120;border:1px solid #2a2a50;'
                    f'color:#9999bb;border-radius:4px;padding:2px 8px;font-size:0.72rem;'
                    f'font-family:\'JetBrains Mono\',monospace;margin:2px;">{t}</span>'
                    for t in techs
                )
                st.markdown(
                    f'<div style="background:#181830;border:1px solid #2a2a50;border-radius:10px;'
                    f'padding:0.9rem 1.1rem;margin-bottom:0.7rem;">'
                    f'<div style="font-weight:600;color:#e8e8f0;font-size:0.93rem;">{name}</div>'
                    f'<div style="color:#8888aa;font-size:0.8rem;margin:5px 0;">{desc}</div>'
                    f'<div style="margin-top:6px;">{tech_chips}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


# ══════════════════════════════
# TAB 2 — ANALYSIS
# ══════════════════════════════
with tab_analysis:
    if st.session_state.analysis:
        st.markdown(st.session_state.analysis)
    else:
        st.markdown(
            '<div style="background:#181830;border:1px solid #2a2a50;border-left:3px solid #c9a84c;border-radius:12px;padding:2rem;text-align:center;">'
            '<div style="font-size:2.5rem;margin-bottom:0.8rem;">📊</div>'
            '<div style="font-family:Playfair Display,serif;font-size:1.3rem;color:#c9a84c;margin-bottom:0.5rem;">Resume Analysis</div>'
            '<div style="color:#8888aa;font-size:0.88rem;max-width:400px;margin:0 auto;">Get a detailed score, strengths, weaknesses, and actionable improvement recommendations from our AI career coach.</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        if st.button("🤖 Run Full Resume Analysis", use_container_width=False):
            with st.spinner("🤖 Analyzing your resume with Mistral AI…"):
                try:
                    analysis = analyze_resume(llm, structured, parsed["raw_text"])
                    st.session_state.analysis = analysis
                    st.rerun()
                except Exception as e:
                    st.error(f"Analysis failed: {e}")


# ══════════════════════════════
# TAB 3 — JOB MATCH
# ══════════════════════════════
with tab_jd:
    st.markdown("""
    <div style="font-family:'Playfair Display',serif;font-size:1.2rem;color:#c9a84c;margin-bottom:0.3rem;">
      🎯 Job Description Matcher
    </div>
    <div style="font-size:0.85rem;color:#8888aa;margin-bottom:1.2rem;">
      Paste a job description below to get an ATS match score, keyword analysis, and tailoring tips.
    </div>
    """, unsafe_allow_html=True)

    jd_text = st.text_area(
        "Job Description",
        height=220,
        placeholder="Paste the full job description here…\n\nInclude the job title, requirements, responsibilities, and any preferred qualifications for best results.",
        label_visibility="collapsed",
    )

    if st.button("🎯 Analyze Job Match", use_container_width=False):
        if not jd_text.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("🎯 Comparing resume with job description…"):
                try:
                    comparison = compare_with_job_description(llm, structured, parsed["raw_text"], jd_text)
                    st.session_state.job_comparison = comparison
                    st.rerun()
                except Exception as e:
                    st.error(f"Comparison failed: {e}")

    if st.session_state.job_comparison:
        st.markdown("---")
        st.markdown(st.session_state.job_comparison)


# ══════════════════════════════
# TAB 4 — CAREER PATHS
# ══════════════════════════════
with tab_jobs:
    if st.session_state.job_suggestions:
        st.markdown(st.session_state.job_suggestions)
    else:
        st.markdown(
            '<div style="background:#181830;border:1px solid #2a2a50;border-left:3px solid #2dd4bf;border-radius:12px;padding:2rem;text-align:center;">'
            '<div style="font-size:2.5rem;margin-bottom:0.8rem;">💼</div>'
            '<div style="font-family:Playfair Display,serif;font-size:1.3rem;color:#c9a84c;margin-bottom:0.5rem;">Career Path Explorer</div>'
            '<div style="color:#8888aa;font-size:0.88rem;max-width:420px;margin:0 auto;">Discover matching job titles, best industries, salary ranges, and a personalized short/mid/long-term career roadmap.</div>'
            '</div>',
            unsafe_allow_html=True,
        )

        if st.button("💼 Generate Career Suggestions", use_container_width=False):
            with st.spinner("💼 Finding your best career matches…"):
                try:
                    suggestions = suggest_matching_jobs(llm, structured)
                    st.session_state.job_suggestions = suggestions
                    st.rerun()
                except Exception as e:
                    st.error(f"Suggestions failed: {e}")


# ══════════════════════════════
# TAB 5 — EXPORT
# ══════════════════════════════
with tab_export:
    st.markdown("""
    <div style="font-family:'Playfair Display',serif;font-size:1.2rem;color:#c9a84c;margin-bottom:0.3rem;">
      💾 Export Results
    </div>
    <div style="font-size:0.85rem;color:#8888aa;margin-bottom:1.5rem;">
      Download your analysis results as Markdown or JSON.
    </div>
    """, unsafe_allow_html=True)

    has_anything = any([
        st.session_state.analysis,
        st.session_state.job_comparison,
        st.session_state.job_suggestions,
    ])

    if not has_anything:
        st.markdown(
            '<div style="background:#181830;border:1px solid #2a2a50;border-radius:12px;padding:2rem;text-align:center;">'
            '<div style="color:#8888aa;">Run at least one analysis first (Analysis, Job Match, or Career Paths tab).</div>'
            '</div>',
            unsafe_allow_html=True,
        )
    else:
        # Build markdown report
        md_parts = [f"# 🎯 AI Resume Analysis Report\n\n**File:** {parsed['file_name']}\n\n---\n"]
        if st.session_state.analysis:
            md_parts.append(f"## Resume Analysis\n\n{st.session_state.analysis}\n\n---\n")
        if st.session_state.job_comparison:
            md_parts.append(f"## Job Match Analysis\n\n{st.session_state.job_comparison}\n\n---\n")
        if st.session_state.job_suggestions:
            md_parts.append(f"## Career Suggestions\n\n{st.session_state.job_suggestions}\n")
        md_report = "\n".join(md_parts)

        # Build JSON export
        json_data = {
            "file_name": parsed["file_name"],
            "file_type": parsed["file_type"],
            "word_count": parsed["word_count"],
            "structured_resume": structured,
            "analysis": st.session_state.analysis,
            "job_comparison": st.session_state.job_comparison,
            "job_suggestions": st.session_state.job_suggestions,
        }

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                '<div style="background:#181830;border:1px solid #2a2a50;border-left:3px solid #c9a84c;border-radius:12px;padding:1rem 1.2rem;margin-bottom:0.6rem;">'
                '<div style="font-family:Playfair Display,serif;font-weight:700;color:#c9a84c;margin-bottom:0.4rem;">📄 Markdown Report</div>'
                '<div style="font-size:0.82rem;color:#8888aa;">Full analysis report in readable Markdown format.</div>'
                '</div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                label="⬇️ Download Markdown Report",
                data=md_report,
                file_name="resume_analysis_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with c2:
            st.markdown(
                '<div style="background:#181830;border:1px solid #2a2a50;border-left:3px solid #2dd4bf;border-radius:12px;padding:1rem 1.2rem;margin-bottom:0.6rem;">'
                '<div style="font-family:Playfair Display,serif;font-weight:700;color:#2dd4bf;margin-bottom:0.4rem;">🗂️ JSON Data</div>'
                '<div style="font-size:0.82rem;color:#8888aa;">All structured data and analysis results in JSON format.</div>'
                '</div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                label="⬇️ Download JSON Data",
                data=json.dumps(json_data, indent=2, ensure_ascii=False),
                file_name="resume_analysis.json",
                mime="application/json",
                use_container_width=True,
            )

        # Preview
        with st.expander("👁️ Preview Markdown Report"):
            st.markdown(md_report)
