"""The four agents: planner, researcher, verifier, writer.

Each agent tries the LLM first (when a key is configured) and falls back
to a deterministic rule-based implementation, so the graph runs and can
be evaluated with no key at all.
"""
import re

from .llm import call_llm
from .retrieval import detect_lang, load_docs, search, tokenize
from .state import ResearchState


# ---------------------------------------------------------------- planner
def _plan_fallback(question: str) -> list[str]:
    """Split a question into sub-questions without an LLM (Arabic/English)."""
    q = question.strip()
    if detect_lang(q) == "en":
        m = re.search(r"difference between\s+(.+?)\s+and\s+(.+?)"
                      r"(?:,?\s+and\s+when\b|\s*\?|$)", q, flags=re.IGNORECASE)
        if m:
            a = m.group(1).strip().rstrip(",?")
            b = m.group(2).strip().rstrip(",?")
            plan = [f"What is {a}?", f"What is {b}?",
                    f"What are the similarities and differences between {a} and {b}?"]
            if re.search(r"\bwhen\b", q, flags=re.IGNORECASE):
                plan.append(f"When should I use {a} and when should I use {b}?")
            return plan
        m = re.search(r"what (is|are)\s+(?:the\s+)?(.+?)"
                      r"(?:\s+and\s+what|\s*\?|$)", q, flags=re.IGNORECASE)
        if m:
            verb, topic = m.group(1).lower(), m.group(2).strip().rstrip(",?")
            return [f"What {verb} {topic}?",
                    f"What are the main uses of {topic}?",
                    f"What are the limits and challenges of {topic}?"]
        return [q, "What are the details and examples?",
                "What is the conclusion and applications?"]
    # "ما الفرق بين X و Y ...؟" — note the Arabic "و" attaches to the next
    # word, so separators are \s*و\s*, not \s+و\s+.
    m = re.search(r"الفرق بين\s+(.+?)\s*و\s*(.+?)(?:\s*ومتى|\s*[؟?]|$)", q)
    if m:
        a, b = m.group(1).strip(), m.group(2).strip()
        plan = [f"ما هو {a}؟", f"ما هو {b}؟",
                f"ما أوجه التشابه والاختلاف بين {a} و {b}؟"]
        if "متى" in q:
            plan.append(f"متى أستخدم {a} ومتى أستخدم {b}؟")
        return plan
    m = re.search(r"ما (?:هي|هو)\s+(.+?)(?:\s*وما|\s*[؟?]|$)", q)
    if m:
        topic = m.group(1).strip()
        return [f"ما هو {topic}؟",
                f"ما أهم استخدامات {topic}؟",
                f"ما حدود وتحديات {topic}؟"]
    return [q, "ما التفاصيل والأمثلة؟", "ما الخلاصة والتطبيقات؟"]


def planner(state: ResearchState) -> ResearchState:
    question = state["question"]
    reply = None
    try:
        reply = call_llm(
            "قسّم سؤال البحث التالي إلى 3 أسئلة فرعية دقيقة، سؤال في كل سطر:\n"
            f"{question}")
    except RuntimeError:
        reply = None
    if reply:
        plan = [ln.strip("- ").strip() for ln in reply.splitlines() if ln.strip()]
        plan = [p for p in plan if len(p) > 3][:4]
    else:
        plan = _plan_fallback(question)
    trace = state.get("trace", []) + [f"planner: {len(plan)} أسئلة فرعية"]
    return {**state, "plan": plan, "trace": trace}


# ------------------------------------------------------------- researcher
def researcher(state: ResearchState) -> ResearchState:
    plan = state.get("plan", [state["question"]])
    findings = []
    for sub_q in plan:
        findings.extend(search(sub_q, top_k=2))
    # De-duplicate by snippet text: similar sub-questions retrieve the same
    # evidence, and the report should not repeat it.
    seen, unique = set(), []
    for f in findings:
        if f["snippet"] not in seen:
            seen.add(f["snippet"])
            unique.append(f)
    # One claim per finding: the grounded snippet sentence, cited.
    claims = [{"text": f["snippet"], "citations": [f["doc_id"]]} for f in unique]
    trace = state.get("trace", []) + [
        f"researcher: {len(unique)} نتائج من "
        f"{len({f['doc_id'] for f in unique})} مستندات"]
    return {**state, "findings": unique, "claims": claims, "trace": trace}


