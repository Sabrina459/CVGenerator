import spacy
from spacy.matcher import PhraseMatcher
# List of multi-word phrases you want to preserve as single keywords
nlp = spacy.load('en_core_web_lg')
multi_word_phrases = [
    "machine learning",
    "data analysis",
    "code review",
    "cross functional teams",
    "real time trading",
    "risk calculations",
    "object oriented design",
    "version control",
    "quality assurance",
    "emerging technologies",
    "software development principles",
    "financial markets",
    "trading systems",
    "development environments",
    "data science"
]
phrase_matcher=PhraseMatcher(nlp.vocab)
phrase_matcher.add(multi_word_phrases)


def parse_jd(job_description):
    job_title=""
    keywords=[]
    key_responsibilities=[]
    qualifications=[]
    doc = nlp(job_description)
    matched_p=phrase_matcher(doc)
    for match_id,start,end in matched_p:
        keywords.append(doc[start:end].text)
    for token in doc:
        if token.pos_ in ["NOUN", "PROPN"]:
            keywords.append(token.text)


    return {"Title":job_title,"keywords" : keywords,
            "resps":key_responsibilities,
            "quals":qualifications}