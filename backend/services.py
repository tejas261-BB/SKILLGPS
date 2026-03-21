"""
services.py — Modular AI services for advanced analytics.
All functions are designed to be additive and safe to call independently.
"""

import json
import re
from llm import call_llm, clean_json


def compute_readiness_level(overall_match: int, missing_count: int, strong_count: int, total_skills: int) -> dict:
    """Compute hiring readiness level and label."""
    if total_skills == 0:
        return {"level": "Unknown", "label": "—", "color": "gray"}
    
    strong_pct = (strong_count / total_skills) * 100 if total_skills > 0 else 0
    missing_pct = (missing_count / total_skills) * 100 if total_skills > 0 else 0

    if overall_match >= 80 and missing_pct <= 15:
        return {"level": "Job Ready", "label": "🟢 Job Ready", "color": "green", "xp": 900, "tier": 3}
    elif overall_match >= 60 and missing_pct <= 40:
        return {"level": "Intermediate", "label": "🟡 Intermediate", "color": "orange", "xp": 500, "tier": 2}
    else:
        return {"level": "Beginner", "label": "🔴 Beginner", "color": "red", "xp": 200, "tier": 1}


def compute_skill_weights(gaps: list) -> list:
    """
    Add importance weighting to each gap item.
    High gap_score + missing = Critical. Low gap_score but present = Optional.
    """
    enriched = []
    for g in gaps:
        score = g.get("gap_score", 0)
        cat = g.get("category", "missing")

        if cat == "missing" and score >= 70:
            importance = "Critical"
            importance_color = "red"
        elif cat == "missing" or (cat == "needs_work" and score >= 50):
            importance = "Important"
            importance_color = "orange"
        elif cat == "needs_work":
            importance = "Nice to Have"
            importance_color = "yellow"
        else:
            importance = "Optional"
            importance_color = "green"

        severity = round((score * 0.7 + (100 if cat == "missing" else 50 if cat == "needs_work" else 0) * 0.3) / 100 * 10, 1)
        enriched.append({
            **g,
            "importance": importance,
            "importance_color": importance_color,
            "severity_score": min(severity, 10.0),
        })
    return enriched


def compute_hiring_readiness_score(overall_match: int, gaps: list, resume_text: str) -> dict:
    """
    Compute a comprehensive hiring readiness score (0-100).
    Based on: skill match (60%), experience signals (25%), project depth (15%).
    """
    skill_score = overall_match * 0.6

    # Experience signals — look for years / seniority keywords
    exp_keywords = ["years", "year", "led", "managed", "architected", "designed", "built", "deployed", "owned"]
    exp_hits = sum(1 for kw in exp_keywords if kw.lower() in resume_text.lower())
    exp_score = min(exp_hits / len(exp_keywords) * 100, 100) * 0.25

    # Project depth — look for project/portfolio signals
    project_keywords = ["github", "project", "portfolio", "built", "developed", "created", "implemented", "launched"]
    proj_hits = sum(1 for kw in project_keywords if kw.lower() in resume_text.lower())
    proj_score = min(proj_hits / len(project_keywords) * 100, 100) * 0.15

    total = round(skill_score + exp_score + proj_score)
    return {
        "score": total,
        "skill_component": round(skill_score / 0.6),
        "experience_component": round(exp_score / 0.25),
        "project_component": round(proj_score / 0.15),
    }


