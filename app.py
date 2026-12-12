import json
import uuid
import pandas as pd
import streamlit as st

from graph import graph
from langgraph.types import Command


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Talent Market Scout | AI Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# -----------------------------------------
# CUSTOM CSS & ANIMATIONS
# -----------------------------------------

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at 10% 10%, rgba(108, 60, 220, 0.19), transparent 40%),
        radial-gradient(ellipse at 90% 30%, rgba(0, 180, 255, 0.13), transparent 40%),
        #080d1c;
    color: #f4f5ff;
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}
.hero-title {
    font-size: clamp(36px, 5vw, 58px);
    font-weight: 850;
    letter-spacing: -2px;
    line-height: 1.15;
    text-align: center;
    background: linear-gradient(100deg, #ffffff, #bda5ff, #55d9ff, #ffffff);
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 5s linear infinite;
}
@keyframes gradientMove {
    to { background-position: 250% center; }
}
.hero-subtitle {
    text-align: center;
    color: #a5afc8;
    font-size: 16px;
    margin-top: 12px;
}
.glow-orb {
    position: fixed;
    width: 230px;
    height: 230px;
    border-radius: 50%;
    filter: blur(100px);
    opacity: 0.22;
    pointer-events: none;
    z-index: 0;
    animation: float 8s ease-in-out infinite;
}
.orb-one { background: #843dff; top: 15%; left: -100px; }
.orb-two { background: #00c8ff; bottom: 10%; right: -100px; animation-delay: 3s; }
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-45px); }
}
.glass-card {
    background: linear-gradient(135deg, rgba(255,255,255,0.085), rgba(255,255,255,0.025));
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 20px;
    padding: 24px;
    backdrop-filter: blur(18px);
    box-shadow: 0 10px 35px rgba(0,0,0,0.18);
    transition: all 0.3s ease;
}
.glass-card:hover {
    border-color: rgba(155,120,255,0.55);
    transform: translateY(-4px);
    box-shadow: 0 15px 40px rgba(92,50,190,0.15);
}
.card-label {
    color: #aab4ce;
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.card-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: 800;
    margin-top: 9px;
}
.section-heading {
    font-size: 23px;
    font-weight: 750;
    color: #ffffff;
    margin-top: 28px;
    margin-bottom: 16px;
}
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: #111a30 !important;
    border: 1px solid #34415f !important;
    border-radius: 11px !important;
    color: white !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #a477ff !important;
    box-shadow: 0 0 0 2px rgba(164,119,255,0.15);
}
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stDownloadButton"] > button {
    background: linear-gradient(110deg, #7c3aed, #5265ff, #08b8e8);
    background-size: 200% auto;
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 50px;
    font-weight: 750;
    font-size: 16px;
    width: 100%;
    box-shadow: 0 5px 25px rgba(106,75,255,0.3);
    transition: all 0.3s ease;
}
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stDownloadButton"] > button:hover {
    background-position: right center;
    transform: translateY(-3px);
    box-shadow: 0 8px 30px rgba(65,130,255,0.45);
    color: white;
    border: none;
}
.ai-loader {
    width: 74px;
    height: 74px;
    margin: 20px auto;
    border-radius: 50%;
    border: 5px solid rgba(255,255,255,0.09);
    border-top: 5px solid #a477ff;
    border-right: 5px solid #28d5ff;
    animation: spin 1s linear infinite;
    box-shadow: 0 0 25px rgba(128,80,255,0.35);
}
@keyframes spin { to { transform: rotate(360deg); } }
.loading-text {
    text-align: center;
    color: #d9d8ff;
    font-size: 17px;
    font-weight: 650;
    animation: pulse 1.5s ease-in-out infinite;
}
@keyframes pulse {
    0%,100% { opacity: 0.45; }
    50% { opacity: 1; }
}
.report-box {
    background: rgba(255,255,255,0.045);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 17px;
    padding: 23px;
    margin-bottom: 15px;
}
@media(max-width: 700px) {
    .hero-title { letter-spacing: -1px; }
    .glass-card { padding: 17px; }
}
</style>

