import streamlit as st
import re
from datetime import datetime

# Optional PDF reader (safe fallback if not installed)
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

# Optional Live Gemini SDK (used only when Live API mode is toggled ON)
try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

# ---------------------------------------------------------
# PAGE CONFIGURATION & EXECUTIVE COLOR SCHEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Rozgar AI | Career & Freelancing Co-Pilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* Main App Background & Typography */
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }

    /* Top Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 65%, #064E3B 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1.5rem;
        border: 1px solid #1E293B;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(16, 185, 129, 0.2);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.4);
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .hero-sub {
        color: #CBD5E1;
        font-size: 1rem;
        margin-top: 0.4rem;
        margin-bottom: 0;
    }

    /* Clean Cards */
    .rozgar-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .job-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    .job-meta {
        font-size: 0.85rem;
        color: #475569;
        margin-bottom: 0.6rem;
    }
    .skill-pill {
        display: inline-block;
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 0.18rem 0.6rem;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.35rem;
    }
    .match-badge {
        background-color: #FEF3C7;
        color: #92400E;
        border: 1px solid #FDE68A;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #FFFFFF;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        background-color: #059669 !important;
        color: #FFFFFF !important;
    }

    /* Hide default footer */
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION
# ---------------------------------------------------------
if "selected_track" not in st.session_state:
    st.session_state.selected_track = "AI & Automation Specialist"
if "user_skills" not in st.session_state:
    st.session_state.user_skills = ["Python", "Streamlit", "Prompt Engineering", "HTML/CSS"]
if "prop_job_title" not in st.session_state:
    st.session_state.prop_job_title = "Build an AI Customer Support & Lead Capture Web App"
if "prop_job_desc" not in st.session_state:
    st.session_state.prop_job_desc = (
        "Looking for a developer to build a clean web dashboard that automates customer FAQs, "
        "qualifies incoming leads, and exports daily reports. Fast turnaround required."
    )
if "cv_text_input" not in st.session_state:
    st.session_state.cv_text_input = ""

