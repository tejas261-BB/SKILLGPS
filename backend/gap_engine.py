from sentence_transformers import SentenceTransformer, util

print("Loading SBERT model (first run downloads ~80MB)...")
sbert = SentenceTransformer("all-MiniLM-L6-v2")
print("SBERT ready.")

def analyze_gaps(resume_skills: list, jd_skills: list) -> list:
    if not resume_skills or not jd_skills:
        return []

    r_emb = sbert.encode(resume_skills, convert_to_tensor=True)
    j_emb = sbert.encode(jd_skills, convert_to_tensor=True)

    results = []
    for i, jd_skill in enumerate(jd_skills):
        cos_scores = util.cos_sim(j_emb[i], r_emb)[0]
        best_score = float(cos_scores.max())
        best_match = resume_skills[int(cos_scores.argmax())]

        if best_score >= 0.85:
            category = "strong_match"
            priority = "none"
        elif best_score >= 0.65:
            category = "needs_work"
            priority = "medium"
        else:
            category = "missing"
            priority = "high"

        results.append({
            "skill": jd_skill,
            "match_score": round(best_score * 100),
            "gap_score": round((1 - best_score) * 100),
            "category": category,
            "priority": priority,
            "best_resume_match": best_match,
            "reasoning": (
                f"JD requires '{jd_skill}'. "
                f"Closest skill in resume: '{best_match}' "
                f"(semantic similarity: {round(best_score * 100)}%). "
                f"Status: {category.replace('_', ' ')}."
            ),
        })

    return sorted(results, key=lambda x: x["gap_score"], reverse=True)