<div class="glow-orb orb-one"></div>
<div class="glow-orb orb-two"></div>
""", unsafe_allow_html=True)


# -----------------------------------------
# HERO SECTION
# -----------------------------------------

st.markdown("""
<div style="text-align:center; margin-bottom:35px;">
    <div style="
        display:inline-block;
        background:rgba(125,90,255,0.15);
        border:1px solid rgba(155,125,255,0.35);
        border-radius:30px;
        padding:8px 18px;
        color:#c8b6ff;
        font-size:12px;
        font-weight:700;
        letter-spacing:1.5px;
        margin-bottom:20px;
    ">
        ✦ NEXT-GENERATION AI RECRUITMENT INTELLIGENCE
    </div>
    <div class="hero-title">Talent Market Scout</div>
    <div class="hero-subtitle">
        Discover talent trends. Analyse job markets. Make smarter hiring decisions with AI.
    </div>
</div>
""", unsafe_allow_html=True)


# -----------------------------------------
# INITIALIZE SESSION STATE
# -----------------------------------------

defaults = {
    "thread_id": None,
    "result": None,
    "paused": False,
    "questions": [],
    "last_request": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# -----------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------

def infer_field_from_question(question: str) -> str:
    q = question.lower()
    role_keywords = ("role", "type", "engineer", "developer", "analyst", "manager", "specialization")
    if any(word in q for word in role_keywords):
        return "role"
    return "location"


def start_new_request(role: str, location: str, seniority: str, currency: str):
    thread_id = str(uuid.uuid4())
    st.session_state.thread_id = thread_id
    st.session_state.last_request = {
        "role": role,
        "location": location,
        "seniority": seniority,
        "currency": currency,
    }

    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "role": role,
        "location": location,
        "seniority": seniority,
        "work_mode": "Any",
        "currency": currency,
        "clarification_answers": {},
        "clarification_complete": False,
        "postings": [],
        "search_attempts": 0,
        "target_postings": 20,
        "errors": [],
        "assumptions": [],
        "run_notes": [],
    }

    return graph.invoke(initial_state, config=config)


def display_result(result: dict):
    brief = result.get("brief_json", {})
    analysis = result.get("analysis_results", {})

    st.markdown(
        '<div class="section-heading">✨ Your Market Intelligence Report</div>',
        unsafe_allow_html=True
    )

    # Top KPI Metrics
    m1, m2, m3 = st.columns(3)

    with m1:
        st.markdown(f"""
        <div class="glass-card">
            <div class="card-label">Job Postings Analysed</div>
            <div class="card-value">{analysis.get('total_postings', 0)}</div>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="glass-card">
            <div class="card-label">Salary Disclosed</div>
            <div class="card-value">{analysis.get('salary_disclosure_percentage', 0)}%</div>
        </div>
        """, unsafe_allow_html=True)

    with m3:
        outlook_data = brief.get("hiring_outlook", {})
        outlook = outlook_data.get("rating", "Unavailable")
        st.markdown(f"""
        <div class="glass-card">
            <div class="card-label">Hiring Outlook</div>
            <div class="card-value" style="font-size:24px">{outlook}</div>
        </div>
        """, unsafe_allow_html=True)

    # Summary
    st.markdown('<div class="section-heading">📊 Market Summary</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="report-box">{brief.get("summary", "No summary available.")}</div>',
        unsafe_allow_html=True
    )

    # Skills Bar Chart (Fixed DataFrame with Skill labels)
    skills = analysis.get("top_skills", [])
    if skills:
        st.markdown('<div class="section-heading">🚀 Top In-Demand Skills</div>', unsafe_allow_html=True)
        skills_df = pd.DataFrame(skills, columns=["Skill", "Postings"])
        st.bar_chart(
            skills_df,
            x="Skill",
            y="Postings",
            x_label="Skill",
            y_label="Number of postings"
        )

    # Salary Intelligence
    salary = analysis.get("salary_statistics", {})
    st.markdown('<div class="section-heading">💰 Salary Intelligence</div>', unsafe_allow_html=True)

    if salary.get("median") is not None:
        currency = (
            brief.get("recommendations", {}).get("currency")
            or (st.session_state.last_request or {}).get("currency", "INR")
        )

        st.markdown('<div class="report-box">', unsafe_allow_html=True)
        st.metric(
            "Estimated median of disclosed posting midpoints",
            f"{currency} {salary['median']:,.0f}"
        )
        st.write(
            f"Middle 50% range: **{currency} {salary['q1']:,.0f} – {currency} {salary['q3']:,.0f}**"
        )
        st.caption(
            "Computed from disclosed salary-range midpoints across postings with pay data. "
            "Not an employee compensation survey."
        )
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Salary information was not disclosed in the collected postings.")

    # Recommendations
    st.markdown('<div class="section-heading">🎯 Hiring Recommendations</div>', unsafe_allow_html=True)
    recommendations = brief.get("recommendations", {})

    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    st.write("**Suggested job title:** " + recommendations.get("suggested_job_title", "Unavailable"))
    top_rec_skills = recommendations.get("top_skills", [])
    if top_rec_skills:
        st.write("**Recommended skills to lead JD with:** " + ", ".join(top_rec_skills))
    st.markdown('</div>', unsafe_allow_html=True)

    # Full Markdown Report
    st.markdown('<div class="section-heading">📄 Complete Market Report</div>', unsafe_allow_html=True)
    report_md = result.get("brief_markdown", "")
    st.markdown('<div class="report-box">', unsafe_allow_html=True)
    st.markdown(report_md)
    st.markdown('</div>', unsafe_allow_html=True)

    # Dual Download Buttons (Markdown + JSON)
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "⬇ Download Market Report (Markdown)",
            data=report_md,
            file_name="brief.md",
            mime="text/markdown",
            use_container_width=True
        )
    with dl2:
        st.download_button(
            "⬇ Download Structured Brief (JSON)",
            data=json.dumps(brief, indent=2),
            file_name="brief.json",
            mime="application/json",
            use_container_width=True
        )

    # Structured JSON Inspector
    with st.expander("🧩 View Structured JSON Output (Pydantic Schema)"):
        st.json(brief)

    # Posting Table (Cleaned Columns)
    with st.expander("🔎 Explore collected job postings"):
        postings = result.get("postings", [])
        if postings:
            df = pd.DataFrame(postings)
            preferred_cols = [
                col for col in ["title", "company", "location", "salary_min", "salary_max", "created", "url"]
                if col in df.columns
            ]
            st.dataframe(
                df[preferred_cols] if preferred_cols else df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "url": st.column_config.LinkColumn("Job Posting URL")
                }
            )
        else:
            st.info("No postings were collected.")

    # Execution Metadata
    with st.expander("⚙️ Execution details & Run Notes"):
        st.write("**Thread ID:**", st.session_state.thread_id)
        st.write("**Search attempts:**", result.get("search_attempts", 0))
        st.write("**Assumptions:**", result.get("assumptions", []))
        st.write("**Run notes:**", result.get("run_notes", []))
        st.write("**Errors:**", result.get("errors", []))


# -----------------------------------------
# INPUT FORM
# -----------------------------------------

st.markdown("""
<div class="glass-card">
    <div style="font-size:23px; font-weight:750;">🎯 Find Your Talent Market</div>
    <p style="color:#a5afc8; margin-top:8px;">
        Tell us what kind of talent you are looking for. Our AI agent will research the market for you.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")

