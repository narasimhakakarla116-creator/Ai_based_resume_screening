import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import utils

# ─────────────────────────────────────────────
#  Utility: ensure DataFrame list columns work
# ─────────────────────────────────────────────
def safe_list(val):
    """Ensure DataFrame list-columns are returned as actual Python lists."""
    if isinstance(val, list):
        return val
    if hasattr(val, 'tolist'):
        return val.tolist()
    return []

# ─────────────────────────────────────────────
#  Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Screening & Ranking Dashboard",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
#  Job Description Templates
# ─────────────────────────────────────────────
TEMPLATES = {
    "Frontend Engineer": {
        "desc": "We are looking for a Frontend Engineer with at least 3 years of experience. The ideal candidate should have strong proficiency in HTML, CSS, JavaScript, TypeScript, React, TailwindCSS, and Figma. Experience in UI/UX design and Git is highly desirable. Bachelor's degree in Computer Science or equivalent required.",
        "role": "Frontend Engineer"
    },
    "Data Scientist": {
        "desc": "Looking for a Data Scientist with 4+ years of experience. Required skills include Python, SQL, Pandas, NumPy, Scikit-learn, PyTorch, and Machine Learning. The candidate will work on developing NLP algorithms and statistical models. Master's degree in Data Science, CS, or quantitative field is preferred.",
        "role": "Data Scientist"
    },
    "DevOps Engineer": {
        "desc": "DevOps Engineer required with 5+ years of experience. Must have hands-on experience with AWS cloud services, Docker containers, Kubernetes (k8s) clustering, Terraform for IaC, Ansible, Linux systems administration, and Git. Candidates must be fluent in designing and managing CI/CD pipelines.",
        "role": "DevOps Engineer"
    },
    "Product Manager": {
        "desc": "Seeking an experienced Product Manager with 5+ years of experience. Must have experience leading cross-functional teams in an Agile environment using Scrum frameworks. Strong skills in JIRA, product management, wireframing, and stakeholder communication are required.",
        "role": "Product Manager"
    }
}

# ─────────────────────────────────────────────
#  Demo Resumes
# ─────────────────────────────────────────────
DEMO_RESUMES = [
    {
        "name": "Sarah Jenkins",
        "filename": "Sarah_Jenkins_Resume.pdf",
        "text": """
        Sarah Jenkins
        Data Scientist | ML Specialist
        Email: sarah.jenkins@email.com | Phone: 555-019-2834 | GitHub: github.com/sarahj | LinkedIn: linkedin.com/in/sarah-jenkins
        
        Summary:
        Highly motivated Data Scientist with 5 years of experience building predictive models and data pipelines. Expert in Python programming and statistical analysis.
        
        Education:
        M.S. in Data Science - Stanford University
        
        Skills:
        Python, SQL, Pandas, NumPy, Scikit-learn, PyTorch, Machine Learning, Deep Learning, NLP, Tableau, Git, Communication, Teamwork
        
        Experience:
        Senior Data Scientist at TechCorp (2023 - Present)
        - Led a team of data engineers to build NLP matching search engines.
        - Designed machine learning models increasing recommendation accuracy by 25%.
        - Programmed production APIs using Python and Flask.
        
        Data Analyst at FinSolutions (2021 - 2023)
        - Analyzed financial transactions using Python, SQL, and Pandas.
        - Designed client-facing analytics dashboards using Tableau.
        """
    },
    {
        "name": "Michael Chang",
        "filename": "Michael_Chang_Resume.pdf",
        "text": """
        Michael Chang
        Senior DevOps Engineer
        Email: michael.c@email.com | Phone: 555-022-9871 | GitHub: github.com/mchang-dev | LinkedIn: linkedin.com/in/mchang-devops
        
        Summary:
        DevOps Engineer with 8 years of experience in cloud architecture, containers orchestration, and continuous integration. Strong advocate for infrastructure as code.
        
        Education:
        B.S. in Computer Science - UC Berkeley
        
        Skills:
        AWS, Docker, Kubernetes, Terraform, Ansible, Jenkins, Git, Linux, Bash, Python, CI/CD, Prometheus, Grafana, Collaboration
        
        Experience:
        Principal DevOps Engineer at CloudScale (2022 - Present)
        - Managed Kubernetes clusters scaling to 500+ microservices on AWS.
        - Wrote Terraform scripts reducing provisioning times by 60%.
        - Designed CI/CD deployment pipelines using Jenkins and GitLab.
        
        DevOps Engineer at AppDynamics (2018 - 2022)
        - Maintained Linux infrastructure and monitored system health using Prometheus.
        - Implemented Docker image builds and improved deploy scripts.
        """
    },
    {
        "name": "Emily Rodriguez",
        "filename": "Emily_Rodriguez_Resume.pdf",
        "text": """
        Emily Rodriguez
        Frontend Developer | UI Designer
        Email: emily.r@email.com | Phone: 555-045-8821 | GitHub: github.com/emilyrod | LinkedIn: linkedin.com/in/emily-r
        
        Summary:
        Creative Frontend Engineer with 3 years of experience specializing in building responsive, pixel-perfect web interfaces. Strong interest in UX design and animations.
        
        Education:
        B.S. in Software Engineering - UT Austin
        
        Skills:
        React, JavaScript, TypeScript, HTML, CSS, TailwindCSS, Redux, Figma, Git, UI/UX, Wireframing, Prototyping, Communication, Agile
        
        Experience:
        Frontend Engineer at PixelPerfect Agency (2024 - Present)
        - Developed core web interfaces using React and TypeScript.
        - Collaborated with UI design team to translate Figma mockups into reusable styled code using TailwindCSS.
        - Integrated RESTful APIs and managed global state using Redux.
        
        Junior Frontend Developer at StartUp Hub (2023 - 2024)
        - Built landing pages using HTML, CSS, JavaScript, and Bootstrap.
        - Participated in Agile Scrum meetings and worked on GitHub repositories.
        """
    },
    {
        "name": "David Kim",
        "filename": "David_Kim_Resume.pdf",
        "text": """
        David Kim
        Junior Software Developer
        Email: david.kim@email.com | Phone: 555-098-7654 | GitHub: github.com/dkim-web | LinkedIn: linkedin.com/in/david-kim
        
        Summary:
        Aspiring Software Engineer and recent web development bootcamp graduate. Eager to contribute coding skills to a collaborative dev team.
        
        Education:
        Full-Stack Web Development Bootcamp Certificate - 2025
        
        Skills:
        HTML, CSS, JavaScript, React, Node.js, Bootstrap, Git, Communication, Teamwork, Problem Solving
        
        Experience:
        Freelance Web Developer (2025)
        - Developed custom WordPress and simple HTML/CSS websites for local small businesses.
        - Implemented Git version control and deployed sites on Netlify.
        """
    }
]

