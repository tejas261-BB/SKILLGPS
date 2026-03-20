# AI Career GPS — Adaptive Onboarding Engine

An AI-driven system that parses a resume and job description, identifies skill gaps using semantic ML, and generates a personalized learning roadmap.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Skill extraction | Groq LLM (Llama 3.3 70B) — free API |
| Semantic matching | Sentence-BERT all-MiniLM-L6-v2 — pretrained |
| Gap scoring | Cosine similarity — original algorithm |
| Pathway generation | Groq LLM grounded to course catalog |
| Backend | FastAPI + Python |
| Frontend | Vanilla HTML/CSS/JS — no framework needed |

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Then open `frontend/index.html` in browser.

## Models

- **Sentence-BERT** (`all-MiniLM-L6-v2`): pretrained embedding model, auto-downloaded via sentence-transformers
- **Llama 3.3 70B** via Groq: pretrained LLM for skill extraction and pathway generation
- **Cosine similarity**: original adaptive pathing algorithm

## Datasets (for validation)

- Kaggle Resume Dataset: kaggle.com/datasets/snehaanbhawal/resume-dataset
- Kaggle Jobs Dataset: kaggle.com/datasets/kshitizregmi/jobs-and-job-description
- O*NET Skills Taxonomy: onetcenter.org
