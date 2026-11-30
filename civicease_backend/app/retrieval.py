"""RAG store over scheme rules: embeddings (Gemini, or hashed offline), pgvector when available, else Python cosine.
Similarity finds candidate schemes; it is never presented as proof of eligibility."""
import re
from typing import Optional

from sqlalchemy import select, text

from app import embedding, llm
from app.config import get_settings
from app.models import Scheme


def scheme_text(s: Scheme) -> str:
    return f"{s.name}. {s.benefit}. {s.pack}. {s.state}. " + " ".join(c["label"] for c in (s.criteria or []))


def _pg(db) -> bool:
    return get_settings().use_pgvector and db.get_bind().dialect.name == "postgresql"


def ensure_pgvector(db) -> None:  # pragma: no cover - needs Postgres + pgvector
    if _pg(db):
        db.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        db.execute(text(f"ALTER TABLE schemes ADD COLUMN IF NOT EXISTS embedding_vec vector({get_settings().embed_dim})"))
        db.commit()


def _es_url() -> str:
    return get_settings().elasticsearch_url.rstrip("/")


def _es_index_doc(s: Scheme) -> None:
    base = _es_url()
    if not base:
        return
    try:
        import httpx
        idx = get_settings().elasticsearch_index
        doc = {
            "id": s.id,
            "name": s.name,
            "benefit": s.benefit,
            "pack": s.pack,
            "state": s.state,
            "source_url": s.source_url,
            "text": scheme_text(s),
            "embedding": s.embedding or [],
        }
        httpx.put(f"{base}/{idx}/_doc/{s.id}", json=doc, timeout=3.0)
    except Exception:
        pass  # graceful fallback when Elasticsearch is not running locally


def _es_search(db, query: str, k: int) -> list:
    base = _es_url()
    if not base:
        return []
    try:
        import httpx
        idx = get_settings().elasticsearch_index
        body = {
            "size": k,
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["name^3", "benefit^2", "pack^1.5", "text"],
                    "fuzziness": "AUTO",
                }
            },
        }
        r = httpx.post(f"{base}/{idx}/_search", json=body, timeout=3.0)
        r.raise_for_status()
        hits = r.json().get("hits", {}).get("hits", [])
        out = []
        for h in hits:
            s = db.get(Scheme, h.get("_id"))
            if s:
                out.append((s, float(h.get("_score") or 1.0)))
        return out
    except Exception:
        return []


def index_scheme(db, s: Scheme) -> None:
    try:
        s.embedding = llm.embed(scheme_text(s))
    except llm.LLMUnavailable:
        s.embedding = None
    if s.embedding and _pg(db):  # pragma: no cover
        db.execute(text("UPDATE schemes SET embedding_vec = CAST(:v AS vector) WHERE id = :id"),
                   {"v": "[" + ",".join(str(x) for x in s.embedding) + "]", "id": s.id})
    _es_index_doc(s)


_HINGLISH_MAP = {
    "vidhwa": "widow pension",
    "विधवा": "widow pension",
    "budhapa": "old age pension",
    "बुढ़ापा": "old age pension",
    "kisan": "farmer",
    "किसान": "farmer",
    "scholership": "scholarship",
    "chhatravritti": "scholarship",
    "छात्रवृत्ति": "scholarship",
    "awas": "housing",
    "ghar": "housing",
    "swasthya": "health cover",
    "bima": "health cover",
}


def _expand_query(query: str) -> str:
    extra = [v for k, v in _HINGLISH_MAP.items() if k in query.lower()]
    return f"{query} {' '.join(extra)}".strip() if extra else query


def _mentioned_states(db, query: str) -> set:
    q = query.lower()
    states = {s.state for s in db.execute(select(Scheme)).scalars() if s.state and s.state != "ALL"}
    return {st for st in states if st.lower() in q}


def _keyword(db, query: str, k: int, allowed_states: Optional[set] = None) -> list:
    toks = set(re.findall(r"\w+", _expand_query(query).lower()))
    scored = []
    for s in db.execute(select(Scheme)).scalars():
        if allowed_states and s.state not in allowed_states and s.state != "ALL":
            continue
        hay = set(re.findall(r"\w+", scheme_text(s).lower()))
        overlap = len(toks & hay) / (len(toks) or 1)
        if allowed_states and s.state in allowed_states:
            overlap += 0.25  # boost exact state match
        scored.append((overlap, s))
    return [(s, sc) for sc, s in sorted(scored, key=lambda x: -x[0])[:k] if sc > 0]


def search(db, query: str, k: int = 5) -> list:
    """Returns [(Scheme, score)] best first. Uses Elasticsearch when configured, else pgvector/hybrid."""
    expanded = _expand_query(query)
    allowed_states = _mentioned_states(db, query)
    es_hits = _es_search(db, expanded, k)
    if es_hits:
        if allowed_states:
            es_hits = [(s, sc) for s, sc in es_hits if s.state in allowed_states or s.state == "ALL"]
        if es_hits:
            return es_hits
    try:
        q = llm.embed(expanded)
    except llm.LLMUnavailable:
        return _keyword(db, query, k, allowed_states)
    if _pg(db):  # pragma: no cover
        vec = "[" + ",".join(str(x) for x in q) + "]"
        rows = db.execute(text("SELECT id, 1 - (embedding_vec <=> CAST(:v AS vector)) AS score FROM schemes "
                               "WHERE embedding_vec IS NOT NULL ORDER BY embedding_vec <=> CAST(:v AS vector) LIMIT :k"),
                          {"v": vec, "k": k}).all()
        return [(db.get(Scheme, r.id), float(r.score)) for r in rows]
    toks = set(re.findall(r"\w+", expanded.lower()))
    out = []
    for s in db.execute(select(Scheme)).scalars():
        if allowed_states and s.state not in allowed_states and s.state != "ALL":
            continue
        cos = embedding.cosine(q, s.embedding) if (s.embedding and len(s.embedding) == len(q)) else 0.0
        hay = set(re.findall(r"\w+", scheme_text(s).lower()))
        kw = len(toks & hay) / (len(toks) or 1)
        state_boost = 0.25 if (allowed_states and s.state in allowed_states) else 0.0
        sc = (0.35 * cos) + (0.65 * kw) + state_boost
        if sc > 0:
            out.append((s, sc))
    out = sorted(out, key=lambda x: -x[1])[:k]
    return out or _keyword(db, query, k, allowed_states)
