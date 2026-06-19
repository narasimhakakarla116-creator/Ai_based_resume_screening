import re
import pdfplumber
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# Safe imports for google-genai
try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

# Predefined list of skills across various domains
SKILLS_DB = [
    # Programming Languages
    "python", "java", "c\\+\\+", "c#", "go", "rust", "javascript", "typescript", "ruby", "php", 
    "swift", "kotlin", "scala", "r", "matlab", "perl", "bash", "shell", "html", "css", "sql", "nosql",
    
    # Frameworks & Libraries
    "react", "angular", "vue", "next\\.js", "nuxt", "django", "flask", "fastapi", "spring boot", 
    "node\\.js", "express", "jquery", "bootstrap", "tailwindcss", "sass", "less", "redux", "graphql",
    "pytorch", "tensorflow", "keras", "scikit-learn", "sklearn", "pandas", "numpy", "opencv", "nltk", "spacy",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s", "terraform", "ansible", 
    "jenkins", "git", "github", "gitlab", "bitbucket", "ci/cd", "circleci", "prometheus", "grafana",
    
    # Databases & Big Data
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra", "dynamodb", "sqlite",
    "hadoop", "spark", "hive", "kafka", "snowflake", "bigquery",
    
    # Design & Product
    "figma", "sketch", "adobe xd", "photoshop", "illustrator", "ui/ux", "user interface", "user experience",
    "wireframing", "prototyping", "product management", "jira", "confluence", "trello",
    
    # Business & Soft Skills
    "agile", "scrum", "project management", "communication", "leadership", "teamwork", "collaboration",
    "problem solving", "critical thinking", "time management", "negotiation", "marketing", "seo", "sales"
]

def extract_text_from_pdf(pdf_file):
    """
    Extracts text from an uploaded PDF file using pdfplumber.
    """
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def clean_text(text):
    """
    Cleans text by removing unnecessary whitespaces and lowercasing.
    """
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_contact_info(text):
    """
    Extracts candidate Name, Email, Phone, and Professional Links (LinkedIn/GitHub/Portfolio)
    using regular expressions and text structure heuristics.
    """
    info = {
        "name": "Unknown Candidate",
        "email": "Not Found",
        "phone": "Not Found",
        "linkedin": "",
        "github": "",
        "portfolio": ""
    }
    
    # 1. Email Extraction
    email_match = re.search(r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b', text)
    if email_match:
        info["email"] = email_match.group(0)
        
    # 2. Phone Number Extraction (Supports diverse formats)
    phone_match = re.search(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', text)
    if phone_match:
        info["phone"] = phone_match.group(0)
        
    # 3. LinkedIn Link
    linkedin_match = re.search(r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?', text, re.IGNORECASE)
    if linkedin_match:
        info["linkedin"] = linkedin_match.group(0)
        
    # 4. GitHub Link
    github_match = re.search(r'(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?', text, re.IGNORECASE)
    if github_match:
        info["github"] = github_match.group(0)

    # 5. Extract Name (Heuristic: first non-empty lines, check if they don't contain common words, numbers, or links)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:5]:  # Look at first 5 lines
        # Ignore lines with email, phone, links, or digits
        if "@" in line or "http" in line or ".com" in line or any(char.isdigit() for char in line):
            continue
        # Check if the line has 2-4 words, starts with letters (typical name)
        words = line.split()
        if 1 <= len(words) <= 4 and all(w.isalpha() or '-' in w for w in words):
            info["name"] = line
            break
            
    return info

def extract_skills(text):
    """
    Extracts matches from our predefined list of skills.
    """
    matched_skills = set()
    cleaned = text.lower()
    for skill in SKILLS_DB:
        # Match whole words only, escape any dots/plus signs if necessary
        pattern = r'\b' + skill + r'\b'
        if re.search(pattern, cleaned):
            # Clean skill representation for display
            clean_name = skill.replace('\\', '')
            matched_skills.add(clean_name.title() if len(clean_name) > 3 else clean_name.upper())
    return sorted(list(matched_skills))

def extract_experience_years(text):
    """
    Extracts numeric years of experience from the resume text using regex patterns.
    """
    # Look for numbers associated with experience keywords
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:work\s+)?experience',
        r'(?:experience:?)\s*(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+in\b'
    ]
    
    max_years = 0
    cleaned = text.lower()
    for pattern in patterns:
        matches = re.findall(pattern, cleaned)
        for match in matches:
            try:
                years = int(match)
                if years > max_years and years < 45:  # Sanity check
                    max_years = years
            except ValueError:
                continue
    return max_years

def extract_job_experience_requirement(job_desc):
    """
    Estimates the years of experience requested in the job description.
    """
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:work\s+)?experience',
        r'(?:require[sd]|minimum|at\s+least)\s+(\d+)\+?\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)\s+required'
    ]
    cleaned = job_desc.lower()
    for pattern in patterns:
        match = re.search(pattern, cleaned)
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                pass
    return 0  # Default to 0 if not specified

