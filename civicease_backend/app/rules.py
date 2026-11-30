"""Rule-pack pipeline helpers (pure): validate drafts, a deterministic mock extractor, official-URL check.
Pipeline: ingest official source -> extract rules (Gemini) -> human reviewer approves -> publish with citation."""
import re
from typing import Optional
from urllib.parse import urlparse

ALLOWED_FIELDS = {"age": "num", "annual_income": "num", "category": "str", "occupation": "str", "state": "str",
                  "gender": "str", "land_holding_hectares": "num", "is_student": "bool"}
OPS = {"<=", "<", ">=", ">", "==", "!=", "in"}
DOC_TYPES = {"aadhaar", "income_certificate", "land_record", "caste_certificate", "marksheet", "ration_card"}
OFFICIAL_SUFFIXES = ("gov.in", "nic.in", "aicte-india.org", "ugc.ac.in", "highereduhry.ac.in", "wbmdfcscholarship.in")


def is_official_url(url: str, extra_suffixes: tuple = ()) -> bool:
    p = urlparse(url)
    host = (p.hostname or "").lower()
    return p.scheme == "https" and any(host == s or host.endswith("." + s) for s in OFFICIAL_SUFFIXES + tuple(extra_suffixes))


def validate_draft(d: dict) -> list:
    errs = []
    if not str(d.get("name", "")).strip():
        errs.append("name is required")
    crit = d.get("criteria")
    if not isinstance(crit, list) or not crit:
        errs.append("at least one criterion is required")
        crit = []
    seen = set()
    for c in crit:
        if not isinstance(c, dict) or {"id", "label", "field", "op", "value"} - set(c):
            errs.append("criterion needs id, label, field, op, value")
            continue
        if c["id"] in seen:
            errs.append(f"duplicate criterion id {c['id']}")
        seen.add(c["id"])
        kind = ALLOWED_FIELDS.get(c["field"])
        if kind is None:
            errs.append(f"field '{c['field']}' is not allowed")
        elif c["op"] not in OPS:
            errs.append(f"operator '{c['op']}' is not allowed")
        elif c["op"] == "in":
            if not isinstance(c["value"], list) or not all(isinstance(v, str) for v in c["value"]):
                errs.append("'in' needs a list of strings")
        elif kind == "num" and (isinstance(c["value"], bool) or not isinstance(c["value"], (int, float))):
            errs.append(f"{c['field']} needs a numeric value")
        elif kind == "bool" and not isinstance(c["value"], bool):
            errs.append(f"{c['field']} needs true/false")
        elif kind == "str" and not isinstance(c["value"], str):
            errs.append(f"{c['field']} needs a string")
    bad_docs = [x for x in d.get("required_documents", []) if x not in DOC_TYPES]
    if bad_docs:
        errs.append(f"unknown document types: {', '.join(bad_docs)}")
    return errs


def _money(num: str, unit: Optional[str]) -> int:
    n = float(num.replace(",", ""))
    if unit and unit.lower() in ("lakh", "lakhs", "lac"):
        n *= 100000
    return int(n)


