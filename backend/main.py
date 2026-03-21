from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from parser import extract_text_from_pdf, extract_text_from_string
from gap_engine import analyze_gaps
from llm import extract_skills, generate_pathway
from pydantic import BaseModel
from typing import List
from services import (
    compute_readiness_level,
    compute_skill_weights,
    compute_hiring_readiness_score,
    generate_resume_feedback,
    generate_project_suggestions,
    generate_interview_prep,
)
from practice_service import generate_problems, evaluate_task
from interview_service import generate_questions, generate_report

class PracticeRequest(BaseModel):
    skill: str
    role: str = "Software Engineer"

class EvaluateRequest(BaseModel):
    skill: str
    task_description: str
    submission: str

class InterviewRequest(BaseModel):
    skill: str
    role: str = "Software Engineer"

class QAPair(BaseModel):
    question: str
    answer: str = ""

class ReportRequest(BaseModel):
    skill: str
    qa_pairs: List[QAPair]

app = FastAPI(title="Career GPS — AI Onboarding Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# Original endpoint — NOT modified (backward compat)
# ─────────────────────────────────────────────
@app.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    jd_text: str = Form(...),
    role_name: str = Form(default="Software Engineer"),
    candidate_name: str = Form(default="Candidate"),
):
    resume_bytes = await resume.read()
    resume_text = extract_text_from_pdf(resume_bytes)
    jd_clean = extract_text_from_string(jd_text)

    resume_skills = extract_skills(resume_text, "resume")
    jd_skills = extract_skills(jd_clean, "job description")

    gaps = analyze_gaps(resume_skills, jd_skills)
    pathway = generate_pathway(gaps, role_name, candidate_name)

    strong  = [g for g in gaps if g["category"] == "strong_match"]
    needs   = [g for g in gaps if g["category"] == "needs_work"]
    missing = [g for g in gaps if g["category"] == "missing"]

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


# ─────────────────────────────────────────────
# Premium endpoint — enhanced analysis with all advanced insights
# ─────────────────────────────────────────────
@app.post("/analyze-pro")
async def analyze_pro(
    resume: UploadFile = File(...),
    jd_text: str = Form(...),
    role_name: str = Form(default="Software Engineer"),
    candidate_name: str = Form(default="Candidate"),
):
    try:
        resume_bytes = await resume.read()
        resume_text = extract_text_from_pdf(resume_bytes)

        if not resume_text or len(resume_text) < 50:
            raise HTTPException(status_code=422, detail="Could not extract text from PDF. Please ensure the PDF is not scanned/image-only.")

        jd_clean = extract_text_from_string(jd_text)

        if not jd_clean or len(jd_clean) < 30:
            raise HTTPException(status_code=422, detail="Job description is too short. Please paste the full JD.")

        # Core analysis (same as /analyze)
        resume_skills = extract_skills(resume_text, "resume")
        jd_skills = extract_skills(jd_clean, "job description")
        gaps = analyze_gaps(resume_skills, jd_skills)
        pathway = generate_pathway(gaps, role_name, candidate_name)

        strong  = [g for g in gaps if g["category"] == "strong_match"]
        needs   = [g for g in gaps if g["category"] == "needs_work"]
        missing = [g for g in gaps if g["category"] == "missing"]
        avg_match = round(sum(g["match_score"] for g in gaps) / len(gaps)) if gaps else 100

        # Advanced analytics
        enriched_gaps     = compute_skill_weights(gaps)
        readiness_level   = compute_readiness_level(avg_match, len(missing), len(strong), len(jd_skills))
        hiring_readiness  = compute_hiring_readiness_score(avg_match, gaps, resume_text)
        resume_feedback   = generate_resume_feedback(resume_text, jd_skills, role_name)
        project_ideas     = generate_project_suggestions(gaps, role_name, candidate_name)
        interview_prep    = generate_interview_prep(gaps, role_name)

        return {
            # ── Core (backward compat fields) ──
            "candidate_name": candidate_name,
            "role": role_name,
            "overall_match": avg_match,
            "total_skills": len(jd_skills),
            "strong_count": len(strong),
            "needs_count": len(needs),
            "missing_count": len(missing),
            "resume_skills": resume_skills,
            "jd_skills": jd_skills,
            "gaps": enriched_gaps,
            "pathway": pathway,
            # ── Premium extras ──
            "readiness_level": readiness_level,
            "hiring_readiness": hiring_readiness,
            "resume_feedback": resume_feedback,
            "project_ideas": project_ideas,
            "interview_prep": interview_prep,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/health")
def health():
    return {"status": "ok", "version": "2.0-pro"}


# ── Practice Lab ──────────────────────────────────────────────────
@app.post("/practice/problems")
async def practice_problems(req: PracticeRequest):
    try:
        return generate_problems(req.skill, req.role)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/practice/evaluate")
async def practice_evaluate(req: EvaluateRequest):
    try:
        return evaluate_task(req.skill, req.task_description, req.submission)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── AI Interview ──────────────────────────────────────────────────
@app.post("/interview/questions")
async def interview_questions(req: InterviewRequest):
    try:
        return generate_questions(req.skill, req.role)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/interview/report")
async def interview_report(req: ReportRequest):
    try:
        pairs = [{"question": p.question, "answer": p.answer} for p in req.qa_pairs]
        return generate_report(req.skill, pairs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Serve frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
