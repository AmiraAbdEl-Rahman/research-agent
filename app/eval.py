"""Evaluation for the research agent — run: python3 -m app.eval

Checks (no LLM key needed; the deterministic fallbacks run):
1. End-to-end: 3 research questions -> report has citations, every
   published claim is verifier-supported, plan has 2-4 sub-questions,
   and the trace shows all four agents ran.
2. Verifier unit test: a claim citing the WRONG doc must be flagged
   unsupported (the verifier must catch it, not rubber-stamp it).
"""
from .agents import verify_claim
from .graph import run_research
from .retrieval import load_docs

QUESTIONS = [
    "ما الفرق بين RAG والـ fine-tuning ومتى أستخدم كل واحد؟",
    "ما هي الـ vector databases وما علاقتها بالـ RAG؟",
    "كيف يُستخدم الذكاء الاصطناعي في التعليم؟",
]

CHECKS = []


def check(name: str, ok: bool, detail: str = ""):
    CHECKS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))


def main():
    docs = load_docs()
    for q in QUESTIONS:
        result = run_research(q)
        report = result.get("report", "")
        claims = result.get("claims", [])
        verification = result.get("verification", {})
        trace = " | ".join(result.get("trace", []))
        check(f"report non-empty [{q[:30]}...]", len(report) > 200,
              f"{len(report)} chars")
        check(f"citations present [{q[:30]}...]",
              "[DOC-" in report, f"{len(claims)} claims")
        check(f"all published claims supported [{q[:30]}...]",
              verification.get("unsupported", 1) == 0
              and len(claims) == verification.get("supported", -1),
              f"{verification.get('supported')} supported / "
              f"{verification.get('unsupported')} unsupported")
        check(f"plan has 2-4 sub-questions [{q[:30]}...]",
              2 <= len(result.get("plan", [])) <= 4,
              f"{len(result.get('plan', []))} sub-questions")
        check(f"all four agents ran [{q[:30]}...]",
              all(k in trace for k in ("planner", "researcher", "verifier", "writer")))

    # Verifier unit test: wrong citation must be caught.
    bad_claim = {
        "text": "التعلم المعزز يعتمد على قواعد بيانات متجهية لتخزين الـ embeddings",
        "citations": ["DOC-4"],
    }
    ok, why = verify_claim(bad_claim, docs)
    check("verifier flags wrong-citation claim", not ok, why)

    good_claim = {
        "text": "قواعد البيانات المتجهية تخزن تمثيلات رقمية للنصوص تسمى التضمينات",
        "citations": ["DOC-4"],
    }
    ok, why = verify_claim(good_claim, docs)
    check("verifier accepts correctly cited claim", ok, why)

    passed = sum(1 for _, ok in CHECKS if ok)
    print(f"\n{passed}/{len(CHECKS)} checks passed.")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
