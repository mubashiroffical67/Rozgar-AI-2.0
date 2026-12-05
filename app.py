import io
import re
import textwrap
from datetime import datetime
import streamlit as st
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="RozgarAI | Pakistan Edition",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# DARK EMERALD THEME & GLASSMORPHISM CSS
# ---------------------------------------------------------
st.markdown(
    """
<style>
.stApp {
    background: radial-gradient(circle at 50% 15%, #0B261B 0%, #050E0A 55%, #030806 100%) !important;
    color: #F8FAFC !important;
}
section[data-testid="stSidebar"] {
    background-color: #07120D !important;
    border-right: 1px solid #133124 !important;
}
section[data-testid="stSidebar"] * {
    color: #E2E8F0;
}
.status-indicator {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #A7F3D0;
    text-transform: uppercase;
}
.green-dot {
    width: 9px;
    height: 9px;
    background-color: #10B981;
    border-radius: 50%;
    box-shadow: 0 0 10px #10B981;
    display: inline-block;
}
.hero-wrap {
    text-align: center;
    max-width: 720px;
    margin: 1.2rem auto 1.8rem auto;
    padding: 0 1rem;
}
.bot-avatar-box {
    width: 64px;
    height: 64px;
    margin: 0 auto 1.2rem auto;
    background: linear-gradient(145deg, #0D2D20, #071A12);
    border: 1.5px solid #10B981;
    border-radius: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.9rem;
    box-shadow: 0 0 28px rgba(16, 185, 129, 0.25);
}
.hero-main-title {
    font-size: 2.55rem;
    font-weight: 800;
    line-height: 1.18;
    color: #FFFFFF;
    margin-bottom: 0.75rem;
    letter-spacing: -0.02em;
}
.hero-highlight {
    color: #10B981;
    text-shadow: 0 0 24px rgba(16, 185, 129, 0.35);
}
.hero-subtext {
    color: #94A3B8;
    font-size: 1rem;
    line-height: 1.55;
    max-width: 560px;
    margin: 0 auto;
}
.action-card-box {
    background: linear-gradient(145deg, rgba(13, 33, 24, 0.92), rgba(8, 21, 15, 0.96));
    border: 1px solid #163A2B;
    border-radius: 14px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.45rem;
}
.action-card-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0;
}
.action-card-sub {
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #34D399;
    text-transform: uppercase;
    margin-top: 0.2rem;
}
.sb-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0.2rem 0 0.8rem 0;
}
.sb-logo {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(135deg, #10B981, #059669);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    color: #03110B;
    font-size: 1.15rem;
}
.sb-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.1;
}
.sb-edition {
    font-size: 0.68rem;
    font-weight: 700;
    color: #10B981;
    letter-spacing: 0.08em;
}
.sb-section-label {
    font-size: 0.7rem;
    font-weight: 700;
    color: #64748B;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin: 0.85rem 0 0.45rem 0;
}
.sb-info-box {
    background-color: #0B1D15;
    border: 1px solid #163A2B;
    border-radius: 12px;
    padding: 0.8rem 0.9rem;
    margin-top: 0.5rem;
}
.earning-val {
    font-size: 1.45rem;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0.15rem 0 0.4rem 0;
}
.earning-bar-bg {
    width: 100%;
    height: 6px;
    background-color: #132F23;
    border-radius: 999px;
    overflow: hidden;
}
.earning-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #059669, #10B981);
    border-radius: 999px;
}
.user-msg-row {
    display: flex;
    justify-content: flex-end;
    margin: 1rem 0;
}
.user-bubble {
    background: linear-gradient(135deg, #0F3324, #0B251A);
    border: 1px solid #1D5B41;
    color: #F8FAFC;
    padding: 0.85rem 1.15rem;
    border-radius: 16px 16px 4px 16px;
    max-width: 78%;
    font-size: 0.96rem;
    line-height: 1.5;
}
.ai-response-card {
    background: linear-gradient(160deg, #0A1B14 0%, #07130E 100%);
    border: 1px solid #173D2D;
    border-radius: 16px;
    padding: 1.35rem 1.5rem;
    margin: 0.6rem 0 0.8rem 0;
    color: #E2E8F0;
    line-height: 1.65;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
}
.ai-response-card h4 {
    color: #FFFFFF;
    margin-top: 0.4rem;
    margin-bottom: 0.5rem;
}
.ai-response-card strong {
    color: #34D399;
}
.stButton > button {
    background-color: #0D261B !important;
    color: #F8FAFC !important;
    border: 1px solid #1B4835 !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    border-color: #10B981 !important;
    background-color: #123627 !important;
    color: #FFFFFF !important;
}
.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"] {
    background: linear-gradient(135deg, #10B981, #059669) !important;
    color: #03120B !important;
    border: none !important;
    font-weight: 800 !important;
}
.stDownloadButton > button {
    background-color: #0D261B !important;
    color: #6EE7B7 !important;
    border: 1px solid #1B4835 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}
div[data-testid="stChatInput"] {
    background-color: #08150F !important;
    border-top: 1px solid #143326 !important;
}
div[data-testid="stChatInput"] textarea {
    background-color: #0C1F17 !important;
    color: #FFFFFF !important;
    border: 1px solid #1B4835 !important;
    border-radius: 14px !important;
}
footer {visibility: hidden;}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# PDF & JPG EXPORT GENERATORS
# ---------------------------------------------------------
def safe_latin1(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    replacements = {
        "•": "-",
        "–": "-",
        "—": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "…": "...",
        "→": "->",
        "✅": "[OK]",
        "⚠️": "[Note]",
        "💰": "",
        "💡": "",
        "🚀": "",
        "🎯": "",
        "➡️": "->",
    }
    for src, dst in replacements.items():
        clean = clean.replace(src, dst)
    return clean.encode("latin-1", "ignore").decode("latin-1")


def create_pdf_bytes(title: str, subtitle: str, sections: list) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_fill_color(5, 14, 10)
    pdf.rect(0, 0, 210, 34, style="F")
    pdf.set_fill_color(16, 185, 129)
    pdf.rect(0, 34, 210, 2.5, style="F")

    pdf.set_xy(15, 9)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, safe_latin1(title), ln=True)

    pdf.set_x(15)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(167, 243, 208)
    pdf.cell(0, 6, safe_latin1(subtitle), ln=True)

    pdf.set_y(44)

    for sec_title, sec_body in sections:
        pdf.set_x(15)
        pdf.set_font("Helvetica", "B", 11.5)
        pdf.set_text_color(5, 150, 105)
        pdf.cell(0, 7, safe_latin1(sec_title.upper()), ln=True)

        y_line = pdf.get_y()
        pdf.set_draw_color(209, 250, 229)
        pdf.line(15, y_line, 195, y_line)
        pdf.ln(2.5)

        pdf.set_x(15)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(15, 23, 42)
        pdf.multi_cell(180, 5.5, safe_latin1(sec_body.strip()))
        pdf.ln(4)

    pdf.set_y(-14)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, f"RozgarAI Pakistan Edition | {datetime.now().strftime('%d %b %Y')}", align="C")

    raw = pdf.output()
    return bytes(raw) if isinstance(raw, (bytes, bytearray)) else raw.encode("latin-1")


def create_jpg_bytes(title: str, subtitle: str, sections: list) -> bytes:
    width, height = 1240, 1754
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    try:
        f_title = ImageFont.load_default(size=40)
        f_sub = ImageFont.load_default(size=22)
        f_sec = ImageFont.load_default(size=24)
        f_body = ImageFont.load_default(size=20)
    except TypeError:
        f_title = f_sub = f_sec = f_body = ImageFont.load_default()

    draw.rectangle([0, 0, width, 210], fill=(5, 14, 10))
    draw.rectangle([0, 210, width, 222], fill=(16, 185, 129))

    draw.text((70, 52), safe_latin1(title), fill=(255, 255, 255), font=f_title)
    draw.text((70, 120), safe_latin1(subtitle), fill=(167, 243, 208), font=f_sub)

    y = 265
    for sec_title, sec_body in sections:
        if y > height - 140:
            break
        draw.text((70, y), safe_latin1(sec_title.upper()), fill=(5, 150, 105), font=f_sec)
        y += 38
        draw.line([(70, y), (width - 70, y)], fill=(209, 250, 229), width=2)
        y += 16

        for raw_line in safe_latin1(sec_body).split("\n"):
            wrapped = textwrap.wrap(raw_line, width=88) or [""]
            for line in wrapped:
                if y > height - 90:
                    break
                draw.text((70, y), line, fill=(15, 23, 42), font=f_body)
                y += 30
        y += 22

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    return buf.getvalue()


# ---------------------------------------------------------
# SESSION STATE INITIALIZATION
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "active_tool_panel" not in st.session_state:
    st.session_state.active_tool_panel = None
if "earning_potential" not in st.session_state:
    st.session_state.earning_potential = "Rs 65k"
if "earning_pct" not in st.session_state:
    st.session_state.earning_pct = 62
if "user_name" not in st.session_state:
    st.session_state.user_name = "Guest User"
if "lang_pref" not in st.session_state:
    st.session_state.lang_pref = "Roman Urdu + English"
if "cv_content" not in st.session_state:
    st.session_state.cv_content = (
        "MUBASHIR HUSSAIN\n"
        "Graphic Designer & AI Product Builder | Islamabad, Pakistan\n"
        "Portfolio: behance.net/mubashir | github.com/mubashiroffical67\n\n"
        "EXPERIENCE:\n"
        "- Created engaging social media ad creatives, brand identities, and digital product interfaces.\n"
        "- Collaborated with marketing teams to deliver 3+ high-converting posts daily on tight deadlines.\n"
        "- Built AI-assisted workflow tools and responsive web applications.\n\n"
        "SKILLS:\n"
        "Figma, Adobe Photoshop, Illustrator, CapCut, Python, Streamlit, Meta Ads, Prompt Engineering"
    )

# ---------------------------------------------------------
# PAKISTAN-CONTEXTUALIZED KNOWLEDGE ENGINE
# ---------------------------------------------------------
def build_rozgar_reply(user_query: str, forced_feature: str = None) -> dict:
    q = user_query.lower()

    if forced_feature:
        feature = forced_feature
    elif any(k in q for k in ["cv", "resume", "ats", "designer", "portfolio"]):
        feature = "CV MAKER"
    elif any(k in q for k in ["roadmap", "30-day", "30 day", "video editing", "learn"]):
        feature = "30-DAY ROADMAP"
    elif any(k in q for k in ["proposal", "fiverr", "upwork", "bid", "cover letter", "logo"]):
        feature = "PROPOSAL GEN"
    elif any(k in q for k in ["interview", "salary", "questions", "hr"]):
        feature = "INTERVIEW PREP"
    elif any(k in q for k in ["hustle", "daily", "routine", "student", "schedule", "time"]):
        feature = "DAILY HUSTLE"
    elif any(k in q for k in ["resource", "course", "youtube", "free", "seekhna"]):
        feature = "RESOURCES"
    elif any(k in q for k in ["hire", "post a job", "talent", "recruit"]):
        feature = "HIRE TALENT"
    elif any(k in q for k in ["more", "future", "update", "app roadmap"]):
        feature = "APP ROADMAP"
    else:
        feature = "SKILL FINDER"

    if feature == "CV MAKER":
        st.session_state.earning_potential = "Rs 95k"
        st.session_state.earning_pct = 78
        html = (
            "<p><strong>Assalam-o-Alaikum!</strong> Maine aap ki profile aur Pakistani job market ke mutabiq ek <strong>ATS-Ready Resume</strong> structure tayyar kar diya hai:</p>"
            "<h4>Work Experience &amp; Impact Highlights</h4>"
            "<ul>"
            "<li>Collaborated with marketing teams to create engaging digital ads for Facebook and Instagram, boosting campaign CTR.</li>"
            "<li>Maintained brand consistency across all platforms and print/digital materials.</li>"
            "<li>Managed multiple projects simultaneously, consistently meeting tight client deadlines.</li>"
            "</ul>"
            "<h4>RozgarAI Tips for Pakistani Applicants:</h4>"
            "<ul>"
            "<li><strong>Portfolio is King:</strong> In Pakistan, employers often look at your Behance, GitHub, or Instagram portfolio before they even read your CV. Make sure your link is clickable!</li>"
            "<li><strong>The Local Touch:</strong> If applying to a Pakistani agency or startup, show that you understand local trends (e.g., Urdu typography, Daraz/Markaz aesthetics, or local consumer hooks).</li>"
            "<li><strong>File Format:</strong> Always send your CV as a <strong>PDF</strong>. Never send it as a raw Word file that might mess up the formatting on HR screens.</li>"
            "</ul>"
            "<p><strong>Behtareen!</strong> You are ready to apply. Neeche diye gaye buttons se apni CV ko <strong>PDF ya JPG</strong> mein download kar lein.</p>"
            "<p>➡️ <strong>Next Step:</strong> Upload your portfolio to Behance or GitHub and add the live link to the header of this CV.</p>"
        )
        export_sections = [
            ("Executive Summary", "Results-driven Creative & Digital Builder with strong experience in social media design, brand systems, and rapid project execution."),
            ("Current Resume & Experience", st.session_state.cv_content),
            ("ATS Optimization Checklist", "- Clickable Portfolio Link Added\n- Quantified Daily Output Highlighted\n- Clean Single-Column ATS PDF Format"),
        ]
        return {
            "feature": "CV MAKER",
            "html": html,
            "export_title": f"{st.session_state.user_name.upper()} - ATS RESUME",
            "export_sub": "RozgarAI Pakistan Edition | ATS Verified Format",
            "export_sections": export_sections,
            "file_prefix": "RozgarAI_ATS_CV",
        }

    if feature == "30-DAY ROADMAP":
        topic = "Short-Form Video Editing (Reels/TikTok)" if "video" in q else "High-Income Digital Skill"
        if "shopify" in q or "dropshipping" in q:
            topic = "Shopify & Local E-Commerce (Markaz/Zarya)"
        elif "figma" in q or "ui" in q:
            topic = "Figma UI/UX & Web Design"
        elif "amazon" in q or "va" in q:
            topic = "Amazon Virtual Assistant (VA)"
        elif "python" in q or "ai" in q:
            topic = "AI & Python Web App Development"

        st.session_state.earning_potential = "Rs 120k"
        st.session_state.earning_pct = 84
        html = (
            f"<p><strong>Zabardast choice!</strong> <strong>{topic}</strong> is one of the most in-demand skills in Pakistan right now because every brand—from a local biryani shop to global tech startups—needs digital growth.</p>"
            "<p>Here is your <strong>30-Day Roadmap</strong> to go from zero to your first PKR invoice:</p>"
            "<ul>"
            "<li><strong>Week 1 (Foundation &amp; Tools):</strong> Master core workflows via free YouTube tutorials (e.g., CapCut Desktop, Figma, or Python Streamlit). Practice 2 hours daily during electricity hours.</li>"
            "<li><strong>Week 2 (3 Real Portfolio Samples):</strong> Re-create 3 real-world Pakistani or international brand samples. Save them in a clean Google Drive / Behance folder.</li>"
            "<li><strong>Week 3 (Outreach &amp; Proposals):</strong> Create optimized profiles on Upwork, Fiverr, and LinkedIn. Send 5 tailored proposals daily + DM 10 local business owners on Instagram.</li>"
            "<li><strong>Week 4 (First Client &amp; Delivery):</strong> Close your first starter gig (PKR 15,000 – 35,000), deliver ahead of time, and collect a 5-star review.</li>"
            "</ul>"
            "<p>⚠️ <strong>Reality Check:</strong> In Pakistan, the biggest hurdles are electricity and internet. Use your 4 hours when the light is available, and always keep a 4G/5G backup package. Consistency is more important than talent. <strong>Behtareen!</strong></p>"
            "<p>➡️ <strong>Next Step:</strong> Download the 30-Day PDF Checklist below and complete Day 1 today.</p>"
        )
        export_sections = [
            ("Target Skill Track", topic),
            ("Week 1: Foundation & Tools", "- Master core software workflows (2 hrs/day)\n- Download offline tutorials to beat load-shedding"),
            ("Week 2: Portfolio Building", "- Build 3 real-world sample projects\n- Organize clickable portfolio links"),
            ("Week 3: Client Outreach", "- Send 5 custom proposals daily on Upwork/Fiverr\n- Reach out to 10 local Pakistani brands"),
            ("Week 4: First Paid Invoice", "- Close starter project (PKR 15k - 35k)\n- Collect client testimonial & scale rates"),
        ]
        return {
            "feature": "30-DAY ROADMAP",
            "html": html,
            "export_title": f"30-DAY ROADMAP: {topic.upper()}",
            "export_sub": "Step-by-Step Execution Plan | RozgarAI Pakistan",
            "export_sections": export_sections,
            "file_prefix": "RozgarAI_30Day_Roadmap",
        }

    if feature == "PROPOSAL GEN":
        st.session_state.earning_potential = "Rs 140k"
        st.session_state.earning_pct = 88
        project_subject = user_query if len(user_query) > 12 else "Logo & Brand Identity Design Project"
        proposal_body = (
            f"Hi there! I saw your requirement for {project_subject} and I'd love to help you create a clean, high-impact result that stands out.\n\n"
            f"My goal is to deliver a modern, conversion-focused solution tailored specifically to your brand. "
            f"I will provide 3 initial concepts, fast revisions, and all source files ready for web and print.\n\n"
            f"I have helped multiple startups build their brand and digital presence from scratch, and I am ready to bring that same dedication to your project.\n\n"
            f"Let's chat—what is the core style or goal you want your brand to convey?"
        )
        formatted_prop = proposal_body.replace("\n", "<br>")
        html = (
            "<p><strong>Shabash!</strong> Competing on Fiverr and Upwork requires a proposal that is short, professional, and focuses on the client's problem. Don't just talk about yourself; talk about their brand.</p>"
            "<p>Here is a ready-to-customize winning proposal:</p>"
            "<h4>✍️ The Proposal</h4>"
            f'<p style="background:#06120D; border-left:3px solid #10B981; padding:0.85rem 1rem; border-radius:8px; color:#F8FAFC;">{formatted_prop}</p>'
            "<p>💡 <strong>RozgarAI Pro-Tip:</strong> <strong>Don't Copy-Paste blindly!</strong> Always mention one specific detail from the client's job description. This shows you actually read their brief.</p>"
            "<p>🎯 <strong>Fit Score: 8/10</strong> — <strong>Why it works:</strong> It asks a clear question at the end. On Fiverr/Upwork, getting the client to reply to your message is 50% of the battle won. <strong>Behtareen!</strong></p>"
            "<p>➡️ <strong>Next Step:</strong> Download the PDF/JPG copy below, customize the details, and send it immediately.</p>"
        )
        export_sections = [
            ("Project Target", project_subject),
            ("Winning Cover Proposal", proposal_body),
            ("RozgarAI Bidding Checklist", "- Mention 1 specific detail from client brief\n- Attach 2 relevant portfolio samples\n- End with a direct discovery question"),
        ]
        return {
            "feature": "PROPOSAL GEN",
            "html": html,
            "export_title": "WINNING FREELANCE PROPOSAL",
            "export_sub": f"Prepared by {st.session_state.user_name} | RozgarAI",
            "export_sections": export_sections,
            "file_prefix": "RozgarAI_Proposal",
        }

    if feature == "INTERVIEW PREP":
        st.session_state.earning_potential = "Rs 110k"
        st.session_state.earning_pct = 80
        html = (
            "<p><strong>Assalam-o-Alaikum!</strong> Pakistani software houses, agencies, aur remote interviewers ke top questions aur winning answers yeh hain:</p>"
            "<ul>"
            '<li><strong>1. "Tell us about yourself and your projects."</strong><br><em>Formula:</em> Present + Past + Proof. Example: "I am a Digital Builder specializing in Python &amp; UI workflows. I recently built RozgarAI to help Pakistani youth discover skills and generate ATS resumes."</li>'
            '<li><strong>2. "What if you don\'t know a specific tool we use?"</strong><br><em>The "I Don\'t Know" Rule:</em> Never lie. Say: <em>"I haven\'t worked with that specific tool yet, but I am a quick learner and can pick it up within a week."</em></li>'
            "<li><strong>3. Dress Code &amp; First Impression:</strong><br>Even for a developer or designer role, wear a neat button-down shirt or a clean Kameez Shalwar with a waistcoat. First impressions matter!</li>"
            "</ul>"
            "<h4>💰 Salary Expectation (Pakistani Market Reality Check)</h4>"
            "<ul>"
            "<li><strong>Small Startup:</strong> PKR 35,000 – 55,000 / month</li>"
            "<li><strong>Mid-sized Agency:</strong> PKR 55,000 – 85,000 / month</li>"
            "<li><strong>Software House / International Remote:</strong> PKR 85,000 – 150,000+ / month</li>"
            "</ul>"
            "<p>➡️ <strong>Next Step:</strong> Spend 30 minutes tonight reviewing the README and live demo of your best GitHub/Behance project so you can explain it clearly tomorrow.</p>"
        )
        export_sections = [
            ("Top Interview Questions & Answers", "1. Tell us about yourself (Present + Past + Proof)\n2. Handling unknown tools honestly with fast-learning proof\n3. Live project walkthrough strategy"),
            ("Pakistan Salary Benchmarks (PKR)", "- Small Startup: PKR 35,000 - 55,000\n- Mid-Sized Agency: PKR 55,000 - 85,000\n- Software House / Remote: PKR 85,000 - 150,000+"),
        ]
        return {
            "feature": "INTERVIEW PREP",
            "html": html,
            "export_title": "INTERVIEW PREP & SALARY GUIDE",
            "export_sub": "Pakistan Tech & Agency Edition | RozgarAI",
            "export_sections": export_sections,
            "file_prefix": "RozgarAI_Interview_Prep",
        }

    if feature == "DAILY HUSTLE":
        st.session_state.earning_potential = "Rs 85k"
        st.session_state.earning_pct = 74
        html = (
            "<p><strong>Assalam-o-Alaikum! Behtareen choice.</strong> Balancing studies with freelancing is the smartest way to become Self-Made in Pakistan. A student who earns even <strong>$100 – $200 (PKR 28,000 – 56,000+)</strong> a month is already ahead of the crowd.</p>"
            "<h4>⚡ The Student Freelancer Daily Hustle</h4>"
            "<ul>"
            "<li><strong>Task 1 — Learning (Technical): 45 Minutes</strong><br>Watch one focused tutorial on your core skill and replicate the output immediately.</li>"
            "<li><strong>Task 2 — Portfolio Building: 60 Minutes</strong><br>Improve one project, GitHub repo, or Behance case study daily.</li>"
            "<li><strong>Task 3 — Client Outreach (The Golden Hour): 45 Minutes</strong><br>Send 3–5 custom proposals between <strong>11 PM – 1 AM (PKT)</strong> when US/UK clients are most active.</li>"
            "</ul>"
            "<p>⚠️ <strong>Reality Check:</strong> Your first 20 proposals might get rejected or ignored. <strong>Dil chota nahi karna!</strong> Consistency is the only difference between a successful freelancer and someone who quits.</p>"
        )
        export_sections = [
            ("Daily 2.5-Hour Student Schedule", "- 45 Mins: Technical Skill Practice\n- 60 Mins: Portfolio & Project Execution\n- 45 Mins: Client Proposals (11 PM - 1 AM PKT Golden Hour)"),
            ("Student Survival Rules", "- Charge devices before load-shedding\n- Download offline video lessons\n- Stay consistent past the first 20 proposals"),
        ]
        return {
            "feature": "DAILY HUSTLE",
            "html": html,
            "export_title": "STUDENT FREELANCER DAILY HUSTLE
