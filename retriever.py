"""Hybrid search over schemes: multilingual embeddings + keyword overlap (keyword-only fallback).
Works for English, Hinglish and Hindi (Devanagari) queries."""
import re
from eligibility import load_json

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"  # supports Hindi + English
KEYWORD_WEIGHT = 0.5
STOPWORDS = {
    "ke", "ka", "ki", "me", "mein", "liye", "hai", "kaise", "kya", "se", "ko", "or", "aur",
    "yojana", "scheme", "for", "the", "a", "of", "to", "in", "and", "is", "i", "my",
    "के", "का", "की", "में", "को", "से", "और", "है", "लिए", "कैसे", "क्या", "योजना", "मुझे", "मेरे",
}


def scheme_to_text(s):
    text = (f"{s['name']}. {s.get('tags', '')}. Eligibility: {s['eligibility']}. "
            f"Benefits: {s['benefits']}. Documents: {', '.join(s['documents'])}.")
    for d in s.get("display", {}).values():  # English + Hindi text
        text += f" {d['name']}. {d['eligibility']}. {d['benefits']}."
    return text


def _tokens(text):
    # \w plus the Devanagari block (without danda marks) so Hindi words are not split
    return set(re.findall(r"[\w\u0900-\u0963\u0966-\u097F]+", text.lower())) - STOPWORDS


class Retriever:
    def __init__(self):
        self.schemes = load_json("schemes.json")
        self.docs = [scheme_to_text(s) for s in self.schemes]
        self.doc_tokens = [_tokens(d) for d in self.docs]
        self.mode = "keyword"
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(MODEL_NAME)
            self.emb = self.model.encode(self.docs, normalize_embeddings=True)
            self.mode = "semantic"
        except Exception:
            pass  # falls back to keyword search

    def search(self, query, k=3):
        qt = _tokens(query)
        kw = [len(qt & dt) / (len(qt) or 1) for dt in self.doc_tokens]
        if self.mode == "semantic":
            q = self.model.encode([query], normalize_embeddings=True)[0]
            sem = (self.emb @ q).tolist()
            scores = [s + KEYWORD_WEIGHT * w for s, w in zip(sem, kw)]
        else:
            scores = kw
        order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [(self.schemes[i], float(scores[i])) for i in order]