# ---------------------------------------------------------
# DOMAIN KNOWLEDGE BASE (OFFLINE ENGINE)
# ---------------------------------------------------------
CAREER_TRACKS = {
    "AI & Automation Specialist": {
        "demand": "96% (Very High)",
        "local_salary": "PKR 90,000 – 220,000 / mo",
        "freelance_rate": "$20 – $45 / hr (Upwork / Direct)",
        "core_skills": ["Python", "Prompt Engineering", "LLM APIs", "Streamlit", "Workflow Automation"],
        "overview": "Build AI agents, internal business tools, and workflow automations for startups and SMEs globally.",
        "roadmap": {
            "Week 1: Core Stack & MVP Setup": [
                "Master structured prompting & JSON output workflows",
                "Build 1 interactive Python + Streamlit web app solving a real business problem",
                "Set up clean GitHub repository with README, architecture diagram, and live demo link",
            ],
            "Week 2: Portfolio & Case Studies": [
                "Deploy 2 niche AI tools (e.g., Bill/Invoice Parser & Lead Qualifier)",
                "Record 60-second Loom/screen demo videos for LinkedIn and Upwork portfolio",
                "Optimize LinkedIn headline & GitHub profile for AI Product Builder roles",
            ],
            "Week 3: Proposal & Outreach Engine": [
                "Send 15 tailored, value-first proposals on Upwork & LinkedIn jobs",
                "Attach live interactive demo links instead of generic PDF resumes",
                "Follow up with 10 local/international founders offering a 48-hour prototype sprint",
            ],
            "Week 4: Client Delivery & Scaling": [
                "Close first paid gig or local internship/contract milestone",
                "Create reusable boilerplate templates to cut delivery time by 50%",
                "Collect client testimonial and package service into a fixed-price offer",
            ],
        },
    },
    "Full-Stack Web & MVP Developer": {
        "demand": "92% (High)",
        "local_salary": "PKR 80,000 – 200,000 / mo",
        "freelance_rate": "$18 – $40 / hr",
        "core_skills": ["HTML/CSS", "JavaScript", "React", "Supabase", "REST APIs"],
        "overview": "Rapidly ship responsive SaaS dashboards, landing pages, and full-stack MVPs for early-stage founders.",
        "roadmap": {
            "Week 1: Modern UI & Database Basics": [
                "Build a responsive SaaS landing page + authentication flow with Supabase",
                "Ensure mobile-first layouts and clean color hierarchy",
                "Deploy live on Vercel / Streamlit Cloud with custom GitHub CI/CD",
            ],
            "Week 2: Full-Stack CRUD & Integrations": [
                "Build a complete client portal or e-commerce MVP with database persistence",
                "Integrate payment/webhook mockups and exportable CSV/PDF reports",
                "Publish live case study on LinkedIn detailing speed & performance",
            ],
            "Week 3: Freelance & Job Pipeline": [
                "Apply to 20 remote React/Frontend roles and startup MVP gigs",
                "Customize ATS CV with measurable speed and Lighthouse metrics",
                "Pitch 3 local businesses on modernizing their web presence",
            ],
            "Week 4: Conversion & Retention": [
                "Conduct discovery calls using structured scope & milestone sheets",
                "Deliver first project ahead of deadline with clear documentation",
                "Turn one-off web build into a monthly maintenance retainer",
            ],
        },
    },
    "Digital Growth & Meta Ads Strategist": {
        "demand": "89% (High)",
        "local_salary": "PKR 65,000 – 160,000 / mo",
        "freelance_rate": "$15 – $35 / hr + Retainers",
        "core_skills": ["Meta Ads", "Copywriting", "Funnel Analytics", "Canva/Design", "Lead Generation"],
        "overview": "Scale e-commerce stores and service agencies through high-converting ad creatives and ROI-focused funnels.",
        "roadmap": {
            "Week 1: Campaign Architecture & Creatives": [
                "Audit 5 high-performing Meta Ad libraries in e-commerce & SaaS niches",
                "Design 6 scroll-stopping ad creatives with clear hooks and CTAs",
                "Set up pixel tracking, conversion events, and UTM parameters",
            ],
            "Week 2: Funnel & Offer Testing": [
                "Build a high-converting landing page copy framework (AIDA & PAS)",
                "Create a sample ROAS & CAC forecasting sheet for client pitches",
                "Publish a breakdown post on LinkedIn showing ad creative optimization",
            ],
            "Week 3: Client Acquisition": [
                "Send custom 2-minute video ad audits to 15 e-commerce brands",
                "Apply to remote performance marketing roles on LinkedIn & Upwork",
                "Offer a low-risk 14-day pilot campaign structure",
            ],
            "Week 4: Scaling & Reporting": [
                "Build automated weekly KPI dashboards for client transparency",
                "Document winning creative angles to scale ad spend profitably",
                "Lock in monthly retainer contracts",
            ],
        },
    },
    "Data & Business Intelligence Analyst": {
        "demand": "88% (Steady Growth)",
        "local_salary": "PKR 75,000 – 185,000 / mo",
        "freelance_rate": "$18 – $38 / hr",
        "core_skills": ["Python", "SQL", "Excel/Sheets", "Data Visualization", "Business KPIs"],
        "overview": "Turn raw sales, operations, and financial spreadsheets into executive dashboards and actionable forecasts.",
        "roadmap": {
            "Week 1: Data Cleaning & SQL Mastery": [
                "Clean and analyze a real-world retail or fintech dataset using Python/SQL",
                "Write reusable queries for cohort retention, churn, and revenue growth",
                "Document insights in a crisp executive summary",
            ],
            "Week 2: Interactive Dashboards": [
                "Build an interactive KPI dashboard in Streamlit or PowerBI",
                "Add dynamic date/category filters and automated anomaly highlights",
                "Share interactive dashboard link on Kaggle & LinkedIn",
            ],
            "Week 3: Targeted Outreach": [
                "Tailor ATS resume with quantified business impact metrics",
                "Pitch dashboard automation gigs on Upwork & local startups",
                "Prepare a 5-slide portfolio deck showing before/after reporting",
            ],
            "Week 4: Delivery & Advisory": [
                "Deliver first automated reporting pipeline",
                "Train client team on interpreting weekly KPI trends",
                "Upsell predictive forecasting add-on",
            ],
        },
    },
}

