from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from parser import extract_text_from_pdf, extract_text_from_string
from gap_engine import analyze_gaps
from llm import extract_skills, generate_pathway

app = FastAPI(title="AI Adaptive Onboarding Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    jd_text: str = Form(...),
    role_name: str = Form(default="Software Engineer"),
    candidate_name: str = Form(default="Candidate"),
):
    resume_text = extract_text_from_pdf(await resume.read())
    jd_clean = extract_text_from_string(jd_text)

    resume_skills = extract_skills(resume_text, "resume")
    jd_skills = extract_skills(jd_clean, "job description")

    gaps = analyze_gaps(resume_skills, jd_skills)
    pathway = generate_pathway(gaps, role_name, candidate_name)

    strong = [g for g in gaps if g["category"] == "strong_match"]
    needs  = [g for g in gaps if g["category"] == "needs_work"]
    missing= [g for g in gaps if g["category"] == "missing"]

    avg_match = round(sum(g["match_score"] for g in gaps) / len(gaps)) if gaps else 100

    return {
        "candidate_name": candidate_name,
        "role": role_name,
        "overall_match": avg_match,
        "total_skills": len(jd_skills),
        "strong_count": len(strong),
        "needs_count": len(needs),
        "missing_count": len(missing),
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "gaps": gaps,
        "pathway": pathway,
    }

@app.get("/health")
def health():
    return {"status": "ok"}

# Serve frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
