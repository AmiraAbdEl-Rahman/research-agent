# LinkedIn post draft — publish only when the agent is finished and evaluated

I built a small research agent with LangGraph — not a chatbot that answers
from memory, but four agents working together:

- a planner that splits the question into sub-questions,
- a researcher that retrieves evidence,
- a verifier that checks every claim against its citation — and drops
  anything it cannot support,
- a writer that composes the report from verified claims only.

The part I care about most is the verifier. An agent that cannot say
"this claim is not supported" will happily invent sources. Mine re-tries
once, then drops the claim instead of publishing it.

Stack: Python, LangGraph, FastAPI. Retrieval is keyword-based for now;
embeddings + a vector DB are next, with a real eval set before I claim
any numbers.

What would you add first — better retrieval, or a UI that shows the
agent thinking?
