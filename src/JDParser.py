# jd_parser.py
import re
from collections import Counter
import spacy
import json

# load spaCy model once
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # helpful hint if model missing
    raise RuntimeError("spaCy model 'en_core_web_sm' not found. Run: python -m spacy download en_core_web_sm")

# regex to catch common tech tokens (node.js, c++, c#, aws, gcp, reactjs, sql, rest, api, figma)
_TECH_REGEX = re.compile(
    r'\b([A-Za-z0-9+#.]+(?:/[A-Za-z0-9+#.]+)?(?:\.[A-Za-z0-9]+)?(?:-?[A-Za-z0-9]+)?)\b'
)

# common stop words and short ignorable tokens
_STOP = {"will", "ability", "skills", "experience", "years", "work", "team", "using", "use", "responsible",
         "responsibilities", "including", "including", "experience", "required", "preferred", "knowledge",
         "knowledgeable", "strong", "good", "excellent", "ability"}
# additional trivial tokens to ignore when picking keywords
_IGNORE_SHORT = {'the', 'and', 'for', 'with', 'in', 'on', 'by', 'to', 'of', 'a', 'an', 'as', 'or'}


def _normalize_text(text: str) -> str:
    return re.sub(r'\s+', ' ', (text or "").strip())


def extract_noun_phrases(text: str, min_len=3):
    """Return noun-chunks (multi-word) and compound noun tokens."""
    doc = nlp(text)
    phrases = []
    for nc in doc.noun_chunks:
        ph = nc.text.strip()
        # discard very short/chaff chunks
        if len(ph) >= min_len and not all(tok.lower_ in _IGNORE_SHORT for tok in nc):
            phrases.append(ph)
    return phrases


def extract_verbs(text: str, top_k=20):
    doc = nlp(text)
    verbs = [token.lemma_.lower() for token in doc if token.pos_ == "VERB" and len(token.lemma_) > 2]
    count = Counter(verbs)
    return [v for v, _ in count.most_common(top_k)]


def extract_tech_candidates(text: str, top_k=40):
    """
    Heuristic extraction of tokens that look like technology/tool names.
    It collects capitalized tokens, tokens with dots (node.js), pluses (C++), hashes (C#),
    and common ALLCAPS acronyms like SQL, AWS.
    """
    tokens = _TECH_REGEX.findall(text)
    candidates = []
    for t in tokens:
        # normalize a few well-known forms
        t_norm = t.strip()
        if len(t_norm) <= 1:
            continue
        # remove trailing punctuation
        t_norm = re.sub(r'[,:;]$', '', t_norm)
        # ignore pure numbers
        if t_norm.isdigit():
            continue
        # heuristics: keep tokens that have upper-case or digits or special chars common in tech names
        if re.search(r'[A-Z]{2,}|[+#.]|[0-9]', t_norm) or t_norm.lower() in ("sql","aws","gcp","azure","docker","kubernetes","react","angular","vue","node","python","java","typescript","figma","sketch","c#"):
            candidates.append(t_norm)
    # frequency order
    cnt = Counter([c for c in candidates if len(c) > 1])
    return [c for c, _ in cnt.most_common(top_k)]


def detect_seniority(text: str):
    """Detect likely seniority from JD text."""
    text_l = text.lower()
    if re.search(r'\b(senior|sr\.?|lead|principal|staff)\b', text_l):
        return "senior"
    if re.search(r'\b(junior|jr\.?|entry[-\s]?level|associate)\b', text_l):
        return "junior"
    if re.search(r'\b(mid[-\s]?level|midlevel|intermediate)\b', text_l):
        return "mid"
    # management hints
    if re.search(r'\b(manager|director|vp|vice president)\b', text_l):
        return "manager"
    return None


def parse_job_description(text: str, top_k_keywords=30):
    """
    Main function to parse JD and return structured info.
    Returns a dict:
      {
        raw_text: "...",
        keywords: [...],        # sorted noun-phrases by frequency
        tech_candidates: [...], # heuristic tech/tool tokens
        verbs: [...],           # common action verbs
        seniority: "senior"/"junior"/"mid"/"manager" or None
      }
    """
    text = _normalize_text(text)
    if not text:
        return {
            "raw_text": "",
            "keywords": [],
            "tech_candidates": [],
            "verbs": [],
            "seniority": None
        }

    # noun phrases
    noun_phrases = extract_noun_phrases(text, min_len=3)

    # frequency of noun phrases (lowercased)
    np_norm = [re.sub(r'\s+', ' ', ph.strip().lower()) for ph in noun_phrases]
    # filter out stop tokens
    np_norm = [ph for ph in np_norm if ph not in _STOP and not all(tok in _IGNORE_SHORT for tok in ph.split())]

    np_counts = Counter(np_norm)
    top_nps = [p for p, _ in np_counts.most_common(top_k_keywords)]

    # tech candidates
    techs = extract_tech_candidates(text, top_k=40)

    # verbs
    verbs = extract_verbs(text, top_k=30)

    seniority = detect_seniority(text)

    return {
        "raw_text": text,
        "keywords": top_nps,
        "tech_candidates": techs,
        "verbs": verbs,
        "seniority": seniority
    }


# utility quick-run if executed directly
if __name__ == "__main__":
    job_text = open("../data/jd.txt","r",encoding="utf-8").read()
    out = parse_job_description(job_text)
    print(json.dumps(out, indent=2))
