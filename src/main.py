import json
import re
from cv_parser import load_master_cv, extract_all_skills, get_all_experience_bullets
from sentence_transformers import SentenceTransformer, util
from JDParser import parse_job_description
from relevance_engine import compute_relevance

if __name__ == "__main__":
    # tailor_cv(
    #     master_cv_path="../data/MasterCV.json",
    #     job_posting_path="../data/jd.txt",
    #     output_path="../tailored_cv.json"
    # )

    cv = load_master_cv("./data/MasterCV.json")
    job_text = open("./data/jd.txt", "r", encoding="utf8").read()

    # Parse JD
    jd = parse_job_description(job_text)

    # Get experience bullets in your new dict format
    exp_bullets = get_all_experience_bullets(cv)

    # Compute relevance
    ranking = compute_relevance(cv, jd, exp_bullets)

    # View results
    print("Top 10 skills:", ranking["ranked_skills"][:10])
    print("Experience ranking:", {k: v["score"] for k, v in ranking["experience"].items()})

    # print("Skills:", extract_all_skills(cv))
    # print("Experience bullets:", get_all_experience_bullets(cv))