with st.form("scout_form"):
    col1, col2 = st.columns(2)

    with col1:
        role = st.text_input("💼 Job Role", placeholder="e.g. Data Analyst")
        seniority = st.selectbox("👨‍💻 Experience Level", ["Any", "Fresher", "Junior", "Mid-Level", "Senior"])

    with col2:
        location = st.text_input("📍 Location", placeholder="e.g. Bangalore")
        currency = st.selectbox("💰 Currency", ["INR", "USD", "GBP", "EUR"])

    submitted = st.form_submit_button("✦  Analyse Talent Market")


# -----------------------------------------
# RUN AGENT WITH LOADING INDICATOR
# -----------------------------------------

if submitted:
    if not role.strip() or not location.strip():
        st.warning("Please enter both job role and location.")
    else:
        st.session_state.result = None
        st.session_state.paused = False
        st.session_state.questions = []

        loader = st.empty()
        loader.markdown("""
        <div class="glass-card" style="text-align:center; padding:35px;">
            <div class="ai-loader"></div>
            <div class="loading-text">Your AI Scout is working...</div>
            <p style="color:#a5afc8; margin-top:12px;">
                Searching job markets • Analysing skills • Preparing intelligence report
            </p>
        </div>
        """, unsafe_allow_html=True)

        try:
            result = start_new_request(role.strip(), location.strip(), seniority, currency)
            st.session_state.result = result

            if "__interrupt__" in result:
                st.session_state.paused = True
                st.session_state.questions = result["__interrupt__"][0].value["questions"]

            loader.empty()

        except Exception as exc:
            loader.empty()
            st.error(f"Something went wrong: {str(exc)}")