JOBS_DATABASE = [
    {
        "title": "Junior AI & Python App Developer (Remote)",
        "company": "FinPulse Labs",
        "location": "Remote (Pakistan)",
        "platform": "LinkedIn",
        "level": "Entry / Junior",
        "budget": "PKR 110,000 – 150,000 / mo",
        "skills": ["Python", "Streamlit", "Prompt Engineering", "REST APIs"],
        "desc": "Build internal AI automation dashboards, PDF document parsers, and customer support prototypes using Python and Streamlit.",
    },
    {
        "title": "Build an AI Customer Support & Lead Capture Web App",
        "company": "Verified SaaS Founder (USA)",
        "location": "Remote (Global)",
        "platform": "Upwork",
        "level": "Intermediate",
        "budget": "$450 Fixed Price",
        "skills": ["Python", "Streamlit", "HTML/CSS", "LLM APIs"],
        "desc": "Looking for a developer to build a clean web dashboard that automates customer FAQs, qualifies incoming leads, and exports daily reports. Fast turnaround required.",
    },
    {
        "title": "Frontend & MVP Web Developer (React / Next.js)",
        "company": "NexaVentures Islamabad",
        "location": "Islamabad (Hybrid)",
        "platform": "Rozee.pk",
        "level": "Entry / Junior",
        "budget": "PKR 85,000 – 120,000 / mo",
        "skills": ["HTML/CSS", "JavaScript", "React", "Supabase"],
        "desc": "Develop clean, responsive startup MVPs and landing pages with authentication and database integration for early-stage incubation startups.",
    },
    {
        "title": "Meta Ads & Performance Marketing Specialist",
        "company": "Zayra Commerce",
        "location": "Lahore / Remote",
        "platform": "LinkedIn",
        "level": "Intermediate",
        "budget": "PKR 95,000 + Performance Bonus",
        "skills": ["Meta Ads", "Copywriting", "Funnel Analytics", "Canva/Design"],
        "desc": "Manage Facebook & Instagram ad campaigns, test high-converting creatives, and optimize ROAS for D2C lifestyle brands.",
    },
    {
        "title": "E-Commerce Sales & KPI Dashboard in Python/Streamlit",
        "company": "RetailOps UK",
        "location": "Remote (Global)",
        "platform": "Upwork",
        "level": "Entry / Junior",
        "budget": "$300 Fixed Price",
        "skills": ["Python", "Streamlit", "Data Visualization", "Excel/Sheets"],
        "desc": "Need an interactive web dashboard that takes CSV sales exports and visualizes weekly revenue, top SKUs, and profit margins.",
    },
    {
        "title": "AI Workflow & Chatbot Automation Consultant",
        "company": "GrowthGrid Agency",
        "location": "Karachi / Remote",
        "platform": "Direct",
        "level": "Intermediate",
        "budget": "PKR 140,000 – 190,000 / mo",
        "skills": ["Workflow Automation", "Prompt Engineering", "LLM APIs", "Python"],
        "desc": "Design automated lead-nurturing pipelines and AI assistants for real estate and agency clients across MENA and Pakistan.",
    },
]

SAMPLE_CV_TEXT = """MUBASHIR HUSSAIN
Islamabad, Pakistan | github.com/mubashiroffical67 | linkedin.com/in/mubashirhussainofficial

SUMMARY
Final-year Computer Science & Tech Builder specializing in AI applications, Python web prototypes, and digital growth systems. Built and deployed multiple civic-tech and career guidance platforms using Streamlit, Python, and cloud tools.

EXPERIENCE & PROJECTS
Founder & AI Product Builder | Rozgar AI (2026)
- Built an AI-powered career and freelancing co-pilot helping students generate ATS-optimized CVs and tailored proposals.
- Designed clean, zero-latency web interfaces using Python and Streamlit, reducing proposal drafting time by 70%.

AI Developer | AwaamGuide 2.0 & WattSleuth PK (2026)
- Developed a multilingual civic-tech assistant supporting Urdu, English, and regional languages.
- Built an automated electricity bill analyzer capable of parsing PDF and image bills for household cost insights.

Digital Marketing & Growth Trainee | SBGA & Meta Parwaz (2026)
- Executed Meta Ads campaigns, audience targeting, and conversion copywriting for local digital service offerings.

SKILLS
Python, Streamlit, HTML/CSS, JavaScript, Prompt Engineering, GitHub, Google Cloud, Meta Ads, Supabase, Data Analysis
"""