# -------------------------------------------------------------- verifier
def verify_claim(claim: dict, docs: list[dict]) -> tuple[bool, str]:
    """A claim is supported when >=60% of its key terms appear in a cited doc."""
    by_id = {d["id"]: d["text"] for d in docs}
    terms = tokenize(claim["text"])
    if not terms:
        return False, "no key terms"
    for doc_id in claim["citations"]:
        doc_tokens = tokenize(by_id.get(doc_id, ""))
        matched = terms & doc_tokens
        ratio = len(matched) / len(terms)
        if len(matched) >= 2 and ratio >= 0.6:
            return True, f"{doc_id}: {len(matched)}/{len(terms)} key terms"
    return False, "cited source covers <60% of key terms"


def verifier(state: ResearchState) -> ResearchState:
    docs = load_docs()
    supported, unsupported = [], []
    details = []
    for claim in state.get("claims", []):
        ok, why = verify_claim(claim, docs)
        (supported if ok else unsupported).append(claim)
        details.append({"claim": claim["text"],
                        "citations": claim["citations"],
                        "supported": ok, "why": why})
    verification = {"supported": len(supported), "unsupported": len(unsupported),
                    "details": details}
    trace = state.get("trace", []) + [
        f"verifier: {len(supported)} مدعومة / {len(unsupported)} غير مدعومة"]
    return {**state, "claims": supported, "verification": verification,
            "trace": trace, "_unsupported": unsupported}


# ---------------------------------------------------------------- writer
_STRINGS = {
    "en": {"report": "Research report", "plan": "Research plan",
           "findings": "Findings", "conclusion": "Conclusion",
           "sources": "Sources",
           "relied": "This report is based on {n} verified claims from "
                     "{s} sources, and every citation was checked before "
                     "publishing.",
           "no_evidence": "Not enough verified evidence was found to "
                          "answer the question."},
    "ar": {"report": "تقرير بحثي", "plan": "خطة البحث",
           "findings": "النتائج", "conclusion": "الخلاصة",
           "sources": "المصادر",
           "relied": "اعتمد التقرير على {n} ادعاءات موثقة من {s} مصادر، "
                     "وتم التحقق من كل استشهاد قبل النشر.",
           "no_evidence": "لم يتم العثور على أدلة كافية موثقة للإجابة "
                          "عن السؤال."},
}


def writer(state: ResearchState) -> ResearchState:
    t = _STRINGS[detect_lang(state["question"])]
    docs = {d["id"]: d["title"] for d in load_docs()}
    lines = [f"# {t['report']}: {state['question']}", "", f"## {t['plan']}"]
    for sub_q in state.get("plan", []):
        lines.append(f"- {sub_q}")
    lines.append("")
    lines.append(f"## {t['findings']}")
    last_sub_q = None
    for f in state.get("findings", []):
        if not any(c["text"] == f["snippet"] for c in state.get("claims", [])):
            continue  # dropped by the verifier — never published
        if f["sub_question"] != last_sub_q:
            lines.append(f"### {f['sub_question']}")
            last_sub_q = f["sub_question"]
        lines.append(f"- {f['snippet']} [{f['doc_id']}]")
        lines.append("")
    lines.append(f"## {t['conclusion']}")
    claims = state.get("claims", [])
    if claims:
        lines.append(t["relied"].format(
            n=len(claims),
            s=len({c for cl in claims for c in cl["citations"]})))
    else:
        lines.append(t["no_evidence"])
    lines.append("")
    lines.append(f"## {t['sources']}")
    used = sorted({c for cl in claims for c in cl["citations"]})
    for doc_id in used:
        lines.append(f"- [{doc_id}] {docs.get(doc_id, doc_id)}")
    trace = state.get("trace", []) + ["writer: التقرير جاهز"]
    return {**state, "report": "\n".join(lines), "trace": trace}
