"""Semantic similarity with Sentence Transformers."""
from functools import lru_cache

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def _chunks(text, size=120):
    # The model reads only about 256 tokens at once, so split long documents
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)] or [""]


def semantic_scores(job_text, resume_texts):
    """Return one 0-1 score per resume, or None if the model is unavailable."""
    try:
        model = _load_model()
        job = model.encode(_chunks(job_text), normalize_embeddings=True)
        scores = []
        for text in resume_texts:
            resume = model.encode(_chunks(text), normalize_embeddings=True)
            # For each part of the job, take the best matching part of the resume
            best = (job @ resume.T).max(axis=1)
            scores.append(float(min(max(best.mean(), 0), 1)))
        return scores
    except Exception as error:
        print(f"Semantic model unavailable: {error}")
        return None
