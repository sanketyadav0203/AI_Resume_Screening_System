"""Score and rank resumes against a job description."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.skill_extractor import analyze_job, extract_info
from backend.text_preprocessing import preprocess
from models.semantic_model import semantic_scores

WEIGHTS = {"skills": 0.5, "semantic": 0.3, "tfidf": 0.2}


def screen(job_text, resumes):
    """resumes is a list of (filename, text). Returns a result dictionary."""
    job = analyze_job(job_text)
    documents = [preprocess(job_text)] + [preprocess(text) for _, text in resumes]
    if not documents[0]:
        raise ValueError("The job description has no meaningful words.")

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(documents)
    tfidf = cosine_similarity(matrix[0], matrix[1:])[0]

    terms = vectorizer.get_feature_names_out()
    row = matrix[0].toarray()[0]
    job["keywords"] = [terms[i] for i in row.argsort()[::-1][:15] if row[i] > 0]

    semantic = semantic_scores(job_text, [text for _, text in resumes])

    candidates = []
    for i, (filename, text) in enumerate(resumes):
        info = extract_info(text)
        matched = [s for s in job["skills"] if s in info["skills"]]
        missing = [s for s in job["skills"] if s not in info["skills"]]
        parts = {"tfidf": float(tfidf[i])}
        if job["skills"]:
            parts["skills"] = len(matched) / len(job["skills"])
        if semantic:
            parts["semantic"] = semantic[i]
        total = sum(WEIGHTS[k] * v for k, v in parts.items()) / sum(WEIGHTS[k] for k in parts)
        candidates.append({
            **info,
            "file": filename,
            "score": round(total * 100, 1),
            "skill_score": round(parts.get("skills", 0) * 100, 1),
            "semantic_score": round(parts.get("semantic", 0) * 100, 1),
            "tfidf_score": round(parts["tfidf"] * 100, 1),
            "matched_skills": matched,
            "missing_skills": missing,
        })

    candidates.sort(key=lambda c: c["score"], reverse=True)
    for rank, candidate in enumerate(candidates, 1):
        candidate["rank"] = rank
    return {"job": job, "candidates": candidates, "semantic_used": semantic is not None}