# ─────────────────────────────────────────────
#  Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Outfit', sans-serif; }

    /* Gradient page header */
    .page-title {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.4rem;
        letter-spacing: -0.5px;
        line-height: 1.2;
    }
    .page-subtitle {
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    /* Summary metric cards */
    .metric-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 20px 16px;
        text-align: center;
        transition: all 0.25s ease;
    }
    .metric-card:hover {
        border-color: rgba(77,150,255,0.3);
        background: rgba(30,41,59,0.9);
    }
    .metric-val {
        font-size: 1.9rem;
        font-weight: 700;
        color: #38bdf8;
        margin-bottom: 4px;
    }
    .metric-lbl {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #94a3b8;
    }

    /* Contact info row */
    .contact-row {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        padding: 12px 16px;
        background: rgba(15,23,42,0.4);
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.06);
        margin-bottom: 16px;
    }
    .contact-item { font-size: 0.88rem; color: #e2e8f0; }

    /* Skill tags */
    .skill-tag {
        display: inline-block;
        padding: 5px 13px;
        border-radius: 50px;
        font-size: 12.5px;
        font-weight: 600;
        margin: 3px 5px 3px 0;
        letter-spacing: 0.2px;
        transition: all 0.2s ease;
    }
    .skill-match  { background: rgba(16,185,129,0.12); color: #10b981; border: 1px solid rgba(16,185,129,0.25); }
    .skill-miss   { background: rgba(239,68,68,0.12);  color: #ef4444; border: 1px solid rgba(239,68,68,0.25); }
    .skill-extra  { background: rgba(56,189,248,0.12); color: #38bdf8; border: 1px solid rgba(56,189,248,0.25); }
    .skill-tag:hover { transform: scale(1.04); }

    /* Verdict badge */
    .verdict {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 10px;
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .verdict-highly   { background: rgba(16,185,129,0.15); color: #10b981; border:1px solid rgba(16,185,129,0.3); }
    .verdict-strong   { background: rgba(56,189,248,0.15); color: #38bdf8; border:1px solid rgba(56,189,248,0.3); }
    .verdict-potential{ background: rgba(245,158,11,0.15); color: #f59e0b; border:1px solid rgba(245,158,11,0.3); }
    .verdict-not      { background: rgba(239,68,68,0.15);  color: #ef4444; border:1px solid rgba(239,68,68,0.3);  }

    /* Section label */
    .section-label {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        color: #64748b;
        margin-bottom: 6px;
        margin-top: 4px;
    }

    /* Tab styling */
    button[data-baseweb="tab"] {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 📄 Resume Screener")
    st.caption("AI-powered ATS scoring & candidate ranking")
    st.divider()

    # ── SECTION 1: Upload Resumes ───────────────
    st.markdown("### 1️⃣  Upload Resumes")
    uploaded_files = st.file_uploader(
        "Upload candidate PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload one or more resume PDFs. The system will extract and analyze each one automatically."
    )

    st.divider()

    # ── SECTION 2: Job Description ──────────────
    st.markdown("### 2️⃣  Job Description")
    template_option = st.selectbox(
        "Use a template or start blank",
        options=["Custom (Blank)"] + list(TEMPLATES.keys()),
        index=1
    )

    default_jd, default_role = "", ""
    if template_option != "Custom (Blank)":
        default_jd = TEMPLATES[template_option]["desc"]
        default_role = TEMPLATES[template_option]["role"]

    job_role = st.text_input(
        "Job Role Title",
        value=default_role,
        placeholder="e.g., Senior Data Scientist"
    )
    job_desc = st.text_area(
        "Job Requirements",
        value=default_jd,
        height=180,
        placeholder="Paste the job description here..."
    )

    st.divider()

    # ── SECTION 3: ATS Weights ──────────────────
    st.markdown("### 3️⃣  ATS Score Weights")
    st.caption("Adjust how each factor contributes to the final ATS score.")

    w_semantic   = st.slider("Semantic Context",       0, 100, 40, 5)
    w_skill      = st.slider("Skill Keyword Match",    0, 100, 40, 5)
    w_experience = st.slider("Experience & Education", 0, 100, 20, 5)

    weights = {
        "semantic":    float(w_semantic),
        "skill":       float(w_skill),
        "experience":  float(w_experience)
    }

    st.divider()

    # ── SECTION 4: API Key ──────────────────────
    st.markdown("### 4️⃣  AI Configuration")
    gemini_api_key = st.text_input(
        "Gemini API Key (optional)",
        type="password",
        help="Add a Gemini API key for live AI-generated summaries and interview questions. Without a key, smart rule-based evaluations are used."
    )
    st.markdown(
        '<a href="https://aistudio.google.com/" target="_blank" '
        'style="font-size:0.8rem; color:#38bdf8; text-decoration:none;">'
        '🔑 Get a free Gemini API Key</a>',
        unsafe_allow_html=True
    )

    st.divider()

    # ── SECTION 5: Controls ─────────────────────
    st.markdown("### ⚙️  Controls")
    if st.button("🔄 Reset / Clear All Data", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


# ═══════════════════════════════════════════════
#  SESSION STATE INIT
# ═══════════════════════════════════════════════
if 'use_demo' not in st.session_state:
    st.session_state.use_demo = False

if uploaded_files:
    st.session_state.use_demo = False


# ═══════════════════════════════════════════════
#  MAIN HEADER
# ═══════════════════════════════════════════════
st.markdown('<div class="page-title">📄 AI Resume Screening & Ranking System</div>', unsafe_allow_html=True)
st.markdown('<div class="page-subtitle">Intelligent ATS candidate scoring, skill parsing, and recruitment analytics using NLP</div>', unsafe_allow_html=True)
st.divider()


# ═══════════════════════════════════════════════
#  BUILD CANDIDATE DATA
# ═══════════════════════════════════════════════
candidates_data = []

# When demo mode is active, auto-fill a sensible job description if the user
# hasn't typed one so that ATS scoring always produces meaningful results.
DEMO_JD = TEMPLATES["Data Scientist"]["desc"]
DEMO_ROLE = TEMPLATES["Data Scientist"]["role"]

if st.session_state.use_demo:
    if not job_desc.strip():
        job_desc = DEMO_JD
    if not job_role.strip():
        job_role = DEMO_ROLE
    for resume in DEMO_RESUMES:
        cand_info = utils.extract_contact_info(resume["text"])
        cand_info["filename"] = resume["filename"]
        cand_info["raw_text"] = resume["text"]
        cand_info["name"]     = resume["name"]
        candidates_data.append(cand_info)

elif uploaded_files:
    with st.spinner("⏳ Extracting text and parsing resume features..."):
        for file in uploaded_files:
            text      = utils.extract_text_from_pdf(file)
            cand_info = utils.extract_contact_info(text)
            cand_info["filename"] = file.name
            cand_info["raw_text"] = text
            if cand_info["name"] == "Unknown Candidate":
                cand_info["name"] = (
                    file.name.rsplit('.', 1)[0]
                    .replace('_', ' ').replace('-', ' ').title()
                )
            candidates_data.append(cand_info)


# ═══════════════════════════════════════════════
#  WELCOME SCREEN (no data loaded)
# ═══════════════════════════════════════════════
if not candidates_data:
    col_info, col_demo = st.columns([3, 2])

    with col_info:
        st.subheader("🚀 Welcome — How to Get Started")
        st.markdown("""
**Step 1 — Upload Resumes:** Use the **sidebar** to upload one or more candidate PDF resumes.

**Step 2 — Set Job Description:** Pick a template or paste your own job requirements.

**Step 3 — Adjust Weights:** Tune how much semantic context, skill keywords, and experience contribute to the final ATS score.

**Step 4 — Analyze:** The dashboard will automatically score, rank, and profile every candidate.

---

**Core Capabilities:**
- 🔢 **Dynamic ATS Scoring** — Semantic similarity + skill match + education/experience
- ⚖️ **Custom Weight Control** — Prioritise what matters most for each role
- 🔍 **Entity Extraction** — Auto-extracts name, email, phone, LinkedIn, and GitHub
- 📊 **Visual Score Breakdown** — Per-candidate bar charts and skill gap views
- ✨ **AI Screening Insights** — Smart candidate summaries and tailored interview questions
        """)

    with col_demo:
        st.subheader("🧪 Try the Demo")
        st.info(
            "No resumes yet? Load 4 pre-built candidate profiles matched against a "
            "standard job description instantly.",
            icon="💡"
        )
        if st.button("▶️ Load Sample Candidates & Job Description", use_container_width=True, type="primary"):
            st.session_state.use_demo = True
            st.rerun()

    st.stop()


# ═══════════════════════════════════════════════
#  DASHBOARD (data loaded)
# ═══════════════════════════════════════════════

# ── Score all candidates ────────────────────────
analysis_results = []
for cand in candidates_data:
    metrics = utils.calculate_ats_metrics(cand["raw_text"], job_desc, weights)
    analysis_results.append({**cand, **metrics})

df = pd.DataFrame(analysis_results)
if "total_score" not in df.columns or df.empty:
    st.error("⚠️ Could not compute ATS scores. Please check your job description and try again.")
    st.stop()
df = df.sort_values("total_score", ascending=False).reset_index(drop=True)

total_candidates = len(df)
top_score        = df.iloc[0]["total_score"]
avg_score        = round(df["total_score"].mean(), 1)
top_candidate    = df.iloc[0]["name"]


# ── Summary Metrics Row ─────────────────────────
st.markdown("#### 📌 Screening Overview")
m1, m2, m3, m4 = st.columns(4)
for col, label, value in [
    (m1, "Total Candidates",  total_candidates),
    (m2, "Top ATS Score",     f"{top_score}%"),
    (m3, "Average Score",     f"{avg_score}%"),
    (m4, "Top Candidate",     top_candidate),
]:
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-lbl">{label}</div>
        <div class="metric-val" style="font-size:{'1.5rem' if label=='Top Candidate' else '1.9rem'};">{value}</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ── Main Two-Column Layout ──────────────────────
col_left, col_right = st.columns([5, 7], gap="large")

# ─── LEFT: Rankings Panel ────────────────────────
with col_left:
    st.subheader("🏆 Candidate Rankings")

    # Rankings table
    ranking_df = df[["name", "years_exp", "total_score",
                      "semantic_score", "skill_score", "experience_score"]].copy()
    ranking_df.columns = ["Name", "Exp (yrs)", "ATS Score %",
                          "Semantic %", "Skills %", "Exp & Edu %"]
    ranking_df.index = range(1, len(ranking_df) + 1)

    st.dataframe(
        ranking_df.style.background_gradient(cmap="Blues", subset=["ATS Score %"]),
        use_container_width=True
    )

    st.divider()

    # Candidate selector
    st.markdown("#### 🔎 Inspect a Candidate")
    selected_name = st.selectbox(
        "Select candidate to view detailed profile:",
        options=df["name"].tolist(),
        label_visibility="collapsed"
    )

    st.divider()

    # Export button
    st.markdown("#### 📥 Export Report")
    csv_df = df[["name","email","phone","years_exp","candidate_edu",
                 "total_score","semantic_score","skill_score","experience_score"]].copy()
    csv_df.columns = ["Name","Email","Phone","Years Exp","Education",
                      "ATS Score","Semantic Match","Skill Match","Exp Match"]
    csv_data = csv_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Full Rankings as CSV",
        data=csv_data,
        file_name=f"ats_report_{job_role.lower().replace(' ','_') or 'screening'}.csv",
        mime="text/csv",
        use_container_width=True
    )


# ─── RIGHT: Candidate Detail Panel ───────────────
with col_right:
    selected_cand = df[df["name"] == selected_name].iloc[0]

    # ── Candidate Header ──
    st.subheader(f"👤  {selected_cand['name']}")

    # Contact info bar
    socials = []
    if selected_cand['linkedin']:
        socials.append(f"🔗 [LinkedIn]({selected_cand['linkedin']})")
    if selected_cand['github']:
        socials.append(f"💻 [GitHub]({selected_cand['github']})")
    social_str = " &nbsp;|&nbsp; ".join(socials) if socials else "No links found"

    st.markdown(f"""
    <div class="contact-row">
        <span class="contact-item">📧 <b>Email:</b> {selected_cand['email']}</span>
        <span class="contact-item">📞 <b>Phone:</b> {selected_cand['phone']}</span>
        <span class="contact-item">🌐 <b>Socials:</b> {social_str}</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────
    tab_scores, tab_skills, tab_ai, tab_resume = st.tabs([
        "📊  ATS Score Breakdown",
        "🛠️  Skill Analysis",
        "✨  AI Insights",
        "📄  Resume Text"
    ])

    # ══════════════════════════════════
    #  TAB 1 — ATS Score Breakdown
    # ══════════════════════════════════
    with tab_scores:
        st.markdown("##### Score Breakdown")

        categories = ["Overall ATS Match", "Semantic Similarity", "Skills Match", "Exp & Education"]
        scores     = [
            selected_cand["total_score"],
            selected_cand["semantic_score"],
            selected_cand["skill_score"],
            selected_cand["experience_score"]
        ]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=categories,
            x=scores,
            orientation='h',
            marker=dict(
                color=["#00f2fe", "#60a5fa", "#34d399", "#f43f5e"],
                line=dict(color='rgba(255,255,255,0.08)', width=1)
            ),
            text=[f"{s}%" for s in scores],
            textposition='auto',
        ))
        fig.update_layout(
            height=230,
            margin=dict(l=0, r=10, t=10, b=10),
            xaxis=dict(range=[0, 100], showgrid=False, showticklabels=False),
            yaxis=dict(autorange="reversed"),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0', family='Outfit')
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

        st.divider()

        # Experience & Education detail
        st.markdown("##### 🎓 Experience & Education")
        exp_c, edu_c = st.columns(2)

        with exp_c:
            st.markdown('<div class="section-label">Experience</div>', unsafe_allow_html=True)
            found_exp = selected_cand['years_exp']
            req_exp   = selected_cand['req_years']
            colour = "#10b981" if found_exp >= req_exp else "#f59e0b"
            st.markdown(f"""
            <div style="padding:14px; background:rgba(255,255,255,0.03); border-radius:10px;
                        border:1px solid rgba(255,255,255,0.07);">
                <div style="font-size:1.5rem; font-weight:700; color:{colour};">{found_exp} yrs found</div>
                <div style="font-size:0.82rem; color:#94a3b8; margin-top:4px;">Required: {req_exp} yrs</div>
            </div>
            """, unsafe_allow_html=True)

        with edu_c:
            st.markdown('<div class="section-label">Education</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div style="padding:14px; background:rgba(255,255,255,0.03); border-radius:10px;
                        border:1px solid rgba(255,255,255,0.07);">
                <div style="font-size:1.5rem; font-weight:700; color:#c084fc;">{selected_cand['candidate_edu']}</div>
                <div style="font-size:0.82rem; color:#94a3b8; margin-top:4px;">Required: {selected_cand['required_edu']}</div>
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════
    #  TAB 2 — Skill Analysis
    # ══════════════════════════════════
    with tab_skills:
        matched_skills = safe_list(selected_cand['matched_skills'])
        missing_skills = safe_list(selected_cand['missing_skills'])
        all_skills     = safe_list(selected_cand['all_skills'])
        extra_skills   = [s for s in all_skills if s not in matched_skills]

        # Matched
        st.markdown(f"##### ✅ Matched Skills &nbsp; `{len(matched_skills)}`")
        if matched_skills:
            html = "".join([f'<span class="skill-tag skill-match">{s}</span>' for s in matched_skills])
            st.markdown(f'<div style="margin-bottom:8px">{html}</div>', unsafe_allow_html=True)
        else:
            st.info("No matched skills found against this job description.")

        st.divider()

        # Missing
        st.markdown(f"##### ❌ Missing Required Skills &nbsp; `{len(missing_skills)}`")
        if missing_skills:
            html = "".join([f'<span class="skill-tag skill-miss">{s}</span>' for s in missing_skills])
            st.markdown(f'<div style="margin-bottom:8px">{html}</div>', unsafe_allow_html=True)
        else:
            st.success("All required skills from the job description are matched!")

        st.divider()

        # Extra / additional
        st.markdown(f"##### 🔵 Additional Candidate Skills &nbsp; `{len(extra_skills)}`")
        if extra_skills:
            html = "".join([f'<span class="skill-tag skill-extra">{s}</span>' for s in extra_skills])
            st.markdown(f'<div>{html}</div>', unsafe_allow_html=True)
        else:
            st.caption("No additional skills detected beyond the job description requirements.")

    # ══════════════════════════════════
    #  TAB 3 — AI Insights
    # ══════════════════════════════════
    with tab_ai:
        eval_key = f"ai_eval_{selected_cand['name']}_{hash(job_desc)}"
        if eval_key not in st.session_state:
            with st.spinner("⚡ Generating AI screening insights..."):
                st.session_state[eval_key] = utils.generate_ai_evaluation(
                    selected_cand["raw_text"],
                    job_desc,
                    api_key=gemini_api_key
                )

        ai_eval = st.session_state[eval_key]
        verdict = ai_eval["verdict"]

        # Pick badge class
        if "highly" in verdict.lower():
            badge_cls = "verdict-highly"
        elif "strong" in verdict.lower():
            badge_cls = "verdict-strong"
        elif "not" in verdict.lower():
            badge_cls = "verdict-not"
        else:
            badge_cls = "verdict-potential"

        # Verdict + Summary card
        st.markdown("##### Recruiter Verdict")
        st.markdown(f'<span class="verdict {badge_cls}">{verdict}</span>', unsafe_allow_html=True)

        st.divider()

        st.markdown("##### Executive Summary")
        st.markdown(f"""
        <div style="font-size:0.95rem; line-height:1.7; color:#cbd5e1;
                    padding:14px; background:rgba(15,23,42,0.4);
                    border-radius:10px; border:1px solid rgba(255,255,255,0.06);">
            {ai_eval["summary"]}
        </div>
        """, unsafe_allow_html=True)

        engine_note = (
            "🤖 Analysis by Gemini 2.5 Flash"
            if not ai_eval.get("is_mock")
            else "⚙️ Rule-based analysis (add a Gemini API key for live AI)"
        )
        st.caption(engine_note)

        st.divider()

        # Interview Questions
        st.markdown("##### 🎙️ Tailored Interview Questions")
        for idx, q in enumerate(ai_eval["questions"], 1):
            st.markdown(f"""
            <div style="display:flex; gap:10px; align-items:flex-start;
                        margin-bottom:10px; padding:12px;
                        background:rgba(255,255,255,0.02);
                        border-radius:8px; border:1px solid rgba(255,255,255,0.05);">
                <span style="font-size:1rem; font-weight:700; color:#38bdf8; min-width:24px;">Q{idx}</span>
                <span style="font-size:0.92rem; color:#e2e8f0; line-height:1.55;">{q}</span>
            </div>
            """, unsafe_allow_html=True)

        questions_txt = "\n".join([f"Q{i}: {q}" for i, q in enumerate(ai_eval["questions"], 1)])
        st.download_button(
            label="📋 Download Interview Questions",
            data=questions_txt,
            file_name=f"questions_{selected_cand['name'].lower().replace(' ','_')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    # ══════════════════════════════════
    #  TAB 4 — Resume Text
    # ══════════════════════════════════
    with tab_resume:
        st.markdown("##### 📄 Raw Extracted Resume Text")
        st.caption("This is the plain text extracted from the uploaded PDF. Review it to verify parsing accuracy.")
        st.text_area(
            label="resume_text",
            value=selected_cand["raw_text"],
            height=400,
            disabled=True,
            label_visibility="collapsed"
        )