def match_education(text, job_desc):
    """
    Rough education level match (Bachelor, Master, PhD).
    Returns (match_score, candidate_edu, required_edu)
    """
    edu_levels = {
        "phd": 3,
        "doctorate": 3,
        "master": 2,
        "m.s.": 2,
        "ms": 2,
        "mba": 2,
        "bachelor": 1,
        "b.s.": 1,
        "bs": 1,
        "degree": 0
    }
    
    cleaned_resume = text.lower()
    cleaned_job = job_desc.lower()
    
    # Determine candidate's highest edu level
    candidate_val = 0
    candidate_edu = "None Detected"
    for edu, val in edu_levels.items():
        if re.search(r'\b' + re.escape(edu) + r'\b', cleaned_resume):
            if val > candidate_val:
                candidate_val = val
                candidate_edu = edu.upper()
                
    # Determine job's required edu level
    required_val = 0
    required_edu = "No Specific Degree Required"
    for edu, val in edu_levels.items():
        if re.search(r'\b' + re.escape(edu) + r'\b', cleaned_job):
            if val > required_val:
                required_val = val
                required_edu = edu.upper()
                
    # Match score
    if required_val == 0:
        score = 100
    elif candidate_val >= required_val:
        score = 100
    elif candidate_val == 0:
        score = 30
    else:
        score = 60
        
    return score, candidate_edu, required_edu

