import os
import streamlit as st

from resume_parser import extract_resume_text
from skills_extractor import extract_skills
from job_fetcher import fetch_jobs
from recommender import rank_jobs

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Job Recommender — India",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: black !important;
    font-family: 'Inter', sans-serif;
}
[data-testid="stHeader"] { background: transparent !important; }

.page-title { font-size: 2rem; font-weight: 700; color: #1a1a2e; margin-bottom: .2rem; }
.page-sub   { color: #6b7280; font-size: 1rem; margin-bottom: 1.5rem; }

.skill-chip {
    display: inline-block;
    background: #ede9fe; color: #5b21b6;
    border: 1px solid #c4b5fd; border-radius: 999px;
    padding: .2rem .75rem; font-size: .8rem; font-weight: 500;
    margin: .2rem .15rem;
}
.matched-chip {
    display: inline-block;
    background: #dcfce7; color: #166534;
    border: 1px solid #86efac; border-radius: 999px;
    padding: .2rem .65rem; font-size: .78rem; font-weight: 500;
    margin: .15rem .1rem;
}
.source-badge {
    display: inline-block;
    padding: .25rem .85rem; border-radius: 999px;
    font-size: .78rem; font-weight: 600; margin-bottom: .8rem;
}
.source-live    { background:#dcfce7; color:#166534; border:1px solid #86efac; }
.source-offline { background:#fef9c3; color:#854d0e; border:1px solid #fde047; }

.job-card {
    background: white; border: 1px solid #e5e7eb; border-radius: 12px;
    padding: 1.2rem 1.5rem; margin-bottom: .9rem;
    box-shadow: 0 1px 3px rgba(0,0,0,.06);
}
.job-title { font-size: 1.05rem; font-weight: 700; color: #1a1a2e; }
.job-meta  { color: #6b7280; font-size: .85rem; margin: .25rem 0 .5rem; }
.score-bar-wrap { background: #f3f4f6; border-radius: 999px; height: 8px; margin: .4rem 0 .6rem; }
.section-card {
    background: white; border: 1px solid #e5e7eb; border-radius: 12px;
    padding: 1.2rem 1.4rem; margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown('<div class="page-title">🎯 Job Recommender — India</div>', unsafe_allow_html=True)
st.markdown('<div class="page-sub">Upload your resume — jobs are fetched based on your skills and preferred location.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar — API keys + jobs count only
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    st.markdown("#### 🔑 Adzuna API (Free)")
    st.caption("Get free keys at [developer.adzuna.com](https://developer.adzuna.com)")

    adzuna_id = st.text_input(
        "App ID", value=os.environ.get("ADZUNA_APP_ID", ""),
        placeholder="your_app_id", label_visibility="visible"
    )
    adzuna_key = st.text_input(
        "App Key", value=os.environ.get("ADZUNA_APP_KEY", ""),
        placeholder="your_app_key", type="password", label_visibility="visible"
    )

    if adzuna_id:
        os.environ["ADZUNA_APP_ID"] = adzuna_id
    if adzuna_key:
        os.environ["ADZUNA_APP_KEY"] = adzuna_key

    if adzuna_id and adzuna_key:
        st.success("Adzuna keys set — live jobs enabled ✓")
    else:
        st.warning("No keys → using dummy jobs")

    st.markdown("---")

    st.markdown("#### 📄 Jobs to fetch")
    num_jobs = st.selectbox("Count", [5, 8, 10, 15], index=1, label_visibility="collapsed")

# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------
col1, col2 = st.columns([1, 1.6], gap="large")

with col1:
    st.markdown("#### Upload Resume (PDF)")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    search_btn = False

    if uploaded_file:
        # Location picker — in main UI, not sidebar
        st.markdown("#### 📍 Preferred Location")
        location = st.selectbox(
            "City", [
                "India",
                "Bangalore",
                "Mumbai",
                "Hyderabad",
                "Delhi",
                "Chennai",
                "Pune",
                "Kolkata",
                "Ahmedabad",
                "Noida",
                "Gurgaon",
            ],
            label_visibility="collapsed"
        )

        search_btn = st.button("🔍 Find Matching Jobs", use_container_width=True)

with col2:
    if not uploaded_file:
        st.info("👈 Upload your resume PDF to get started.")
    else:
        # Parse resume once per file
        if st.session_state.get("last_file") != uploaded_file.name:
            with st.spinner("Reading resume..."):
                try:
                    resume_text = extract_resume_text(uploaded_file)
                    st.session_state["resume_text"] = resume_text
                    st.session_state["last_file"] = uploaded_file.name
                    st.session_state.pop("skills", None)
                except Exception as e:
                    st.error(f"Resume parsing failed: {e}")
                    st.stop()

        resume_text = st.session_state["resume_text"]

        # Extract skills once per file
        if "skills" not in st.session_state:
            with st.spinner("Extracting skills from resume..."):
                skills = extract_skills(resume_text)
                st.session_state["skills"] = skills

        skills = st.session_state["skills"]

        st.markdown("#### ✅ Skills Extracted from Resume")
        if skills:
            st.markdown(
                '<div class="section-card">' +
                "".join(f'<span class="skill-chip">{s}</span>' for s in skills) +
                "</div>",
                unsafe_allow_html=True,
            )
            st.caption(f"{len(skills)} skills detected — jobs will be fetched and ranked based on these skills")
        else:
            st.warning("No skills detected. Ensure your resume PDF has selectable text (not a scanned image).")

# ---------------------------------------------------------------------------
# Search + Results — driven purely by extracted skills, no role input
# ---------------------------------------------------------------------------
if search_btn:
    resume_text = st.session_state.get("resume_text", "")
    skills      = st.session_state.get("skills", [])

    if not skills:
        st.warning("No skills found in your resume. Please upload a resume with selectable text.")
        st.stop()

    # Use top 3 skills as the search query — concise enough for Adzuna
    top_skills = skills[:3]
    skill_query = " ".join(top_skills)

    with st.spinner(f"Fetching jobs based on your skills in {location}..."):
        try:
            jobs, source = fetch_jobs(skill_query, location=location, num_jobs=num_jobs)
        except RuntimeError as e:
            st.error(f"❌ {e}")
            st.stop()

    with st.spinner("Ranking jobs by resume skill match..."):
        ranked = rank_jobs(resume_text, jobs)

    # Source badge
    badge_class = "source-live" if "Adzuna" in source else "source-offline"
    icon = "🟢" if "Adzuna" in source else "🟡"
    st.markdown(f'<span class="source-badge {badge_class}">{icon} {source}</span>', unsafe_allow_html=True)

    skill_tags = " · ".join(f"`{s}`" for s in top_skills)
    st.markdown(f"### Results for {skill_tags} · 📍 {location} &nbsp; ({len(ranked)} jobs)")

    for i, job in enumerate(ranked, 1):
        score_pct = int(job.get("score", 0.0) * 100)
        matched   = job.get("matched_skills", [])

        if score_pct >= 60:
            bar_css = "background:linear-gradient(90deg,#059669,#34d399)"
            badge = "🟢"
            label = "Strong Match"
        elif score_pct >= 35:
            bar_css = "background:linear-gradient(90deg,#d97706,#fbbf24)"
            badge = "🟡"
            label = "Partial Match"
        else:
            bar_css = "background:linear-gradient(90deg,#dc2626,#f87171)"
            badge = "🔴"
            label = "Low Match"

        chips = "".join(f'<span class="matched-chip">✓ {s}</span>' for s in matched)

        st.markdown(f"""
        <div class="job-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;">
                <div style="flex:1;">
                    <div class="job-title">{i}. {job.get('title','')}</div>
                    <div class="job-meta">
                        🏢 <b>{job.get('company','')}</b> &nbsp;·&nbsp;
                        📍 {job.get('location','')} &nbsp;·&nbsp;
                        💼 {job.get('type','')}
                    </div>
                </div>
                <div style="text-align:right;white-space:nowrap;">
                    <div style="font-size:1.2rem;font-weight:700;color:#1a1a2e;">{badge} {score_pct}%</div>
                    <div style="font-size:.72rem;color:#6b7280;">{label}</div>
                </div>
            </div>
            <div class="score-bar-wrap">
                <div style="height:8px;border-radius:999px;width:{score_pct}%;{bar_css};"></div>
            </div>
            <div style="font-size:.85rem;color:#374151;line-height:1.5;margin:.3rem 0 .6rem;">{job.get('description','')}</div>
            {"<div style='margin:.3rem 0 .5rem;'><span style='font-size:.75rem;color:#6b7280;font-weight:600;text-transform:uppercase;letter-spacing:.05em;'>Matched Skills&nbsp;</span><br>" + chips + "</div>" if chips else ""}
            <a href="{job.get('link','#')}" target="_blank"
               style="display:inline-block;margin-top:.5rem;padding:.35rem 1rem;background:#7c3aed;color:white;
                      border-radius:8px;font-size:.82rem;font-weight:600;text-decoration:none;">
               Apply Now →
            </a>
        </div>
        """, unsafe_allow_html=True)