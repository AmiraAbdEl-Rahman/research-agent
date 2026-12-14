<div align="center">
🔬 Research Agent — وكيل بحثي ذكي
A multi-agent research assistant built with LangGraph that verifies every claim against its citation before publishing it.
مساعد بحثي متعدد الوكلاء بيخطط، ويدوّر، ويتحقق من كل معلومة قبل ما ينشرها.
!Python
!LangGraph
!FastAPI
!License
</div>

📖 About the Project — نبذة عن المشروع
Most AI research tools generate fluent answers — but fluency is not truth. Research Agent was built to fix exactly that: it is a multi-agent system where no claim reaches the final report unless a dedicated verifier agent has checked it against the source it cites. Unsupported claims are sent back for one retry, and anything still unsupported is dropped, never published.
أغلب أدوات البحث بالذكاء الاصطناعي بتكتب إجابات سلسة، بس السلاسة مش معناها الصدق. المشروع ده اتبنى عشان يحل المشكلة دي: نظام متعدد الوكلاء، مفيش معلومة بتوصل للتقرير النهائي غير لما وكيل تحقق مخصص يراجعها ضد مصدرها. المعلومة غير المدعومة بترجع لمحاولة تانية، ولو فضلت غير مدعومة بتتشال خالص ومبتتنشرش.
💡 The core idea: generation is easy, verification is the product.
الفكرة الأساسية: التوليد سهل، التحقق هو المنتج الحقيقي.

🤖 The Four Agents — الوكلاء الأربعة
question → planner → researcher → verifier → writer → report
                          ↑___________|  (one retry if claims are rejected)
Agent
Role
الدور
🧭 Planner
Splits the question into 2–4 focused sub-questions
بيقسم السؤال لأسئلة فرعية مركزة
🔎 Researcher
Retrieves the top documents per sub-question and turns each finding into a cited claim
بيدوّر على المستندات وبيحوّل كل نتيجة لمعلومة موثقة بمصدر
✅ Verifier
Checks every claim against its cited document (key-term coverage ≥ 60%) and rejects unsupported ones
بيتحقق من كل معلومة ضد مصدرها ويرفض غير المدعوم
✍️ Writer
Composes the final Markdown report from supported claims only, with a sources list
بيكتب التقرير النهائي من المعلومات الموثقة بس

✨ Key Features — أهم المميزات
🛡️ Claim-level verification — every statement is checked against its citation before publishing
🔁 Self-correcting loop — rejected claims trigger one re-retrieval retry automatically
🌐 Bilingual corpus — ask in Arabic or English; retrieval matches the question's language (5 Arabic + 5 English docs)
🖥️ Zero-install browser UI — open research-agent-ui.html and watch each agent work step by step
⚡ FastAPI backend — the same pipeline served over HTTP with a professional web interface
🧪 Built-in evaluation — python -m app.eval runs 17 checks on the full pipeline
🔌 LLM-ready — works with any OpenAI-compatible endpoint; runs without a key using deterministic fallbacks

🚀 Quick Start — البداية السريعة
Option 1: Browser only (no install)
Just open research-agent-ui.html in any browser — double-click it, that's it. No server, no pip, no API key.
Option 2: Python + FastAPI
git clone https://github.com/AmiraAbdEl-Rahman/research-agent.git
cd research-agent
pip install -r requirements.txt
python -m app.api
Then open http://127.0.0.1:8000 in your browser.
Option 3: Command line
python -m app.graph "What is RAG and why does it reduce hallucination?"
python -m app.eval        # run the evaluation suite (17/17)
Optional: plug in a real LLM
cp .env.example .env      # then add your LLM_API_KEY
Without a key, every agent uses its deterministic fallback and the graph + eval still run.

🗂️ Project Layout — هيكل المشروع
research-agent/
├── app/
│   ├── state.py       # ResearchState (question, plan, findings, claims, ...)
│   ├── llm.py         # LLM access (OpenAI-compatible, stdlib only)
│   ├── retrieval.py   # keyword search over the bilingual corpus
│   ├── agents.py      # planner / researcher / verifier / writer
│   ├── graph.py       # LangGraph StateGraph + retry loop
│   ├── eval.py        # evaluation suite
│   ├── api.py         # FastAPI server + web UI
│   └── ui.html        # interface served by api.py
├── data/
│   └── sample_docs.md # 10 docs: 5 Arabic + 5 English
├── research-agent-ui.html  # standalone browser UI
├── requirements.txt
└── .env.example

🛠️ Tech Stack — التقنيات المستخدمة
Layer
Technology
Agent orchestration
LangGraph (StateGraph)
Language
Python 3.10+
API
FastAPI + Uvicorn
Retrieval
Keyword search over a bilingual corpus (embeddings planned)
LLM
Any OpenAI-compatible endpoint (optional)
Frontend
Vanilla HTML/CSS/JS

🗺️ Roadmap — الخطوات الجاية
Swap keyword retrieval for embeddings + a vector database
Real LLM generation with structured outputs
Web search as an additional evidence source
Deployment with a public demo link

👩‍💻 Author — صاحبة المشروع
Eng. Amira Abd El-Rahman — AI & Machine Learning Engineer, Alexandria, Egypt
[!GitHub](https://github.com/AmiraAbdEl-Rahman)

<div align="center">
Built to prove one point: an AI system you can trust is one that checks its own work. 🔬
</div>
