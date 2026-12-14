"""The research agent graph (LangGraph StateGraph).

Flow: planner -> researcher -> verifier -> writer, with one retry:
if the verifier rejects claims and we have not retried yet, the
researcher runs again (re-retrieving for the rejected claims) and the
verifier re-checks; anything still unsupported is dropped, never published.
"""
from langgraph.graph import END, START, StateGraph

from .agents import planner, researcher, verifier, writer
from .state import ResearchState


def _needs_retry(state: ResearchState) -> str:
    verification = state.get("verification", {})
    if verification.get("unsupported", 0) > 0 and state.get("retries", 0) < 1:
        return "retry"
    return "write"


def _retry_research(state: ResearchState) -> ResearchState:
    # Re-run retrieval using the rejected claims as queries, then re-verify.
    from .retrieval import search
    from .agents import verify_claim
    from .retrieval import load_docs

    docs = load_docs()
    new_findings = list(state.get("findings", []))
    new_claims = list(state.get("claims", []))
    for claim in state.get("_unsupported", []):
        for f in search(claim["text"][:120], top_k=1):
            if f["snippet"] not in {c["text"] for c in new_claims}:
                new_findings.append(f)
                candidate = {"text": f["snippet"], "citations": [f["doc_id"]]}
                ok, _ = verify_claim(candidate, docs)
                if ok:
                    new_claims.append(candidate)
    trace = state.get("trace", []) + [
        f"researcher (retry): أعيد الاسترجاع، الادعاءات الآن {len(new_claims)}"]
    return {**state, "findings": new_findings, "claims": new_claims,
            "retries": state.get("retries", 0) + 1, "trace": trace}


def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("verifier", verifier)
    graph.add_node("retry_research", _retry_research)
    graph.add_node("writer", writer)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "verifier")
    graph.add_conditional_edges("verifier", _needs_retry,
                                {"retry": "retry_research", "write": "writer"})
    graph.add_edge("retry_research", "verifier")
    graph.add_edge("writer", END)
    return graph.compile()


def run_research(question: str) -> ResearchState:
    app = build_graph()
    return app.invoke({"question": question, "retries": 0, "trace": []})


if __name__ == "__main__":
    import sys
    question = " ".join(sys.argv[1:]) or "ما الفرق بين RAG والـ fine-tuning ومتى أستخدم كل واحد؟"
    result = run_research(question)
    print("\n".join(result.get("trace", [])))
    print()
    print(result.get("report", ""))
