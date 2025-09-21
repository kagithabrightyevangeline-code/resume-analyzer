# app.py
import streamlit as st
from PyPDF2 import PdfReader
from docx import Document
import re

# --- Helper Functions ---

def extract_text_from_pdf(file):
    text = ""
    reader = PdfReader(file)
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def extract_text_from_docx(file):
    text = ""
    doc = Document(file)
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

def extract_text(file):
    if file.type == "application/pdf":
        return extract_text_from_pdf(file)
    elif file.type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       "application/msword"]:
        return extract_text_from_docx(file)
    else:
        return ""

def parse_keywords(text):
    """Extract lowercase words as keywords from text."""
    return set(re.findall(r'\b\w+\b', text.lower()))

def analyze_resume(resume_text, jd_keywords, jd_certificates):
    resume_keywords = parse_keywords(resume_text)
    
    # Skills match
    matched_skills = jd_keywords.intersection(resume_keywords)
    missing_skills = jd_keywords.difference(resume_keywords)
    
    # Certificates match
    matched_certificates = jd_certificates.intersection(resume_keywords)
    missing_certificates = jd_certificates.difference(resume_keywords)
    
    # Simple relevance scoring
    total_items = len(jd_keywords) + len(jd_certificates)
    matched_items = len(matched_skills) + len(matched_certificates)
    score = round((matched_items / total_items) * 100, 2) if total_items > 0 else 0
    
    feedback = {
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_certificates": matched_certificates,
        "missing_certificates": missing_certificates,
    }
    return feedback

# --- Streamlit UI ---
st.set_page_config(page_title="Resume Relevance Analyzer", layout="wide")
st.title("📄 Resume Relevance Analyzer")

# Upload Job Description
st.header("1️⃣ Upload Job Description")
jd_file = st.file_uploader("Upload Job Description (PDF/DOCX/TXT)", type=['pdf','docx','txt'])
if jd_file:
    if jd_file.type == "text/plain":
        jd_text = str(jd_file.read(), "utf-8")
    else:
        jd_text = extract_text(jd_file)
    
    st.success("Job Description uploaded successfully!")
    
    # Optionally input skills and certificates manually
    st.subheader("Optional: Extract skills & certificates from JD (comma separated)")
    skills_input = st.text_input("Skills:", "")
    certs_input = st.text_input("Certificates:", "")
    
    jd_skills = set([s.strip().lower() for s in skills_input.split(",") if s.strip()]) or parse_keywords(jd_text)
    jd_certificates = set([c.strip().lower() for c in certs_input.split(",") if c.strip()])
    
    st.write("Detected Skills:", jd_skills)
    st.write("Detected Certificates:", jd_certificates)
    
    # Upload Resumes
    st.header("2️⃣ Upload Resumes")
    resume_files = st.file_uploader("Upload Multiple Resumes (PDF/DOCX)", type=['pdf','docx'], accept_multiple_files=True)
    
    if resume_files:
        results = []
        for resume_file in resume_files:
            resume_text = extract_text(resume_file)
            feedback = analyze_resume(resume_text, jd_skills, jd_certificates)
            feedback["resume_name"] = resume_file.name
            results.append(feedback)
        
        st.header("3️⃣ Resume Analysis Results")
        for res in results:
            st.subheader(f"📄 {res['resume_name']}")
            st.write(f"**Relevance Score:** {res['score']}%")
            st.write(f"**Matched Skills:** {', '.join(res['matched_skills']) if res['matched_skills'] else 'None'}")
            st.write(f"**Missing Skills:** {', '.join(res['missing_skills']) if res['missing_skills'] else 'None'}")
            st.write(f"**Matched Certificates:** {', '.join(res['matched_certificates']) if res['matched_certificates'] else 'None'}")
            st.write(f"**Missing Certificates:** {', '.join(res['missing_certificates']) if res['missing_certificates'] else 'None'}")
            st.markdown("---")

