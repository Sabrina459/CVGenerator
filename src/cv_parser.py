# cv_parser.py
import json
import re


def _norm(s):
    """Normalize text: strip, collapse whitespace, ensure string."""
    if not isinstance(s, str):
        return ""
    return re.sub(r"\s+", " ", s.strip())


def load_master_cv(path):
    """
    Load and validate the CV JSON structure.
    Returns a dict with normalized fields:
      {
        "info": {...},
        "education": [...],
        "skills": {...},
        "experience": [...],
        "projects": [...],
        "publications": [...],
      }
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            cv = json.load(f)
    except Exception as e:
        raise RuntimeError(f"Could not load CV JSON: {e}")

    # Good default structure, in case sections are missing.
    parsed = {
        "info": {},
        "education": [],
        "skills": {},
        "experience": [],
        "projects": [],
        "publications": []
    }

    # ---- INFO SECTION (always included as-is) ----
    if "info" in cv:
        parsed["info"] = {
            k: _norm(v) for k, v in cv.get("info", {}).items()
        }

    # ---- EDUCATION ----
    if "education" in cv and isinstance(cv["education"], list):
        edu = []
        for e in cv["education"]:
            edu.append({
                "degree": _norm(e.get("degree", "")),
                "school": _norm(e.get("school", "")),
                "location": _norm(e.get("location", "")),
                "start": _norm(e.get("start", "")),
                "end": _norm(e.get("end", "")),
                "details": [_norm(d) for d in e.get("details", []) if _norm(d)]
            })
        parsed["education"] = edu

    # ---- SKILLS ----
    # Skills may have several categories (technical, soft, tools, etc.)
    if "skills" in cv and isinstance(cv["skills"], dict):
        skills = {}
        for cat, items in cv["skills"].items():
            if isinstance(items, list):
                skills[cat] = [_norm(i) for i in items if _norm(i)]
        parsed["skills"] = skills

    # ---- EXPERIENCE ----
    if "experience" in cv and isinstance(cv["experience"], list):
        exp = []
        for e in cv["experience"]:
            exp.append({
                "title": _norm(e.get("role", "")),
                "company": _norm(e.get("company", "")),
                "location": _norm(e.get("place", "")),
                "dates": _norm(e.get("dates", "")),
                "responsibilities": [_norm(b) for b in e.get("responsibilities", []) if _norm(b)]
            })
        parsed["experience"] = exp

    # ---- PROJECTS ----
    if "projects" in cv and isinstance(cv["projects"], list):
        proj = []
        for p in cv["projects"]:
            proj.append({
                "name": _norm(p.get("name", "")),
                "description": [_norm(d) for d in p.get("description", []) if _norm(d)],
                "tech": [_norm(t) for t in p.get("tech", []) if _norm(t)]
            })
        parsed["projects"] = proj

    # ---- PUBLICATIONS ----
    if "publications" in cv and isinstance(cv["publications"], list):
        pubs = []
        for p in cv["publications"]:
            pubs.append({
                "title": _norm(p.get("title", "")),
                "conference": _norm(p.get("conference", "")),
                "year": _norm(str(p.get("year", ""))),
                "authors": [_norm(a) for a in p.get("authors", []) if _norm(a)]
            })
        parsed["publications"] = pubs

    return parsed


# -----------------------------------------------------------
# Utility helpers downstream will rely on:
#  get_all_experience_bullets(cv)
#  flatten_all_text(cv)
#  extract_all_skills(cv)
# -----------------------------------------------------------

def get_all_experience_bullets(cv):
    """Return a flat list of all bullet texts, each bullet a dict {exp_index, bullet_text}."""
    bullets = {}
    for i, exp in enumerate(cv.get("experience", [])):
        bullets[i] = []
        for b in exp.get("responsibilities", []):
            bullets[i].append(b)
    return bullets


def flatten_all_text(cv):
    """
    Flatten all text in the CV into a list of strings.
    Useful for embedding or semantic search.
    """
    texts = []

    # Info section text values
    texts.extend([v for v in cv.get("info", {}).values()])

    # Education details
    for e in cv.get("education", []):
        texts.extend(
            [e.get("degree", ""), e.get("institution", ""), e.get("dates", ""), e.get("major", ""), e.get("gpa", "")])
        texts.extend(e.get("achievements", []))
        texts.extend(e.get("coursework", []))

    # Skills
    for cat, items in cv.get("skills", {}).items():
        texts.append(cat)
        texts.extend(items)

    # Experience
    for e in cv.get("experience", []):
        texts.extend([
            e.get("title", ""), e.get("company", ""), e.get("place", ""), e.get("dates", "")
        ])
        texts.extend(e.get("responsibilities", []))

    # Projects
    for p in cv.get("projects", []):
        texts.append(p.get("name", ""))
        texts.extend(p.get("role", []))
        texts.extend(p.get("impact", []))

    # Publications
    for p in cv.get("publications", []):
        texts.extend([
            p.get("title", ""), p.get("venue", ""), p.get("date", "")
        ])
        texts.extend(p.get("notes", ""))

    # Final normalization
    return [_norm(t) for t in texts if _norm(t)]


def extract_all_skills(cv):
    """Return a flat list of all skills across categories."""
    skills = []
    for cat, items in cv.get("skills", {}).items():
        skills.extend(items)
    return [_norm(s) for s in skills if _norm(s)]
