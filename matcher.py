"""Finds the saved question that is closest to the student's question.

Two scores are mixed: meaning (sentence embeddings) and spelling (shared letters).
Spelling helps with Telugu typed in English letters and with words like "bonafide".
"""
import streamlit as st

import faq_store

MODEL_NAME = "intfloat/multilingual-e5-small"
MEANING_SHARE = 0.7   # 70% meaning, 30% spelling
SURE = 0.64           # at or above this, show the answer
MARGIN = 0.04         # ...but only if it beats the second-best question by this much
MAYBE = 0.45          # between MAYBE and SURE, show "did you mean" suggestions


@st.cache_resource(show_spinner="Starting the bot. The first time takes a few minutes.")
def load_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def to_vectors(texts):
    """Turn sentences into lists of numbers that represent their meaning."""
    return load_model().encode(["query: " + text for text in texts], normalize_embeddings=True)


@st.cache_resource(show_spinner=False, max_entries=1)
def _build_index(file_time):
    """Prepare all saved questions. Runs again only when the Excel file changes."""
    from sklearn.feature_extraction.text import TfidfVectorizer

    phrases, owners = [], []
    for faq in faq_store.load_faqs():
        if not (faq["question"] and faq["answer"] and faq["source_document"]):
            continue  # unfinished rows are never shown to students
        for phrase in [faq["question"], *faq["other_ways_to_ask"].split("|")]:
            if phrase.strip():
                phrases.append(phrase.strip())
                owners.append(faq)
    if not phrases:
        return None
    speller = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
    letters = speller.fit_transform(phrases)
    return to_vectors(phrases), speller, letters, owners


def find_matches(question):
    """Return (answer, suggestions, score).

    answer is one FAQ when the bot is sure, otherwise None.
    suggestions is a list of up to three FAQs when the bot is only partly sure.
    """
    index = _build_index(faq_store.FAQ_PATH.stat().st_mtime_ns)
    if index is None:
        return None, [], 0.0
    vectors, speller, letters, owners = index
    # Raw meaning scores sit between about 0.75 and 1, so stretch them to 0 to 1
    meaning = ((vectors @ to_vectors([question])[0] - 0.75) / 0.25).clip(0, 1)
    spelling = (letters @ speller.transform([question]).T).toarray()[:, 0]
    scores = MEANING_SHARE * meaning + (1 - MEANING_SHARE) * spelling

    best = {}  # best score for each FAQ, over all its phrasings
    for faq, score in zip(owners, scores):
        if score > best.get(faq["id"], (0, None))[0]:
            best[faq["id"]] = (float(score), faq)
    ranked = sorted(best.values(), key=lambda pair: -pair[0])[:3]
    if not ranked:
        return None, [], 0.0
    top = ranked[0][0]
    second = ranked[1][0] if len(ranked) > 1 else 0.0
    if top >= SURE and top - second >= MARGIN:
        return ranked[0][1], [], top
    if top >= MAYBE:
        return None, [faq for _, faq in ranked], top
    return None, [], top
