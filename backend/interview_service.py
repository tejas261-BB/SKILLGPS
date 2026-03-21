import json
from llm import call_llm, clean_json

def generate_questions(skill: str, role: str) -> list:
    prompt = f"""Generate 5 interview questions for skill "{skill}" for a {role}.
Mix: 2 conceptual, 2 scenario-based, 1 follow-up.
Return ONLY valid JSON array: [{{"id":"q1","question":"<q>","type":"conceptual|scenario|followup"}}]"""
    try:
        qs = json.loads(clean_json(call_llm(prompt, max_tokens=800)))
        for i, q in enumerate(qs): q["id"] = f"q{i+1}"
        return qs[:7]
    except:
        return [
            {"id":"q1","question":f"Explain {skill} and its core concepts.","type":"conceptual"},
            {"id":"q2","question":f"When would you choose {skill} over alternatives?","type":"conceptual"},
            {"id":"q3","question":f"Describe a real problem you solved using {skill}.","type":"scenario"},
            {"id":"q4","question":f"How would you debug a complex {skill} issue in production?","type":"scenario"},
            {"id":"q5","question":f"What are the limitations of {skill} and how do you work around them?","type":"followup"},
        ]

def generate_report(skill: str, qa_pairs: list) -> dict:
    if not qa_pairs:
        return {"overall_score":0,"strengths":[],"weak_areas":["No answers provided"],"confidence":"Low","revisit_topics":[skill],"summary":"No data."}
    qa_text = "\n".join(f"Q: {qa['question']}\nA: {qa.get('answer','(no answer)')}" for qa in qa_pairs)
    prompt = f"""Evaluate this mock interview for skill: {skill}.
{qa_text[:2000]}
Return ONLY valid JSON: {{"overall_score":<0-100>,"strengths":["<s>"],"weak_areas":["<w>"],"confidence":"Low|Medium|High","revisit_topics":["<t>"],"summary":"<2 sentences>"}}"""
    try:
        return json.loads(clean_json(call_llm(prompt, max_tokens=500)))
    except:
        answered = sum(1 for qa in qa_pairs if qa.get("answer","").strip() not in ["","(skipped)"])
        score = int(answered/len(qa_pairs)*70) if qa_pairs else 0
        return {"overall_score":score,"strengths":["Attempted questions"],"weak_areas":["Needs more depth"],"confidence":"Medium","revisit_topics":[skill],"summary":f"You answered {answered}/{len(qa_pairs)} questions. Keep practicing."}