def mock_extract(text: str) -> dict:
    """Heuristic extractor used when USE_MOCK_LLM=true. Live mode asks Gemini for the same JSON shape."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    low = text.lower()
    criteria, docs = [], ["aadhaar"]
    m = re.search(r"(\d{2})\s*(?:years|yrs)?\s*(?:of age\s*)?(?:or above|and above|or more|\+)", low)
    if m:
        criteria.append({"id": "age", "label": f"Age {m.group(1)} or above", "field": "age", "op": ">=", "value": int(m.group(1))})
    m = re.search(r"income[^.\n]{0,60}?(?:not exceed(?:ing)?|up to|below|less than|under|does not exceed)\D{0,15}?([\d,]+(?:\.\d+)?)\s*(lakhs?|lac)?", low)
    if m:
        v = _money(m.group(1), m.group(2))
        criteria.append({"id": "income", "label": f"Annual income up to Rs {v:,}", "field": "annual_income", "op": "<=", "value": v})
        docs.append("income_certificate")
    if "farmer" in low:
        criteria.append({"id": "occupation", "label": "Occupation is farmer", "field": "occupation", "op": "==", "value": "FARMER"})
        docs.append("land_record")
    if "student" in low:
        criteria.append({"id": "student", "label": "Currently a student", "field": "is_student", "op": "==", "value": True})
        docs.append("marksheet")
    cats = [c for c in ("SC", "ST", "OBC") if re.search(rf"\b{c}\b", text)]
    if cats:
        criteria.append({"id": "category", "label": "Category: " + "/".join(cats), "field": "category", "op": "in", "value": cats})
        docs.append("caste_certificate")
    if re.search(r"\bwom[ae]n\b|\bfemale\b", low):
        criteria.append({"id": "gender", "label": "Woman applicant", "field": "gender", "op": "==", "value": "FEMALE"})
    benefit = next((ln for ln in lines[1:] if re.search(r"benefit|assistance|pension|scholarship|support", ln, re.I)), (lines[1] if len(lines) > 1 else (lines[0] if lines else "")))
    return {"name": lines[0][:200] if lines else "", "benefit": benefit[:300], "state": "ALL", "deadline": None,
            "required_documents": list(dict.fromkeys(docs)), "criteria": criteria}


_DOC_MAP = {
    "aadhaar": "aadhaar",
    "income": "income_certificate",
    "caste": "caste_certificate",
    "land": "land_record",
    "marksheet": "marksheet",
    "education": "marksheet",
    "ration": "ration_card",
}


def normalize_extracted_rulepack(raw: dict) -> dict:
    """Normalize either the legacy rule-pack JSON or the strict deterministic schema into backend format."""
    if not isinstance(raw, dict):
        return {}
    if "criteria" in raw and "name" in raw:
        return raw

    name = raw.get("scheme_name") or raw.get("name") or ""
    benefit = raw.get("plain_language_summary") or raw.get("benefit") or ""
    state = raw.get("ministry_or_state") or raw.get("state") or "ALL"
    if isinstance(state, str) and state.lower().startswith("central"):
        state = "ALL"
    deadline = raw.get("application_deadline") or raw.get("deadline")
    if deadline in ("UNKNOWN", "", None):
        deadline = None

    er = raw.get("eligibility_rules") or {}
    criteria = []
    if isinstance(er, dict):
        if isinstance(er.get("min_age"), (int, float)):
            criteria.append({"id": "min_age", "label": f"Age {int(er['min_age'])} or above", "field": "age", "op": ">=", "value": int(er["min_age"])})
        if isinstance(er.get("max_age"), (int, float)):
            criteria.append({"id": "max_age", "label": f"Age {int(er['max_age'])} or below", "field": "age", "op": "<=", "value": int(er["max_age"])})
        if isinstance(er.get("max_annual_family_income_inr"), (int, float)):
            inc = int(er["max_annual_family_income_inr"])
            criteria.append({"id": "income", "label": f"Annual income up to Rs {inc:,}", "field": "annual_income", "op": "<=", "value": inc})
        cats = er.get("eligible_categories")
        if isinstance(cats, list) and cats:
            norm_cats = [str(c).upper() for c in cats if str(c).upper() != "UNKNOWN"]
            if norm_cats:
                criteria.append({"id": "category", "label": "Category: " + "/".join(norm_cats), "field": "category", "op": "in", "value": norm_cats})
        gender = er.get("gender")
        if isinstance(gender, str) and gender.upper() in ("FEMALE", "MALE", "OTHER"):
            criteria.append({"id": "gender", "label": f"Gender: {gender.upper()}", "field": "gender", "op": "==", "value": gender.upper()})
        if er.get("education_level") not in (None, "", "UNKNOWN"):
            criteria.append({"id": "student", "label": f"Education: {er['education_level']}", "field": "is_student", "op": "==", "value": True})

    docs = []
    for item in raw.get("required_documents") or []:
        if isinstance(item, str) and item in DOC_TYPES:
            docs.append(item)
        elif isinstance(item, dict):
            dname = str(item.get("doc_name", "")).lower()
            for k, v in _DOC_MAP.items():
                if k in dname:
                    docs.append(v)
                    break

    return {
        "scheme_id": raw.get("scheme_id"),
        "name": str(name)[:200],
        "benefit": str(benefit)[:300],
        "state": str(state)[:40].upper(),
        "deadline": deadline,
        "source_url": raw.get("source_url"),
        "last_verified_date": raw.get("last_verified_date"),
        "required_documents": list(dict.fromkeys(docs)) or ["aadhaar"],
        "criteria": criteria,
        "raw_rulepack": raw,
    }
