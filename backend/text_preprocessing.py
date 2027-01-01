"""Cleaning, tokenization and stop-word removal."""
import re

import nltk
from nltk.tokenize import wordpunct_tokenize
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


def _load_stop_words():
    try:
        from nltk.corpus import stopwords
        try:
            return set(stopwords.words("english"))
        except LookupError:
            nltk.download("stopwords", quiet=True)
            return set(stopwords.words("english"))
    except Exception:  # offline: use scikit-learn's list
        return set(ENGLISH_STOP_WORDS)


STOP_WORDS = _load_stop_words()


def clean_text(text):
    text = text.lower()
    text = re.sub(r"https?://\S+|\S+@\S+", " ", text)
    # Keep names such as C++ and C# as distinct words
    text = text.replace("c++", "cplusplus").replace("c#", "csharp")
    return re.sub(r"[^a-z0-9\s]", " ", text)


def preprocess(text):
    tokens = wordpunct_tokenize(clean_text(text))
    return " ".join(t for t in tokens if t not in STOP_WORDS and len(t) > 1)
