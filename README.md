# 🚀 Rozgar AI — Career & Freelancing Co-Pilot

**Rozgar AI** is an end-to-end career acceleration and freelancing co-pilot built specifically for **Pakistani students, fresh graduates, and independent freelancers**. It bridges the gap between raw technical/digital skills and paid global or local opportunities through structured skill diagnostics, curated job matching, high-converting proposal generation, ATS resume optimization, and a 30-day execution roadmap.

---

## ✨ Core Features

1. **🎯 Skill Discovery & Career Track Matcher**
   - Evaluates readiness across high-demand tracks (*AI & Automation Specialist*, *Full-Stack Web & MVP Developer*, *Digital Growth & Meta Ads Strategist*, and *Data & BI Analyst*).
   - Calculates real-time skill match percentages, local PKR salary benchmarks, global freelance hourly rates, and priority skill gaps.

2. **💼 Smart Job & Gig Radar**
   - Filters remote and local opportunities across **Upwork, LinkedIn, Rozee.pk, and Direct Startup Roles**.
   - Ranks listings dynamically by skill overlap and lets users send any job directly into the Proposal Generator with one click.

3. **✍️ High-Converting Proposal Generator**
   - Crafts tailored freelance proposals in multiple tones (*Value-First & Consultative*, *Direct & Punchy*, and *Startup & MVP Focused*).
   - Includes instant `.txt` export for fast bidding on Upwork, Fiverr, and LinkedIn.

4. **📄 ATS CV Studio (Analyzer & Builder)**
   - **Audit Mode:** Parses uploaded `.pdf` or `.txt` resumes, calculates an ATS compatibility score, flags missing role keywords, and rewrites professional summaries and experience bullets.
   - **Builder Mode:** Generates a clean, ATS-compliant resume from scratch with instant download.

5. **🗓️ 30-Day Execution Roadmap**
   - Interactive week-by-week milestone tracker tailored to the user's selected career track with live progress tracking and downloadable action plans.

---

## ⚙️ Dual-Engine Architecture (Zero-Latency Pitch Mode + Live AI)

- **🟢 Pitch / Demo Mode (Default — No API Key Required):** Runs 100% self-contained using a deterministic domain intelligence engine with zero external API dependencies and `0ms` latency—ideal for live investor pitches, hackathons, and offline demos.
- **🔵 Live Gemini API Mode (Optional):** Includes a built-in sidebar toggle allowing users to plug in a Google Gemini API key (`gemini-2.5-flash`) at any time for dynamic generative responses, with automatic fallback protection.

---

## 🛠️ Tech Stack

- **Frontend & App Framework:** Python, Streamlit (`>=1.38.0`)
- **Document Parsing:** `pypdf` (`>=4.2.0`)
- **Optional Generative AI SDK:** `google-genai` (`>=0.3.0`)
- **Theming & UI:** Custom CSS + `.streamlit/config.toml` (Executive Emerald & Slate Palette)

---

## 📂 Project Structure

```text
Rozgar-AI/
├── .streamlit/
│   └── config.toml        # Locked color theme & typography configuration
├── app.py                 # Main Streamlit application & dual-engine logic
├── requirements.txt       # Python dependencies for Streamlit Cloud
└── README.md              # Project documentation
