import os
import json
from groq import Groq
from dotenv import load_dotenv
from catalog import get_catalog_for_prompt

load_dotenv()
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def call_llm(prompt: str, max_tokens: int = 2000) -> str:
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=max_tokens,
    )
    return resp.choices[0].message.content

def clean_json(text: str) -> str:
    t = text.strip()
    if "```" in t:
        parts = t.split("```")
        t = parts[1] if len(parts) > 1 else parts[0]
        if t.startswith("json"):
            t = t[4:]
    return t.strip()

def extract_skills(text: str, role: str) -> list:
    prompt = f"""Extract all technical skills, tools, frameworks, and technologies from this {role}.
Return ONLY a JSON array of strings. No explanation. No markdown. No extra text.
Example: ["Python", "Docker", "React", "PostgreSQL", "AWS"]

{role.upper()} TEXT:
{text[:3000]}"""
    result = clean_json(call_llm(prompt, max_tokens=500))
    return json.loads(result)

def generate_pathway(gaps: list, role: str, candidate_name: str = "Candidate") -> dict:
    actionable = [g for g in gaps if g["priority"] in ["high", "medium"]][:8]

    if not actionable:
        return {
            "total_weeks": 0,
            "overview": "Candidate is already well-matched for this role.",
            "modules": [],
        }

    catalog_text = get_catalog_for_prompt()

    prompt = f"""You are an expert corporate onboarding coach.
Candidate: {candidate_name}
Target role: {role}

SKILL GAPS TO ADDRESS (sorted by priority):
{json.dumps(actionable, indent=2)}

AVAILABLE COURSE CATALOG — only recommend from this list:
{catalog_text}

Return ONLY valid JSON, no explanation, no markdown:
{{
  "total_weeks": <number>,
  "overview": "<2 sentence summary>",
  "priority_focus": ["<top skill 1>", "<top skill 2>", "<top skill 3>"],
  "modules": [
    {{
      "week": <number>,
      "skill": "<skill>",
      "gap_score": <number>,
      "priority": "<high/medium>",
      "course_id": "<id from catalog>",
      "course_title": "<title>",
      "course_url": "<url>",
      "goal": "<measurable goal>",
      "milestone": "<verification>",
      "reasoning": "<why this matters>"
    }}
  ]
}}"""

    result = clean_json(call_llm(prompt, max_tokens=2500))
    return json.loads(result)
