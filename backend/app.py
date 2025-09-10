from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json, re
import numpy as np
from sentence_transformers import SentenceTransformer

app = FastAPI(title="HR Assistant Chatbot", version="1.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("employees.json", "r", encoding="utf-8") as f:
    DATA = json.load(f)
EMPLOYEES: List[Dict[str, Any]] = DATA.get("employees", [])

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)

def employee_text(emp: Dict[str, Any]) -> str:
    skills = ", ".join(emp.get("skills", []))
    projects = ", ".join(emp.get("projects", []))
    return f"Name: {emp['name']}. Skills: {skills}. Experience: {emp['experience_years']} years. Projects: {projects}. Availability: {emp['availability']}."

EMP_TEXTS = [employee_text(e) for e in EMPLOYEES]
EMP_EMB = model.encode(EMP_TEXTS, normalize_embeddings=True)

class ChatRequest(BaseModel):
    query: str
    top_k: int = 6

SKILL_PATTERN = re.compile(r"python|java|react native|react|angular|aws|docker|kubernetes|terraform|.net|c#|pytorch|nlp|ml|node\.js|graphql|spark|airflow|go|gcp|azure|fastapi|flask|django", re.IGNORECASE)
PROJECT_KEYWORDS = re.compile(r"healthcare|e-?commerce|telemedicine|mlops|data lake|iot|fraud|banking|payments|kpi|analytics|chatbot|mobile|pos|sre", re.IGNORECASE)
EXP_PATTERN = re.compile(r"(?:more than|greater than|>=|at least)?\s*(\d+)\+?\s*(?:years?|yrs?)", re.IGNORECASE)
AVAIL_PATTERN = re.compile(r"\b(available|busy|free)\b", re.IGNORECASE)

def parse_hints(query: str):
    skills = list({m.group(0).lower() for m in SKILL_PATTERN.finditer(query)})
    projects = list({m.group(0).lower() for m in PROJECT_KEYWORDS.finditer(query)})
    years = None
    ym = EXP_PATTERN.search(query)
    if ym:
        years = int(ym.group(1))
    avail = None
    am = AVAIL_PATTERN.search(query)
    if am:
        avail = 'available' if am.group(1).lower() in ('available','free') else 'busy'
    return {"skills": skills, "projects": projects, "min_years": years, "availability": avail}

def skill_match(emp_skills, needed_skills):
    ek = [s.lower() for s in emp_skills]
    for need in needed_skills:
        if need.lower() not in ek:
            return False
    return True

def project_match(emp_projects, needed_projects):
    ep = " ".join([p.lower() for p in emp_projects])
    for pr in needed_projects:
        if pr.lower() not in ep:
            return False
    return True

def filter_structured(emp: Dict[str, Any], hints: Dict[str, Any]) -> bool:
    if hints.get("min_years") is not None and emp["experience_years"] < hints["min_years"]:
        return False
    if hints.get("availability") and emp["availability"].lower() != hints["availability"]:
        return False
    if hints.get("skills"):
        if not skill_match(emp.get("skills", []), hints.get("skills", [])):
            return False
    if hints.get("projects"):
        if not project_match(emp.get("projects", []), hints.get("projects", [])):
            return False
    return True

def semantic_search(query: str, top_k: int = 6):
    q_emb = model.encode([query], normalize_embeddings=True)
    sims = (q_emb @ EMP_EMB.T)[0]
    idxs = np.argsort(-sims)[:top_k]
    return idxs.tolist()

def format_recommendation(query: str, hints: Dict[str, Any], emps: List[Dict[str, Any]]):
    bullets = []
    for e in emps:
        bullets.append({
            "id": e["id"],
            "name": e["name"],
            "skills": e["skills"],
            "experience_years": e["experience_years"],
            "projects": e["projects"],
            "availability": e["availability"],
            "match_reason": f"Skills: {', '.join(e['skills'])}; Exp: {e['experience_years']} yrs; Projects: {', '.join(e['projects'])}; Availability: {e['availability']}"
        })
    return {"query": query, "parsed": hints, "recommendations": bullets}

@app.get("/employees/search")
async def employee_search(skill: Optional[str] = None, min_exp: Optional[int] = None, availability: Optional[str] = None, project: Optional[str] = None):
    results = []
    for e in EMPLOYEES:
        ok = True
        if skill:
            ok = ok and (skill.lower() in [s.lower() for s in e.get("skills", [])])
        if min_exp is not None:
            ok = ok and (e.get("experience_years", 0) >= min_exp)
        if availability:
            ok = ok and (e.get("availability", "").lower() == availability.lower())
        if project:
            ok = ok and any(project.lower() in p.lower() for p in e.get("projects", []))
        if ok:
            results.append(e)
    return results

@app.post("/chat")
async def chat(req: ChatRequest):
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    hints = parse_hints(query)
    idxs = semantic_search(query, top_k=req.top_k)
    candidates = [EMPLOYEES[i] for i in idxs]
    filtered = [e for e in candidates if filter_structured(e, hints)]
    final = filtered if filtered else candidates
    final.sort(key=lambda e: (e["availability"] != "available", -e["experience_years"]))
    response = format_recommendation(query, hints, final)
    return response