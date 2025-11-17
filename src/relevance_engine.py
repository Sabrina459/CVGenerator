# relevance_engine.py

import numpy as np
from sentence_transformers import SentenceTransformer, util
from cv_parser import extract_all_skills

# -----------------------------
# LOAD EMBEDDING MODEL (FREE)
# -----------------------------
# You can change this to a faster/better one
# Options: "all-MiniLM-L6-v2" (384 dims), or "all-mpnet-base-v2" (768 dims, more accurate)
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
embedder = SentenceTransformer(EMBED_MODEL_NAME)


def embed(texts):
    """Safe wrapper. Accepts a list of strings and returns numpy array."""
    if not texts:
        return np.zeros((0, embedder.get_sentence_embedding_dimension()))
    return embedder.encode(texts, convert_to_tensor=False)


# -------------------------------------------------------------------
# RANK SKILLS
# -------------------------------------------------------------------
def rank_skills(cv, jd_data):
    """
    Returns skills sorted by relevance to JD.
    jd_data is the output of parse_job_description().
    """
    skills = extract_all_skills(cv)
    if not skills:
        return []

    # JD reference: keywords + tech candidates
    jd_texts = jd_data["keywords"] + jd_data["tech_candidates"]
    jd_emb = embed(jd_texts)

    skill_emb = embed(skills)

    # cosine similarities
    scores = util.cos_sim(skill_emb, jd_emb).cpu().numpy()  # shape (num_skills, num_jd_terms)
    max_scores = scores.max(axis=1) if scores.size > 0 else np.zeros(len(skills))

    ranked = sorted(zip(skills, max_scores), key=lambda x: x[1], reverse=True)
    return ranked


# -------------------------------------------------------------------
# RANK EXPERIENCE + BULLET POINTS
# -------------------------------------------------------------------
def rank_experience(cv, jd_data, exp_bullets):
    """
    exp_bullets: dict { exp_index: [bullet1, bullet2, ...] }

    Returns:
    {
       exp_index: {
         "score": float,
         "ranked_bullets": [(bullet_text, score), ...]
       },
       ...
    }
    """

    # JD terms embedding
    jd_texts = jd_data["keywords"] + jd_data["tech_candidates"]
    jd_emb = embed(jd_texts)

    result = {}

    for exp_index, bullets in exp_bullets.items():
        if not bullets:
            result[exp_index] = {"score": 0.0, "ranked_bullets": []}
            continue

        bullet_emb = embed(bullets)
        scores = util.cos_sim(bullet_emb, jd_emb).cpu().numpy()

        # each bullet’s best match
        bullet_scores = scores.max(axis=1)

        # experience score = mean of bullet scores
        exp_score = float(np.mean(bullet_scores))

        ranked_bullets = sorted(
            zip(bullets, bullet_scores),
            key=lambda x: x[1],
            reverse=True
        )

        result[exp_index] = {
            "score": exp_score,
            "ranked_bullets": ranked_bullets
        }

    return result


# -------------------------------------------------------------------
# RANK PROJECTS
# -------------------------------------------------------------------
def rank_projects(cv, jd_data):
    jd_texts = jd_data["keywords"] + jd_data["tech_candidates"]
    jd_emb = embed(jd_texts)

    project_ranks = []
    for p in cv.get("projects", []):
        text = " ".join(p.get("description", []) + p.get("tech", []) + [p.get("name", "")])
        emb = embed([text])
        score = util.cos_sim(emb, jd_emb).cpu().numpy().max()
        project_ranks.append((p, score))

    return sorted(project_ranks, key=lambda x: x[1], reverse=True)


# -------------------------------------------------------------------
# RANK PUBLICATIONS
# -------------------------------------------------------------------
def rank_publications(cv, jd_data):
    jd_texts = jd_data["keywords"] + jd_data["tech_candidates"]
    jd_emb = embed(jd_texts)

    pub_ranks = []
    for p in cv.get("publications", []):
        text = " ".join([p.get("title", ""), p.get("conference", "")] + p.get("authors", []))
        emb = embed([text])
        score = util.cos_sim(emb, jd_emb).cpu().numpy().max()
        pub_ranks.append((p, score))

    return sorted(pub_ranks, key=lambda x: x[1], reverse=True)


# -------------------------------------------------------------------
# MAIN ENTRY: FULL RELEVANCE COMPUTATION
# -------------------------------------------------------------------
def compute_relevance(cv, jd_data, exp_bullets):
    """
    Returns a structured ranking package:
    {
      "ranked_skills": [(skill, score), ...],
      "experience": {
          exp_index: {
             "score": float,
             "ranked_bullets": [(bullet, score), ...]
          }
      },
      "ranked_projects": [(project_obj, score)],
      "ranked_publications": [(publication_obj, score)]
    }
    """

    ranked_skills = rank_skills(cv, jd_data)
    ranked_experience = rank_experience(cv, jd_data, exp_bullets)
    ranked_projects = rank_projects(cv, jd_data)
    ranked_publications = rank_publications(cv, jd_data)

    return {
        "ranked_skills": ranked_skills,
        "experience": ranked_experience,
        "ranked_projects": ranked_projects,
        "ranked_publications": ranked_publications
    }