def generate_resume_feedback(resume_text: str, jd_skills: list, role: str) -> dict:
    """Use LLM to generate resume improvement suggestions."""
    skills_str = ", ".join(jd_skills[:15])
    prompt = f"""You are an expert resume coach and ATS specialist.
Role: {role}
Key required skills: {skills_str}

Analyze this resume text and return ONLY valid JSON (no markdown, no explanation):
{{
  "missing_keywords": ["<keyword1>", "<keyword2>"],
  "weak_descriptions": ["<improvement suggestion 1>", "<improvement suggestion 2>", "<improvement suggestion 3>"],
  "impact_improvements": ["<bullet improvement 1>", "<bullet improvement 2>"],
  "ats_score": <0-100>,
  "strengths": ["<strength 1>", "<strength 2>"],
  "top_recommendation": "<single most important improvement>"
}}

RESUME TEXT (first 2000 chars):
{resume_text[:2000]}"""

    try:
        result = clean_json(call_llm(prompt, max_tokens=800))
        return json.loads(result)
    except Exception as e:
        return {
            "missing_keywords": [],
            "weak_descriptions": ["Unable to analyze at this time."],
            "impact_improvements": [],
            "ats_score": 50,
            "strengths": [],
            "top_recommendation": "Ensure your resume clearly lists all technical skills from the job description.",
            "error": str(e)
        }


def generate_project_suggestions(gaps: list, role: str, candidate_name: str) -> list:
    """Generate personalized project ideas based on skill gaps."""
    missing_skills = [g["skill"] for g in gaps if g["category"] == "missing"][:6]
    needs_skills = [g["skill"] for g in gaps if g["category"] == "needs_work"][:4]
    target_skills = missing_skills + needs_skills

    if not target_skills:
        return []

    prompt = f"""You are a senior engineering mentor.
Candidate: {candidate_name}
Target Role: {role}
Skills to build projects around: {', '.join(target_skills)}

Generate 4 portfolio project ideas. Return ONLY valid JSON array (no markdown):
[
  {{
    "title": "<project title>",
    "description": "<2 sentence description>",
    "skills_covered": ["<skill1>", "<skill2>"],
    "difficulty": "<Beginner|Intermediate|Advanced>",
    "estimated_hours": <number>,
    "github_starter": "<brief starter idea>",
    "why_it_matters": "<1 sentence on impact for hiring>"
  }}
]"""

    try:
        result = clean_json(call_llm(prompt, max_tokens=1200))
        return json.loads(result)
    except Exception as e:
        return []


def generate_interview_prep(gaps: list, role: str) -> dict:
    """Generate interview preparation topics and questions."""
    strong_skills = [g["skill"] for g in gaps if g["category"] == "strong_match"][:5]
    focus_skills = [g["skill"] for g in gaps if g["category"] in ["missing", "needs_work"]][:5]

    prompt = f"""You are a senior technical interviewer at a top tech company.
Role: {role}
Candidate's strengths: {', '.join(strong_skills)}
Candidate's gaps: {', '.join(focus_skills)}

Generate interview prep material. Return ONLY valid JSON (no markdown):
{{
  "likely_topics": ["<topic1>", "<topic2>", "<topic3>", "<topic4>", "<topic5>"],
  "behavioral_questions": ["<question1>", "<question2>", "<question3>"],
  "technical_questions": [
    {{"question": "<q>", "skill": "<skill>", "difficulty": "<Easy|Medium|Hard>"}},
    {{"question": "<q>", "skill": "<skill>", "difficulty": "<Easy|Medium|Hard>"}},
    {{"question": "<q>", "skill": "<skill>", "difficulty": "<Easy|Medium|Hard>"}},
    {{"question": "<q>", "skill": "<skill>", "difficulty": "<Easy|Medium|Hard>"}}
  ],
  "system_design_topic": "<one system design topic relevant to the role>",
  "preparation_tip": "<single best preparation tip>"
}}"""

    try:
        result = clean_json(call_llm(prompt, max_tokens=1000))
        return json.loads(result)
    except Exception as e:
        return {
            "likely_topics": ["Data Structures", "Algorithms", "System Design", "Behavioral", "Domain Knowledge"],
            "behavioral_questions": [
                "Tell me about a challenging project you worked on.",
                "Describe a time you had to learn a new technology quickly.",
                "How do you approach debugging a complex issue?"
            ],
            "technical_questions": [],
            "system_design_topic": f"Design a scalable system relevant to {role}",
            "preparation_tip": "Review fundamentals and practice explaining your past projects clearly.",
            "error": str(e)
        }
