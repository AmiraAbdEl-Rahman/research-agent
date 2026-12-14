# Research Agent — وكيل بحثي بـ LangGraph

A multi-agent research assistant: it plans a research question, retrieves
evidence, **verifies every claim against its citation**, and writes a
sourced report. One retry loop: if the verifier rejects claims, the
researcher re-retrieves; anything still unsupported is dropped, never
published.

## The four agents

```
question → planner → researcher → verifier → writer → report
                          ↑___________| (one retry if claims rejected)
```

| Agent | Job |
|---|---|
| **planner** | Splits the question into 2–4 sub-questions. |
| **researcher** | Retrieves the top docs per sub-question; turns each finding into a cited claim. |
| **verifier** | Checks every claim against its cited doc (key-term coverage ≥ 60%). Rejects unsupported claims. |
| **writer** | Composes the markdown report from supported claims only, with a sources list. |

## Project layout

```
research-agent-starter/
├── app/
│   ├── state.py       # ResearchState (question, plan, findings, claims, ...)
│   ├── llm.py         # LLM access (OpenAI-compatible endpoint, stdlib only)
│   ├── retrieval.py   # keyword search over data/sample_docs.md (bilingual)
│   ├── agents.py      # planner / researcher / verifier / writer
│   ├── graph.py       # LangGraph StateGraph + retry loop + run_research()
│   ├── eval.py        # evaluation: python3 -m app.eval
│   ├── api.py         # FastAPI server: UI at / + POST /research
│   └── ui.html        # web UI served by api.py
├── data/
│   └── sample_docs.md # 10 docs: 5 Arabic + 5 English (RL, RAG, fine-tuning, vector DBs, AI in education)
├── research-agent-ui.html # browser UI — just open it, no install needed
├── requirements.txt
└── .env.example
```

## Browser UI (no install)

Open `research-agent-ui.html` in any browser — double-click it, that's it.
English UI, bilingual corpus: ask in English and it searches the English
docs, ask in Arabic and it searches the Arabic docs. It runs the same
planner → researcher → verifier → writer pipeline (with the retry loop)
in JavaScript, shows each agent's output step by step, and can copy the
final report as Markdown. No server, no pip, no LLM key. The Python
version above is where you plug in a real LLM (Session 2) and embeddings
(Session 3).

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

No LLM key is needed to run: every agent has a deterministic fallback,
so the graph and the eval work out of the box.

```bash
python3 -m app.eval          # evaluation (17 checks)
python3 -m app.graph "ما الفرق بين RAG والـ fine-tuning ومتى أستخدم كل واحد؟"
python3 -m app.api           # web UI + API -> open http://127.0.0.1:8000
```

`python3 -m app.api` starts the server and prints the link. Open
**http://127.0.0.1:8000** in your browser for the web UI (English
interface, ask in English or Arabic — the corpus is bilingual), or call
`POST /research {"question": "..."}` directly. Interactive API docs are
at http://127.0.0.1:8000/docs. Press Ctrl+C to stop the server.

## 3-session plan (fits 4–6 hours a day)

**Session 1 — Run it and read it.**
Run the eval, read `app/agents.py` and `app/graph.py`, then try your own
research question on the sample docs. Replace `data/sample_docs.md` with
your own notes.

**Session 2 — Plug in a real LLM.**
Copy `.env.example` to `.env`, set `LLM_API_KEY` (OpenAI, Groq, or any
OpenAI-compatible endpoint via `LLM_BASE_URL`), and watch the planner
write real sub-questions. Compare the reports with and without the key.

**Session 3 — Make retrieval real.**
Swap `app/retrieval.py` for embeddings + a vector DB (Qdrant/FAISS),
add a small UI, and deploy the API. Then write the LinkedIn post.

## Honest caveats

- The generator is rule-based until you add a key (Session 2).
- Retrieval is keyword overlap, not embeddings (Session 3 fixes this).
- The verifier checks key-term coverage, not deep semantics — it catches
  wrong citations and hallucinations of the "cited doc says nothing like
  this" kind, not subtle misreadings.
- The eval is a smoke-level check (3 questions + 2 verifier unit tests),
  not a benchmark. Build a real eval set with 20+ questions before
  claiming numbers anywhere.

## Next steps

- Real eval set: 20+ questions with expected cited docs, scored automatically.
- Embeddings + Qdrant retrieval, with recall@k measured.
- Streaming the agent trace to the UI so users watch it plan → retrieve → verify.