# -----------------------------------------
# HUMAN CLARIFICATION (HITL PAUSE)
# -----------------------------------------

if st.session_state.paused:
    st.markdown("""
    <div class="glass-card">
        <h3>🤖 Your AI Scout needs a little clarification</h3>
        <p style="color:#a5afc8;">
            Please provide additional information so we can deliver a more accurate market report.
        </p>
    </div>
    """, unsafe_allow_html=True)

    raw_answers = {}

    with st.form("clarification_form"):
        for i, question in enumerate(st.session_state.questions):
            raw_answers[i] = st.text_input(question, key=f"answer_{i}")

        resume_clicked = st.form_submit_button("Continue Analysis →")

    if resume_clicked:
        if not all(val.strip() for val in raw_answers.values()):
            st.warning("Please answer all clarification questions.")
        else:
            clarification = {
                "questions_asked": list(st.session_state.questions),
                "answers_received": [raw_answers[i].strip() for i in range(len(st.session_state.questions))],
            }
            for i, question in enumerate(st.session_state.questions):
                field = infer_field_from_question(question)
                clarification[field] = raw_answers[i].strip()

            config = {"configurable": {"thread_id": st.session_state.thread_id}}

            loader = st.empty()
            loader.markdown("""
            <div class="glass-card" style="text-align:center;">
                <div class="ai-loader"></div>
                <div class="loading-text">Resuming your AI Scout...</div>
            </div>
            """, unsafe_allow_html=True)

            try:
                result = graph.invoke(Command(resume=clarification), config=config)
                st.session_state.result = result
                st.session_state.paused = "__interrupt__" in result

                if st.session_state.paused:
                    st.session_state.questions = result["__interrupt__"][0].value["questions"]

                loader.empty()
                st.rerun()

            except Exception as exc:
                loader.empty()
                st.error(f"Unable to resume: {exc}")


# -----------------------------------------
# DISPLAY FINAL REPORT
# -----------------------------------------

if (
    st.session_state.result
    and not st.session_state.paused
    and st.session_state.result.get("brief_json")
):
    st.divider()
    display_result(st.session_state.result)


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.markdown("""
<div style="
    text-align:center;
    margin-top:65px;
    padding:25px;
    border-top:1px solid rgba(255,255,255,0.1);
    color:#7e8ba8;
    font-size:13px;
">
    <div style="font-size:17px; color:#c4b5fd; font-weight:750;">✦ TALENT MARKET SCOUT</div>
    AI-powered recruitment intelligence<br><br>
    Built with Python • LangGraph • Groq • Streamlit
</div>
""", unsafe_allow_html=True)