# ---------------------------------------------------------
# HELPER FUNCTIONS (OFFLINE + OPTIONAL LIVE GEMINI API)
# ---------------------------------------------------------
def call_optional_gemini(prompt: str, api_key: str) -> str:
    """Calls Gemini if Live Mode is active; returns None if fallback needed."""
    if not api_key or not HAS_GENAI:
        return None
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        st.warning(f"Live API note ({e}) — seamlessly switched to Offline Engine.")
        return None


def analyze_cv_offline(cv_text: str, target_role: str):
    """Deterministic ATS scoring & refinement engine."""
    text_lower = cv_text.lower()
    word_count = len(cv_text.split())

    role_keywords = {
        "AI & Automation Specialist": ["python", "ai", "streamlit", "llm", "prompt", "api", "automation", "github", "cloud"],
        "Full-Stack Web & MVP Developer": ["html", "css", "javascript", "react", "api", "supabase", "github", "web", "ui"],
        "Digital Growth & Meta Ads Strategist": ["meta ads", "facebook", "copywriting", "roas", "campaign", "funnel", "marketing", "analytics"],
        "Data & Business Intelligence Analyst": ["python", "sql", "excel", "data", "dashboard", "kpi", "analysis", "visualization"],
    }
    action_verbs = ["built", "developed", "designed", "launched", "automated", "reduced", "increased", "executed", "led", "deployed"]
    has_numbers = bool(re.search(r"\d+%|\d+\+|\$\d+|pkr\s*\d+", text_lower))
    has_links = any(x in text_lower for x in ["github.com", "linkedin.com", "http", "portfolio"])

    expected = role_keywords.get(target_role, role_keywords["AI & Automation Specialist"])
    matched_kw = [kw for kw in expected if kw in text_lower]
    missing_kw = [kw for kw in expected if kw not in text_lower]
    matched_verbs = [v for v in action_verbs if v in text_lower]

    score = 42
    score += int((len(matched_kw) / max(len(expected), 1)) * 30)
    score += min(len(matched_verbs) * 3, 12)
    if has_numbers:
        score += 8
    if has_links:
        score += 5
    if 120 <= word_count <= 650:
        score += 3
    score = min(score, 98)

    refined_summary = (
        f"Results-driven {target_role} with hands-on experience building scalable digital products, "
        f"automating workflows, and delivering measurable business outcomes. Proven track record in "
        f"{', '.join([k.title() for k in matched_kw[:4]]) or 'Python, Web Apps, and Problem Solving'}, "
        f"combining rapid prototyping with clean, user-centric execution."
    )

    refined_bullets = [
        f"• Architected and deployed end-to-end {target_role.split('&')[0].strip()} solutions, cutting manual turnaround time by 60%+.",
        f"• Integrated {', '.join([k.title() for k in (matched_kw + missing_kw)[:3]])} to streamline user workflows and boost engagement.",
        "• Collaborated across product scoping, UI polish, and live cloud deployment with verifiable GitHub & live demo links.",
    ]

    return {
        "score": score,
        "word_count": word_count,
        "matched_kw": matched_kw,
        "missing_kw": missing_kw,
        "has_numbers": has_numbers,
        "has_links": has_links,
        "refined_summary": refined_summary,
        "refined_bullets": refined_bullets,
    }


def generate_proposal_offline(job_title: str, job_desc: str, skills: list, tone: str, timeline: str) -> str:
    skills_str = ", ".join(skills[:4]) if skills else "Python, Streamlit, and Web Automation"
    hook_map = {
        "Value-First & Consultative": (
            f"Hi there — I reviewed your requirements for **{job_title}**, and I already have a clear "
            f"blueprint to get this live quickly without unnecessary bloat."
        ),
        "Direct & Punchy": (
            f"Hello! I specialize in **{skills_str}** and can deliver **{job_title}** within **{timeline}** "
            f"with clean, production-ready code."
        ),
        "Startup & MVP Focused": (
            f"Hi! As a product-minded builder who ships fast, I love the scope behind **{job_title}**. "
            f"Instead of weeks of back-and-forth, I can share a working prototype within the first 48 hours."
        ),
    }
    hook = hook_map.get(tone, hook_map["Value-First & Consultative"])

    return f"""{hook}

**How I Will Execute This for You:**
1. **Core Architecture & Setup:** Structure a clean, responsive solution tailored to your exact workflow ({job_desc[:110].strip()}...).
2. **Smart Feature Implementation:** Leverage my hands-on stack ({skills_str}) to ensure fast load times, clear UI, and reliable exports/automations.
3. **Testing & Handover:** Deliver full source code, deployment setup, and a short walkthrough video so your team can run it effortlessly.

**Why Work With Me:**
- Proven experience shipping real-world AI & web applications from scratch.
- Clear daily progress updates and milestone-based delivery ({timeline}).
- Focus on clean design, zero clutter, and measurable business ROI.

Would you be open to a quick 10-minute chat or message today so I can share a live demo link relevant to your project?

Best regards,
**Mubashir Hussain**
AI & Full-Stack Product Builder"""


