# 📄 AI Resume Screening & Ranking System

An intelligent Applicant Tracking System (ATS) powered by NLP — built with **Streamlit**, **scikit-learn**, and **Google Gemini AI**.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 📤 **PDF Upload** | Upload one or more candidate resume PDFs |
| 🔍 **Entity Extraction** | Auto-extracts name, email, phone, LinkedIn, GitHub |
| 🤖 **Semantic Similarity** | TF-IDF cosine similarity between resume and JD |
| 🛠️ **Skill Matching** | Matches 100+ skills across tech, cloud, design & soft skills |
| 🎓 **Edu & Exp Scoring** | Detects years of experience and education level |
| ⚖️ **Custom Weights** | Tune semantic / skill / experience score contribution |
| 📊 **Visual Dashboard** | Interactive charts, ranked table, skill gap analysis |
| ✨ **AI Insights** | Gemini 2.5 Flash summaries & tailored interview questions |
| 📥 **CSV Export** | Download full rankings as CSV |

---

## 🛠️ Setup & Installation

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

> ⚠️ **Do NOT run with `python app.py`** — Streamlit apps must be launched with `streamlit run`.

### 3. (Optional) Add Gemini API Key

For live AI summaries and interview questions, enter your **Gemini API Key** in the sidebar.  
Get one free at: https://aistudio.google.com/

---

## 📁 Project Structure

```
Ai_based_resume_screening/
├── app.py              # Main Streamlit application
├── utils.py            # Core NLP/ATS utility functions
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 📦 Dependencies

- `streamlit` — Web app framework
- `pdfplumber` — PDF text extraction
- `pandas` — Data manipulation
- `scikit-learn` — TF-IDF & cosine similarity
- `plotly` — Interactive charts
- `google-genai` — Gemini AI integration

---

## 💡 How It Works

1. **Upload** candidate PDF resumes via the sidebar
2. **Set** a job description (or pick a template)
3. **Adjust** ATS score weights to match your hiring priorities
4. **View** the ranked candidate dashboard with skill gap analysis
5. **Download** the full report as CSV

---

## 🧪 Demo Mode

Click **"Load Sample Candidates & Job Description"** on the welcome screen to instantly test with 4 pre-built candidate profiles.
