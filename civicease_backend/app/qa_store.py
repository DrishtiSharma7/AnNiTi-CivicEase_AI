"""Trained & cached Q&A store backed by the database (trained_qa table)."""
import re
from typing import Optional

from sqlalchemy import select

from app import embedding, llm
from app.models import TrainedQA


def normalize_prompt(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()[:300]


def lookup_trained_qa(db, prompt: str, language: str = "en") -> Optional[TrainedQA]:
    norm = normalize_prompt(prompt)
    if not norm:
        return None
    lang = "hi" if language.lower().startswith("hi") else "en"
    rows = db.execute(select(TrainedQA)).scalars().all()
    # 1. Exact normalized match in requested language
    for r in rows:
        if r.prompt_norm == norm and r.language == lang:
            return r
    # 2. High-similarity embedding / token-overlap match in requested language
    try:
        q_emb = llm.embed(norm)
    except llm.LLMUnavailable:
        q_emb = None
    q_toks = set(norm.split())
    best, best_score = None, 0.0
    for r in rows:
        if r.language != lang:
            continue
        score = 0.0
        if q_emb and r.embedding and len(q_emb) == len(r.embedding):
            score = embedding.cosine(q_emb, r.embedding)
        r_toks = set(r.prompt_norm.split())
        if q_toks and r_toks:
            jaccard = len(q_toks & r_toks) / len(q_toks | r_toks)
            score = max(score, jaccard)
        if score > best_score:
            best_score, best = score, r
    return best if best_score >= 0.72 else None


def save_trained_qa(db, prompt: str, solution: str, scheme_ids: list, language: str = "en", source: str = "learned") -> TrainedQA:
    norm = normalize_prompt(prompt)
    lang = "hi" if language.lower().startswith("hi") else "en"
    existing = db.execute(
        select(TrainedQA).where(TrainedQA.prompt_norm == norm, TrainedQA.language == lang)
    ).scalar_one_or_none()
    try:
        emb = llm.embed(norm)
    except llm.LLMUnavailable:
        emb = None
    if existing:
        existing.solution = solution
        existing.scheme_ids = scheme_ids
        existing.embedding = emb
        existing.source = source
        return existing
    row = TrainedQA(
        prompt=prompt.strip(),
        prompt_norm=norm,
        language=lang,
        solution=solution,
        scheme_ids=scheme_ids,
        embedding=emb,
        source=source,
    )
    db.add(row)
    return row