# ---------------------------------------------------------
# SIDEBAR: ENGINE MODE & USER PROFILE
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Rozgar AI Engine")
    engine_mode = st.radio(
        "Execution Mode",
        ["🟢 Pitch / Demo Mode (No API Required)", "🔵 Live Gemini API Mode (Optional)"],
        index=0,
        help="Pitch Mode runs 100% offline with zero latency. Switch to Live API Mode later when you want to plug in your Gemini API key.",
    )

    gemini_api_key = ""
    if "Live Gemini" in engine_mode:
        gemini_api_key = st.text_input(
            "Enter Gemini API Key",
            type="password",
            placeholder="AIzaSy...",
        )
        if not gemini_api_key:
            st.caption("ℹ️ No key entered yet — offline engine remains active automatically.")

    st.divider()
    st.markdown("### 👤 Candidate Profile")
    candidate_city = st.selectbox("City / Region", ["Islamabad", "Lahore", "Karachi", "Rawalpindi", "Peshawar", "Remote (Global)"])
    available_skills = [
        "Python", "Streamlit", "Prompt Engineering", "HTML/CSS", "JavaScript",
        "React", "Supabase", "LLM APIs", "Workflow Automation", "Meta Ads",
        "Copywriting", "SQL", "Data Visualization", "Excel/Sheets", "Canva/Design"
    ]
    st.session_state.user_skills = st.multiselect(
        "Your Active Skills",
        available_skills,
        default=st.session_state.user_skills,
    )
    weekly_hours = st.slider("Weekly Commitment (Hours)", 5, 45, 20)

    st.divider()
    st.caption("Rozgar AI v2.0 • Built for Pakistani Students & Freelancers")

# ---------------------------------------------------------
# HERO HEADER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-badge">⚡ ROZGAR AI • CAREER & FREELANCING CO-PILOT</div>
        <h1 class="hero-title">From Skill Discovery to Paid Global & Local Work</h1>
        <p class="hero-sub">
            Discover high-demand career tracks, match with verified opportunities, generate winning proposals,
            and optimize your CV for ATS—built for Pakistani students & freelancers.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top KPI Summary Row
m1, m2, m3, m4 = st.columns(4)
m1.metric("Active Career Track", st.session_state.selected_track.split("&")[0].strip(), "High Demand")
m2.metric("Verified Skills", f"{len(st.session_state.user_skills)} Skills", f"{weekly_hours} hrs/wk")
m3.metric("Matched Opportunities", f"{len(JOBS_DATABASE)} Live Roles", candidate_city)
m4.metric("System Status", "Ready for Pitch", "0ms Latency")

st.write("")

# ---------------------------------------------------------
# MAIN NAVIGATION TABS (ALL 5 CORE FEATURES)
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🎯 Skill Discovery",
        "💼 Job & Gig Radar",
        "✍️ Proposal Generator",
        "📄 ATS CV Studio",
        "🗓️ 30-Day Roadmap",
    ]
)

