# selector.py

from embedder import Embedder

class SectionSelector:
    def __init__(self, master_cv):
        self.master_cv = master_cv
        self.embedder = Embedder()

    def rank_sections(self, job_posting):
        ranked = []

        for section_name, entries in self.master_cv.items():

            if not isinstance(entries, list):
                continue

            for entry in entries:
                text = " ".join(entry.values())  # flatten fields
                score = self.embedder.similarity(job_posting, text)

                ranked.append({
                    "section": section_name,
                    "entry": entry,
                    "score": score
                })

        ranked.sort(key=lambda x: x["score"], reverse=True)
        return ranked

    def select_top(self, job_posting, limit=5):
        ranked = self.rank_sections(job_posting)
        return ranked[:limit]
