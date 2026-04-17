"""In-memory claims + embeddings when Weaviate is unavailable (demo / offline mode)."""

from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path

import numpy as np

from weaviate_client import embed_text, embed_texts

DATA_PATH = Path(__file__).parent / "insurance_data" / "claims.json"

_STOP = {
    "the", "and", "for", "was", "are", "with", "this", "that", "from", "have", "has", "had",
    "been", "not", "but", "its", "our", "his", "her", "they", "them", "their", "who", "what",
    "which", "when", "where", "how", "all", "each", "very", "just", "also", "into", "over",
    "such", "than", "too", "only", "can", "will", "got", "right", "off",
}


def _tokenize(q: str) -> list[str]:
    return [w.lower() for w in re.findall(r"\w+", q) if len(w) > 2 and w.lower() not in _STOP]


def _passes_filters(claim: dict, filters: dict | None) -> bool:
    if not filters:
        return True
    for key, value in filters.items():
        if key == "amount_gte":
            if float(claim.get("amount") or 0) < float(value):
                return False
        elif key == "amount_lte":
            if float(claim.get("amount") or 0) > float(value):
                return False
        else:
            if str(claim.get(key, "")) != str(value):
                return False
    return True


def _bm25_scores(
    claims: list[dict],
    query_words: list[str],
    k1: float = 1.2,
    b: float = 0.75,
) -> np.ndarray:
    """Simple BM25 over claim descriptions."""
    n = len(claims)
    if n == 0 or not query_words:
        return np.zeros(n)

    docs = [_tokenize(c.get("description", "")) for c in claims]
    doc_lens = np.array([max(len(d), 1) for d in docs], dtype=np.float64)
    avg_len = float(doc_lens.mean()) or 1.0

    df = {}
    for w in query_words:
        df[w] = sum(1 for d in docs if w in d)

    scores = np.zeros(n)
    for i, doc in enumerate(docs):
        tf = {}
        for t in doc:
            tf[t] = tf.get(t, 0) + 1
        s = 0.0
        for w in query_words:
            if w not in tf:
                continue
            idf = math.log((n - df.get(w, 0) + 0.5) / (df.get(w, 0) + 0.5) + 1.0)
            f = tf[w]
            denom = f + k1 * (1 - b + b * doc_lens[i] / avg_len)
            s += idf * (f * (k1 + 1)) / denom
        scores[i] = s
    return scores


class DemoClaimStore:
    """Same behavioral surface as Weaviate-backed search for lab API routes."""

    def __init__(self):
        self.claims: list[dict] = []
        self._vectors: np.ndarray | None = None
        self._vectors_normed: np.ndarray | None = None

    def reload(self) -> dict:
        limit_raw = os.getenv("DEMO_CLAIMS_LIMIT", "").strip()
        limit = int(limit_raw) if limit_raw.isdigit() else None

        if not DATA_PATH.exists():
            self.claims = []
            self._vectors = None
            self._vectors_normed = None
            return {"status": "error", "message": f"No data file at {DATA_PATH}"}

        with open(DATA_PATH) as f:
            all_claims = json.load(f)
        if limit:
            all_claims = all_claims[:limit]
        self.claims = all_claims
        descs = [c.get("description", "") for c in self.claims]
        print(f"Demo mode: computing embeddings for {len(descs)} claims (one-time)...")
        vecs = embed_texts(descs)
        arr = np.array(vecs, dtype=np.float64)
        self._vectors = arr
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self._vectors_normed = arr / norms
        return {"status": "loaded", "total": len(self.claims)}

    def count(self) -> int:
        return len(self.claims)

    def semantic_search(self, query: str, limit: int = 5, filters: dict | None = None) -> list[dict]:
        if not self.claims or self._vectors_normed is None:
            return []
        q = np.array(embed_text(query), dtype=np.float64)
        qn = q / (np.linalg.norm(q) or 1.0)
        sims = self._vectors_normed @ qn

        indexed = [(i, float(sims[i])) for i in range(len(self.claims)) if _passes_filters(self.claims[i], filters)]
        indexed.sort(key=lambda x: -x[1])
        out = []
        for i, cos in indexed[:limit]:
            c = dict(self.claims[i])
            c["_distance"] = 1.0 - cos
            c["_certainty"] = cos
            out.append(c)
        return out

    def keyword_search(self, query: str, limit: int = 5) -> list[dict]:
        if not self.claims:
            return []
        qwords = _tokenize(query)
        scores = _bm25_scores(self.claims, qwords)
        order = np.argsort(-scores)[: max(limit * 3, limit)]
        out = []
        desc_lower = [c.get("description", "").lower() for c in self.claims]
        for idx in order:
            if scores[idx] <= 0 and qwords:
                continue
            props = dict(self.claims[int(idx)])
            matched = [w for w in qwords if w in desc_lower[int(idx)]]
            props["_matched_words"] = matched
            out.append(props)
            if len(out) >= limit:
                break
        if not out and qwords:
            for i, c in enumerate(self.claims):
                props = dict(c)
                props["_matched_words"] = [w for w in qwords if w in desc_lower[i]]
                if props["_matched_words"]:
                    out.append(props)
                if len(out) >= limit:
                    break
        return out[:limit]

    def hybrid_search(self, query: str, limit: int = 5, alpha: float = 0.5) -> list[dict]:
        if not self.claims or self._vectors_normed is None:
            return []
        q = np.array(embed_text(query), dtype=np.float64)
        qn = q / (np.linalg.norm(q) or 1.0)
        sims = self._vectors_normed @ qn
        qwords = _tokenize(query)
        kw = _bm25_scores(self.claims, qwords)
        if kw.max() > 0:
            kw = kw / kw.max()
        combined = alpha * sims + (1.0 - alpha) * kw
        order = np.argsort(-combined)[:limit]
        out = []
        for idx in order:
            c = dict(self.claims[int(idx)])
            c["_score"] = float(combined[int(idx)])
            out.append(c)
        return out

    def get_embeddings_2d(self, limit: int = 100) -> list[dict]:
        if not self.claims or self._vectors is None:
            return []
        n = min(limit, len(self.claims))
        vecs = self._vectors[:n]
        if len(vecs) < 2:
            return []
        arr_centered = vecs - vecs.mean(axis=0)
        cov = np.cov(arr_centered.T)
        eigenvalues, eigenvectors = np.linalg.eigh(cov)
        idx = eigenvalues.argsort()[::-1]
        top2 = eigenvectors[:, idx[:2]]
        projected = arr_centered @ top2
        pmin = projected.min(axis=0)
        pmax = projected.max(axis=0)
        prange = pmax - pmin
        prange[prange == 0] = 1
        normalized = (projected - pmin) / prange
        points = []
        for i in range(n):
            points.append({
                "claim_id": self.claims[i].get("claim_id", ""),
                "claim_type": self.claims[i].get("claim_type", ""),
                "description": (self.claims[i].get("description", "") or "")[:80],
                "x": float(normalized[i, 0]),
                "y": float(normalized[i, 1]),
            })
        return points