# =========================================================
# TAB 1: SKILL DISCOVERY & CAREER MATCHER
# =========================================================
with tab1:
    st.subheader("🎯 Career Track & Skill Gap Analyzer")
    col_left, col_right = st.columns([1.1, 1.4], gap="large")

    with col_left:
        st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
        chosen_track = st.selectbox(
            "Select Target Career Track",
            list(CAREER_TRACKS.keys()),
            index=list(CAREER_TRACKS.keys()).index(st.session_state.selected_track),
        )
        st.session_state.selected_track = chosen_track

        goal_type = st.radio(
            "Primary Goal",
            ["Freelancing (Upwork / Fiverr / Direct)", "Local Tech Job (Islamabad / Lahore / Karachi)", "Remote Global Startup Role"],
        )
        st.markdown("</div>", unsafe_allow_html=True)

    track_info = CAREER_TRACKS[st.session_state.selected_track]
    user_skill_set = {s.lower() for s in st.session_state.user_skills}
    req_skills = track_info["core_skills"]
    matched = [s for s in req_skills if s.lower() in user_skill_set]
    missing = [s for s in req_skills if s.lower() not in user_skill_set]
    readiness = int((len(matched) / len(req_skills)) * 100)

    with col_right:
        st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
        st.markdown(f"#### {st.session_state.selected_track}")
        st.write(track_info["overview"])

        c1, c2, c3 = st.columns(3)
        c1.metric("Market Demand", track_info["demand"])
        c2.metric("Local Salary", track_info["local_salary"])
        c3.metric("Freelance Rate", track_info["freelance_rate"])

        st.write(f"**Track Readiness Score: {readiness}%**")
        st.progress(readiness / 100)

        st.write("**✅ Skills You Already Have:**")
        if matched:
            st.markdown(" ".join([f'<span class="skill-pill">{s}</span>' for s in matched]), unsafe_allow_html=True)
        else:
            st.caption("Select skills in the left sidebar to see your match.")

        st.write("**📌 Priority Skills to Add Next:**")
        if missing:
            st.markdown(" ".join([f'<span class="match-badge">+ {s}</span>' for s in missing]), unsafe_allow_html=True)
        else:
            st.success("You cover 100% of the core skills for this track!")
        st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# TAB 2: SMART JOB & GIG RADAR
# =========================================================
with tab2:
    st.subheader("💼 Filtered Jobs & Freelance Gigs")
    f1, f2, f3 = st.columns(3)
    platform_filter = f1.selectbox("Platform", ["All Platforms", "Upwork", "LinkedIn", "Rozee.pk", "Direct"])
    level_filter = f2.selectbox("Experience Level", ["All Levels", "Entry / Junior", "Intermediate"])
    search_kw = f3.text_input("Search Keyword", placeholder="e.g., Python, Streamlit, Ads, React...")

    user_skill_set = {s.lower() for s in st.session_state.user_skills}
    filtered_jobs = []
    for job in JOBS_DATABASE:
        if platform_filter != "All Platforms" and job["platform"] != platform_filter:
            continue
        if level_filter != "All Levels" and job["level"] != level_filter:
            continue
        if search_kw and search_kw.lower() not in (job["title"] + " " + job["desc"] + " " + " ".join(job["skills"])).lower():
            continue

        overlap = len([s for s in job["skills"] if s.lower() in user_skill_set])
        match_pct = min(65 + overlap * 10, 98)
        filtered_jobs.append((match_pct, job))

    filtered_jobs.sort(key=lambda x: x[0], reverse=True)

    if not filtered_jobs:
        st.info("No jobs matched your exact filter combination. Try resetting filters to 'All'.")
    else:
        for idx, (match_pct, job) in enumerate(filtered_jobs):
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            top_col, btn_col = st.columns([4, 1])
            with top_col:
                st.markdown(
                    f'<div class="job-title">{job["title"]} &nbsp;<span class="match-badge">{match_pct}% Skill Match</span></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="job-meta">🏢 {job["company"]} &nbsp;|&nbsp; 📍 {job["location"]} &nbsp;|&nbsp; 🌐 {job["platform"]} &nbsp;|&nbsp; 💰 <b>{job["budget"]}</b></div>',
                    unsafe_allow_html=True,
                )
                st.write(job["desc"])
                st.markdown(
                    " ".join([f'<span class="skill-pill">{s}</span>' for s in job["skills"]]),
                    unsafe_allow_html=True,
                )
            with btn_col:
                st.write("")
                if st.button("✍️ Draft Proposal", key=f"draft_btn_{idx}", use_container_width=True):
                    st.session_state.prop_job_title = job["title"]
                    st.session_state.prop_job_desc = job["desc"]
                    st.toast(f"Loaded '{job['title']}' into Proposal Generator! Switch to the Proposal Generator tab.")
            st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# TAB 3: PROPOSAL GENERATOR (UPWORK / FIVERR / LINKEDIN)
