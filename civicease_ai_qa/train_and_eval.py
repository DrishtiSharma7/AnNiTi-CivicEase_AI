"""Index official schemes into DB + Elasticsearch (if configured) and run AI/QA evaluations + regression."""
import subprocess
import sys
from pathlib import Path

import qa_config  # noqa: F401 - adds civicease_backend to sys.path
from app import doc_knowledge, qa_store, retrieval
from app.db import Base, SessionLocal, engine
from app.models import Scheme
from app.seed import SCHEMES, TRAINED_QA_PAIRS, build_scholarship_qa_entries


def seed_and_index():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        retrieval.ensure_pgvector(db)
        for s in SCHEMES:
            existing = db.get(Scheme, s["id"])
            if not existing:
                existing = Scheme(**s)
                db.add(existing)
            else:
                existing.name = s["name"]
                existing.benefit = s["benefit"]
                existing.source_url = s["source_url"]
                existing.criteria = s["criteria"]
            retrieval.index_scheme(db, existing)
        all_qa = TRAINED_QA_PAIRS + doc_knowledge.build_trained_qa_entries() + build_scholarship_qa_entries()
        for qa in all_qa:
            qa_store.save_trained_qa(db, qa["prompt"], qa["solution"], qa["scheme_ids"], qa["language"], source="trained")
        db.commit()
        count = db.query(Scheme).count()
        qa_count = len(all_qa)
    print(f"Seeded and indexed {count} official schemes and {qa_count} trained Q&A pairs.")


def run_evals():
    root = Path(__file__).resolve().parent
    py = sys.executable
    for cmd in (
        [py, str(root / "prompts" / "registry.py"), "check"],
        [py, str(root / "tests" / "run_all.py")],
        [py, str(root / "run_eligibility_eval.py")],
        [py, str(root / "run_language_eval.py")],
        [py, str(root / "run_regression.py")],
    ):
        print("Running:", " ".join(cmd))
        res = subprocess.run(cmd, check=False)
        if res.returncode != 0:
            sys.exit(res.returncode)


if __name__ == "__main__":
    seed_and_index()
    run_evals()
