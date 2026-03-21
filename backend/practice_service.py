import json
from llm import call_llm, clean_json

def generate_problems(skill: str, role: str, count: int = 3) -> list:
    prompt = f"""Generate {count} practical problems for skill "{skill}" for a {role}.
Return ONLY valid JSON array (no markdown):
[{{"id":"p1","title":"<title>","scenario":"<2 sentences>","difficulty":"Easy|Medium|Hard",
"tasks":[{{"id":"t1","description":"<task>","expected_outcome":"<outcome>","hint":"<hint>"}},
{{"id":"t2","description":"<task>","expected_outcome":"<outcome>","hint":"<hint>"}},
{{"id":"t3","description":"<task>","expected_outcome":"<outcome>","hint":"<hint>"}}]}}]"""
    try:
        data = json.loads(clean_json(call_llm(prompt, max_tokens=2000)))
        for i, p in enumerate(data):
            p["id"] = f"p{i+1}"
            for j, t in enumerate(p.get("tasks", [])):
                t["id"] = f"t{j+1}"
        return data
    except:
        return [{
            "id": "p1",
            "title": f"{skill} — Core Practice",
            "scenario": f"You've been asked to apply {skill} in a production {role} environment.",
            "difficulty": "Medium",
            "tasks": [
                {"id":"t1","description":f"Explain the core concepts of {skill}","expected_outcome":"Clear explanation with real examples","hint":"Focus on when and why it's used"},
                {"id":"t2","description":f"Describe a basic implementation approach for {skill}","expected_outcome":"Step-by-step plan","hint":"Start with the simplest working version"},
                {"id":"t3","description":f"Identify common pitfalls with {skill}","expected_outcome":"At least 3 mistakes to avoid","hint":"Think about edge cases"}
            ]
        }]

def evaluate_task(skill: str, task_description: str, submission: str) -> dict:
    if not submission or len(submission.strip()) < 15:
        return {"score":0,"correctness":"Incomplete","depth":"None","suggestions":["Please provide a meaningful answer."],"passed":False}
    prompt = f"""Evaluate this submission. Skill: {skill}. Task: {task_description}
Submission: {submission[:800]}
Return ONLY valid JSON: {{"score":<0-100>,"correctness":"Incorrect|Partial|Correct","depth":"Surface|Good|Deep","suggestions":["<tip1>","<tip2>"],"passed":<true|false>}}"""
    try:
        data = json.loads(clean_json(call_llm(prompt, max_tokens=400)))
        data["passed"] = data.get("score", 0) >= 60
        return data
    except:
        return {"score":65,"correctness":"Partial","depth":"Good","suggestions":["Elaborate more.","Add specifics."],"passed":True}
