"""FastAPI for the research agent — API + web UI in one server.

Run it and open the printed URL in your browser:

    python -m app.api
    -> http://127.0.0.1:8000

Endpoints:
    GET  /          the web UI (app/ui.html)
    POST /research  {"question": "..."} -> plan, findings, verification,
                    report, trace
    GET  /health    {"status": "ok"}
    GET  /docs      interactive API docs (FastAPI built-in)
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from .graph import run_research

UI_PATH = Path(__file__).resolve().parent / "ui.html"

app = FastAPI(title="Research Agent", version="0.2.0")


class ResearchRequest(BaseModel):
    question: str


@app.get("/", response_class=HTMLResponse)
def ui():
    return UI_PATH.read_text(encoding="utf-8")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/research")
def research(req: ResearchRequest):
    result = run_research(req.question)
    return {
        "question": req.question,
        "plan": result.get("plan", []),
        "findings": result.get("findings", []),
        "claims": result.get("claims", []),
        "verification": result.get("verification", {}),
        "report": result.get("report", ""),
        "trace": result.get("trace", []),
    }


if __name__ == "__main__":
    import uvicorn

    print("=" * 56, flush=True)
    print("  Research Agent is running!")
    print("  Open this link in your browser:")
    print()
    print("      http://127.0.0.1:8000")
    print()
    print("  Press Ctrl+C to stop.")
    print("=" * 56, flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8000)