def calculate_ats_metrics(resume_text, job_desc, weights):
    """
    Calculates detailed ATS scoring breakdown.
    weights: dict containing {'semantic': float, 'skill': float, 'experience': float}
    """
    if not resume_text.strip() or not job_desc.strip():
        return {
            "total_score": 0,
            "semantic_score": 0,
            "skill_score": 0,
            "experience_score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "all_skills": [],
            "years_exp": 0,
            "req_years": 0,
            "candidate_edu": "None Detected",
            "required_edu": "No Specific Degree Required"
        }
        
    # 1. Semantic Cosine Similarity
    documents = [resume_text, job_desc]
    tfidf = TfidfVectorizer(stop_words='english')
    try:
        matrix = tfidf.fit_transform(documents)
        semantic_score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except Exception:
        semantic_score = 0.0
        
    # 2. Skill Match
    job_skills = extract_skills(job_desc)
    resume_skills = extract_skills(resume_text)
    
    matched_skills = [s for s in job_skills if s in resume_skills]
    missing_skills = [s for s in job_skills if s not in resume_skills]
    
    if len(job_skills) > 0:
        skill_score = (len(matched_skills) / len(job_skills)) * 100
    else:
        # If no skills identified in the job description, default to candidate skills length ratio
        skill_score = min(len(resume_skills) * 10, 100.0) if len(resume_skills) > 0 else 50.0
        
    # 3. Experience & Education Match
    cand_exp = extract_experience_years(resume_text)
    req_exp = extract_job_experience_requirement(job_desc)
    
    # Experience ratio
    if req_exp == 0:
        exp_score = 100.0
    elif cand_exp >= req_exp:
        exp_score = 100.0
    else:
        exp_score = (cand_exp / req_exp) * 100.0
        
    edu_score, cand_edu, req_edu = match_education(resume_text, job_desc)
    
    # Combined experience and education score
    experience_score = (exp_score * 0.7) + (edu_score * 0.3)
    
    # Calculate Total ATS Score using weights
    w_sum = weights['semantic'] + weights['skill'] + weights['experience']
    if w_sum > 0:
        total_score = (
            (semantic_score * weights['semantic']) +
            (skill_score * weights['skill']) +
            (experience_score * weights['experience'])
        ) / w_sum
    else:
        total_score = 0.0
        
    return {
        "total_score": round(total_score, 1),
        "semantic_score": round(semantic_score, 1),
        "skill_score": round(skill_score, 1),
        "experience_score": round(experience_score, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "years_exp": cand_exp,
        "req_years": req_exp,
        "candidate_edu": cand_edu,
        "required_edu": req_edu,
        "all_skills": resume_skills
    }

def generate_ai_evaluation(resume_text, job_desc, api_key=None):
    """
    Generates structured AI evaluation (verdict, summary, and interview questions)
    using the Gemini API. If no API key is available or the call fails,
    it falls back to a rule-based generator.
    """
    # 1. Resolve API key
    key = api_key or os.environ.get("GEMINI_API_KEY")
    
    # 2. Try live Gemini API call if enabled
    if HAS_GENAI and key:
        try:
            client = genai.Client(api_key=key)
            prompt = f"""
            Analyze the following candidate's resume text against the target job description.
            
            Target Job Description:
            \"\"\"{job_desc}\"\"\"
            
            Candidate Resume:
            \"\"\"{resume_text}\"\"\"
            
            You must provide a structured analysis containing:
            1. Verdict: Choose EXACTLY one of: "Highly Recommended", "Strong Match", "Potential Match", "Not Recommended".
            2. Executive Summary: A concise 3-sentence summary of candidate's overall profile, main strengths fitting this role, and notable missing gaps.
            3. Interview Questions: Exactly 3 customized interview questions specifically tailored to evaluate their weak areas or clarify details from their resume.
            
            Respond strictly in valid JSON format with the following keys:
            {{
                "verdict": "Verdict string here",
                "summary": "3-sentence executive summary here",
                "questions": [
                    "Question 1 here",
                    "Question 2 here",
                    "Question 3 here"
                ]
            }}
            """
            
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            
            # Parse response text
            import json
            data = json.loads(response.text.strip())
            return {
                "verdict": data.get("verdict", "Potential Match"),
                "summary": data.get("summary", "AI screening completed successfully."),
                "questions": data.get("questions", [
                    "What makes you a good fit for this role?",
                    "Can you elaborate on your experience relevant to the job requirements?",
                    "How do you handle technical challenges in your previous projects?"
                ]),
                "is_mock": False
            }
        except Exception as e:
            # Fallback on failure
            print(f"Gemini API Error: {e}")
            
    # 3. Fallback Heuristic Generator (Mock AI)
    # Let's extract details from resume/job to make the fallback look extremely smart and accurate
    metrics = calculate_ats_metrics(resume_text, job_desc, {"semantic": 40.0, "skill": 40.0, "experience": 20.0})
    score = metrics["total_score"]
    
    # Decide verdict based on score
    if score >= 75:
        verdict = "Highly Recommended"
    elif score >= 60:
        verdict = "Strong Match"
    elif score >= 40:
        verdict = "Potential Match"
    else:
        verdict = "Not Recommended"
        
    # Construct a smart fallback summary
    cand_info = extract_contact_info(resume_text)
    name = cand_info["name"]
    matched = ", ".join(metrics["matched_skills"][:4])
    missing = ", ".join(metrics["missing_skills"][:3])
    years = metrics["years_exp"]
    req = metrics["req_years"]
    
    summary_parts = []
    summary_parts.append(f"{name} displays a {verdict.lower()} profile with a calculated ATS match score of {score}%.")
    
    if matched:
        summary_parts.append(f"Key strengths include demonstrated proficiency in {matched}.")
    else:
        summary_parts.append("The profile lacks explicit keyword alignment with key technical skills requested in the job description.")
        
    if missing:
        summary_parts.append(f"To improve alignment, the candidate could benefit from experience in {missing}.")
    elif years < req:
        summary_parts.append(f"The candidate has {years} years of experience, which is slightly below the requested {req} years.")
    else:
        summary_parts.append("The candidate meets or exceeds the core requested requirements for this role.")
        
    summary = " ".join(summary_parts)
    
    # Custom fallback interview questions
    questions = []
    if metrics["missing_skills"]:
        questions.append(f"Can you talk about your exposure to or willingness to learn {metrics['missing_skills'][0]}?")
    else:
        questions.append("What specific challenges did you face with the technologies listed on your resume, and how did you overcome them?")
        
    if years < req:
        questions.append(f"The job requires {req} years of experience, and you have {years}. How does your intensive experience compensate for this duration difference?")
    else:
        questions.append(f"How would you apply your {years} years of experience to lead projects and mentor junior team members here?")
        
    questions.append("Can you describe a challenging project where you had to collaborate cross-functionally to achieve a tight deadline?")
    
    # Ensure exactly 3 questions
    while len(questions) < 3:
        questions.append("Can you share your perspective on learning new tools and methodologies as required by a changing project landscape?")
    questions = questions[:3]
    
    return {
        "verdict": verdict,
        "summary": summary,
        "questions": questions,
        "is_mock": True
    }
