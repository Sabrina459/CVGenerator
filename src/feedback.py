# src/feedback.py
import json, uuid, os

def save_feedback(job_posting, selected_ids, master_path="data/master_cv.json", out_dir="data/examples"):
    os.makedirs(out_dir, exist_ok=True)
    example = {"job_posting": job_posting, "relevant_ids": selected_ids}
    fname = f"{out_dir}/example_{uuid.uuid4().hex}.jsonl"
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(example, f, ensure_ascii=False)
        f.write("\n")
    print("Saved feedback to", fname)