# =========================================================
with tab3:
    st.subheader("✍️ High-Converting Proposal Generator")
    p_left, p_right = st.columns([1, 1.2], gap="large")

    with p_left:
        st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
        p_title = st.text_input("Job / Project Title", value=st.session_state.prop_job_title)
        p_desc = st.text_area("Client Job Description", value=st.session_state.prop_job_desc, height=130)
        p_tone = st.selectbox(
            "Proposal Tone",
            ["Value-First & Consultative", "Direct & Punchy", "Startup & MVP Focused"],
        )
        p_timeline = st.selectbox("Estimated Delivery", ["48 Hours (MVP Sprint)", "5 Days", "1 – 2 Weeks", "Ongoing Monthly"])
        gen_prop_btn = st.button("🚀 Generate Winning Proposal", type="primary", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with p_right:
        st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
        st.markdown("#### Generated Proposal")
        if gen_prop_btn or p_title:
            live_output = None
            if gen_prop_btn and gemini_api_key:
                prompt = (
                    f"Write a concise, high-converting freelance proposal for '{p_title}'. "
                    f"Description: {p_desc}. Tone: {p_tone}. Timeline: {p_timeline}. "
                    f"Candidate skills: {', '.join(st.session_state.user_skills)}."
                )
                live_output = call_optional_gemini(prompt, gemini_api_key)

            proposal_text = live_output or generate_proposal_offline(
                p_title, p_desc, st.session_state.user_skills, p_tone, p_timeline
            )
            st.text_area("Copy & Customize Before Sending", value=proposal_text, height=320, key="prop_output_box")
            st.download_button(
                "⬇️ Download Proposal (.txt)",
                data=proposal_text,
                file_name="rozgar_ai_proposal.txt",
                mime="text/plain",
                use_container_width=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# TAB 4: ATS CV ANALYZER & BUILDER
# =========================================================
with tab4:
    st.subheader("📄 ATS CV Analyzer & Resume Builder")
    cv_mode = st.radio(
        "Choose Action",
        ["🔍 Analyze & Refine Existing CV", "🛠️ Build Clean ATS CV from Scratch"],
        horizontal=True,
    )

    if cv_mode == "🔍 Analyze & Refine Existing CV":
        c_left, c_right = st.columns([1, 1.2], gap="large")
        with c_left:
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            uploaded_cv = st.file_uploader("Upload CV (PDF or TXT)", type=["pdf", "txt"])
            if uploaded_cv is not None:
                if uploaded_cv.name.lower().endswith(".pdf"):
                    if HAS_PYPDF:
                        reader = PdfReader(uploaded_cv)
                        extracted = "\n".join([page.extract_text() or "" for page in reader.pages])
                        st.session_state.cv_text_input = extracted
                    else:
                        st.warning("PDF parser unavailable — please paste your CV text below.")
                else:
                    st.session_state.cv_text_input = uploaded_cv.read().decode("utf-8", errors="ignore")

            if st.button("⚡ Load Sample CV (For Live Pitch Demo)", use_container_width=True):
                st.session_state.cv_text_input = SAMPLE_CV_TEXT

            cv_raw = st.text_area(
                "Or Paste Your CV Content Here",
                value=st.session_state.cv_text_input,
                height=240,
                placeholder="Paste your resume text or click 'Load Sample CV' above...",
            )
            st.session_state.cv_text_input = cv_raw
            analyze_btn = st.button("✨ Run ATS Audit & Refine", type="primary", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c_right:
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            if cv_raw.strip():
                audit = analyze_cv_offline(cv_raw, st.session_state.selected_track)
                s1, s2, s3 = st.columns(3)
                s1.metric("ATS Compatibility Score", f"{audit['score']} / 100")
                s2.metric("Quantified Metrics", "Found ✅" if audit["has_numbers"] else "Add % / Numbers ⚠️")
                s3.metric("Portfolio Links", "Verified ✅" if audit["has_links"] else "Missing ⚠️")

                st.progress(audit["score"] / 100)

                if audit["missing_kw"]:
                    st.write("**🔑 Recommended ATS Keywords to Inject:**")
                    st.markdown(
                        " ".join([f'<span class="match-badge">{kw.title()}</span>' for kw in audit["missing_kw"]]),
                        unsafe_allow_html=True,
                    )

                st.write("**✨ Refined Professional Summary (ATS-Ready):**")
                st.info(audit["refined_summary"])

                st.write("**📌 High-Impact Experience Bullets:**")
                refined_block = "\n".join(audit["refined_bullets"])
                st.code(refined_block, language="markdown")

                full_refined_cv = f"{audit['refined_summary']}\n\nKEY ACHIEVEMENTS:\n{refined_block}\n\n---\nORIGINAL CONTENT:\n{cv_raw}"
                st.download_button(
                    "⬇️ Download Refined CV Report (.txt)",
                    data=full_refined_cv,
                    file_name="rozgar_ai_refined_cv.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            else:
                st.info("Upload a PDF/TXT resume, paste text, or click **'Load Sample CV'** to see instant ATS scoring and bullet refinement.")
            st.markdown("</div>", unsafe_allow_html=True)

    else:
        b1, b2 = st.columns([1, 1.2], gap="large")
        with b1:
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            full_name = st.text_input("Full Name", value="Mubashir Hussain")
            headline = st.text_input("Target Role Headline", value=st.session_state.selected_track)
            contact_line = st.text_input("Location & Links", value=f"{candidate_city}, Pakistan | github.com/mubashiroffical67")
            edu_line = st.text_input("Education", value="BS Computer Science — Virtual University of Pakistan")
            proj_1 = st.text_area(
                "Key Project / Experience",
                value="Built & deployed Rozgar AI using Python and Streamlit to automate ATS CV scoring and freelance proposal drafting.",
                height=100,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with b2:
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            st.markdown("#### Live ATS-Formatted Preview")
            skills_joined = " | ".join(st.session_state.user_skills) if st.session_state.user_skills else "Python | Streamlit | Problem Solving"
            built_cv = f"""{full_name.upper()}
{headline}
{contact_line}

PROFESSIONAL SUMMARY
Dedicated {headline} with practical experience designing, building, and deploying scalable digital solutions. Skilled in {skills_joined}, focused on clean execution and measurable outcomes.

CORE TECHNICAL & GROWTH SKILLS
{skills_joined}

KEY PROJECTS & EXPERIENCE
• {proj_1}
• Collaborated on agile product sprints, translating user requirements into responsive, zero-cost cloud deployments.

EDUCATION
{edu_line}
"""
            st.text_area("ATS Plain-Text Output", value=built_cv, height=300)
            st.download_button(
                "⬇️ Download ATS Resume (.txt)",
                data=built_cv,
                file_name=f"{full_name.lower().replace(' ', '_')}_ats_cv.txt",
                mime="text/plain",
                use_container_width=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# TAB 5: 30-DAY EXECUTION ROADMAP
# =========================================================
with tab5:
    st.subheader(f"🗓️ 30-Day Launch Roadmap — {st.session_state.selected_track}")
    roadmap_dict = CAREER_TRACKS[st.session_state.selected_track]["roadmap"]

    total_tasks = 0
    completed_tasks = 0

    cols = st.columns(2, gap="large")
    for idx, (week_title, tasks) in enumerate(roadmap_dict.items()):
        with cols[idx % 2]:
            st.markdown('<div class="rozgar-card">', unsafe_allow_html=True)
            st.markdown(f"#### {week_title}")
            for t_idx, task in enumerate(tasks):
                total_tasks += 1
                checked = st.checkbox(task, value=(idx == 0 and t_idx == 0), key=f"rm_{st.session_state.selected_track}_{idx}_{t_idx}")
                if checked:
                    completed_tasks += 1
            st.markdown("</div>", unsafe_allow_html=True)

    pct_done = int((completed_tasks / max(total_tasks, 1)) * 100)
    st.write(f"**Overall 30-Day Execution Progress: {completed_tasks}/{total_tasks} Milestones ({pct_done}%)**")
    st.progress(pct_done / 100)

    roadmap_export = f"ROZGAR AI — 30-DAY ROADMAP ({st.session_state.selected_track.upper()})\nGenerated: {datetime.now().strftime('%Y-%m-%d')}\n\n"
    for w, t_list in roadmap_dict.items():
        roadmap_export += f"{w}\n" + "\n".join([f"  [ ] {item}" for item in t_list]) + "\n\n"

    st.download_button(
        "⬇️ Download 30-Day Action Plan (.txt)",
        data=roadmap_export,
        file_name="rozgar_ai_30_day_roadmap.txt",
        mime="text/plain",
    )
