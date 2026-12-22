QuickCart Support Copilot

A test-driven Retrieval-Augmented Generation (RAG) customer support API for a fictional quick-commerce grocery platform. It retrieves relevant policy sections, generates contextual answers using an LLM, returns source citations, and flags questions for human support when there is insufficient information.

Built as an independent learning and portfolio project by ARUNPRASAD, a QA engineer with 5+ years of software testing experience in quick-commerce. The project demonstrates applied AI engineering, API testing, RAG fundamentals and continuous integration. It is not a production deployment or an employer-owned application.
Project highlights
- FastAPI service with three endpoints: /health, /chat and /ask.
- Five Markdown policy documents, split into 20 section-based chunks.
- OpenAI embeddings and persistent ChromaDB semantic search using cosine distance.
- Context-grounded answer generation with document and section-level citations.
- Retrieval-distance threshold and human-escalation fallback for unsupported questions.
- Pydantic request and response models, JSON reply parsing and API error handling.
- 47 automated tests across eight test modules, with mocked external AI calls.
- GitHub Actions CI, Ruff linting and a Ruff pre-commit configuration.
Architecture
```mermaid
flowchart TD
    A[Markdown policies] --> B[Heading-based chunking]
    B --> C[OpenAI embeddings]
    C --> D[(ChromaDB)]
    E[Customer question] --> F[POST /ask]
    F --> G[Embed question]
    G --> H[Retrieve top 3 sections]
    D --> H
    H --> I{Relevant results?}
    I -->|No hits or distance > 0.6| J[Abstain and flag human support]
    I -->|Within threshold| K[Build labelled policy context]
    K --> L[GPT-4o-mini]
    L --> M[JSON answer and citations]
    J --> N[AskResponse]
    M --> N
```
Ingestion and retrieval
1. Read the Markdown files from data/policies/.
2. Split documents using their second-level headings (##), preserving the section name and source filename. A fixed-size character chunking utility with overlap is also implemented and tested, but is not the default ingestion method.
3. Generate embeddings with text-embedding-3-small and upsert them to the persistent ChromaDB collection quickcart_policies.
4. Use stable chunk IDs in the form source::section, so repeating ingestion for unchanged documents updates existing entries instead of duplicating them.
5. Embed each question and retrieve the three closest chunks by cosine distance.
6. If no chunks are returned or the closest distance exceeds 0.6, return a fallback without calling the answer-generation model.
7. Otherwise, pass labelled policy context to GPT-4o-mini with instructions to answer from that context and cite the sections used.
Technology stack
Component	Technology
Language	Python 3.14
API	FastAPI, Uvicorn
Data validation	Pydantic
LLM	OpenAI GPT-4o-mini, JSON mode
Embeddings	OpenAI text-embedding-3-small
Vector database	ChromaDB (local persistent storage)
Retrieval	Cosine distance, top-k semantic search
Testing	pytest, FastAPI TestClient, monkeypatch, temporary test databases
Code quality	Ruff, pre-commit configuration
CI	GitHub Actions
Configuration	python-dotenv
API endpoints
Method	Endpoint	Description
GET	/health	Reports index availability and chunk count; returns 503 when the collection is empty.
POST	/chat	Baseline LLM support response, without policy retrieval.
POST	/ask	RAG-based policy answer with citations and escalation/abstention flags.
Both POST endpoints accept a JSON object with a string question of 1–500 characters. Invalid request bodies return HTTP 422.
GET /health
Example response after ingesting all five policies (HTTP 200):
{
  "status": "ok",
  "chunks": 20
}
Without indexed chunks (HTTP 503):
{
  "status": "degraded",
  "chunks": 0
}
POST /ask — Policy-grounded support
Example request:
{
  "question": "Can I get a refund on spoiled milk?"
}
Illustrative response (actual LLM wording may vary):
{
  "answer": "Yes, if you report it within 2 hours of delivery with photographic evidence.",
  "citations": ["refunds.md > Perishable items"],
  "needs_human": false,
  "abstained": false
}
Example fallback when retrieval returns no sufficiently relevant results:
{
  "answer": "I dont know based on our policies. Let me connect with a support agent.",
  "citations": [],
  "needs_human": true,
  "abstained": true
}
Unhandled RAG processing errors return HTTP 503 with a generic support message instead of exposing the underlying exception.
POST /chat — Baseline LLM support
Example request:
{
  "question": "What can you help me with?"
}
Illustrative response:
{
  "answer": "I can help with QuickCart orders, delivery, payments and refunds.",
  "confidence": 0.9,
  "needs_human": false,
  "tokens": 110,
  "error": null
}
The baseline endpoint validates the model's JSON response and reports token usage. Handled authentication, connection and invalid-reply errors return HTTP 503. The confidence value is model-reported, not a calibrated probability of correctness. Use /ask for policy-specific questions.
Policy knowledge base
Document	Topic	Chunks
[refunds.md](data/policies/refunds.md)	Timelines, damaged/missing items and perishables	4
[delivery.md](data/policies/delivery.md)	Delivery slots, fees, compensation and serviceable areas	4
[substitutions.md](data/policies/substitutions.md)	Substitution rules, price differences and restrictions	4
[cancellations.md](data/policies/cancellations.md)	Cancellation charges, automatic cancellation and exceptions	4
[payments.md](data/policies/payments.md)	Payment methods, COD, failed payments and wallet	4
Total		20
These are fictional policies for learning and evaluation; they are not actual retailer policies.
Project structure
quickcart-support-copilot/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI endpoints
│   ├── models.py            # Pydantic schemas
│   ├── llm_client.py        # Baseline LLM client and JSON validation
│   ├── chunking.py          # Heading-based and fixed-size chunking
│   ├── embeddings.py        # Embedding generation and cosine similarity
│   ├── vector_store.py      # ChromaDB ingestion and search
│   ├── rag.py               # Context, citations, abstention and retry helper
│   └── output/              # Recorded development/test outputs
├── data/
│   ├── policies/            # Five Markdown policy documents
│   └── gate_questions.md    # Evaluation questions and expected answers
├── tests/
│   ├── test_api.py
│   ├── test_ask.py
│   ├── test_chunking.py
│   ├── test_embeddings.py
│   ├── test_llm_client.py
│   ├── test_models.py
│   ├── test_rag.py
│   └── test_vector_store.py
├── .github/workflows/tests.yml
├── .pre-commit-config.yaml
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
Run locally (Windows / PowerShell)
1. Clone and install dependencies
Python 3.14 and Git are required.
git clone https://github.com/Arun-Engineer/quickcart-support-copilot.git
cd quickcart-support-copilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
2. Configure the OpenAI API key
Create a local .env file in the project root:
OPENAI_API_KEY=your_openai_api_key
The repository currently does not include an .env.example file. Do not commit the real key or .env; these are local credentials. Live embedding and generation calls require an OpenAI API key and may incur usage charges.
3. Ingest the policy documents
python -c "from app.vector_store import ingest; print(ingest())"
Expected chunk count on a fresh collection: 20.

The local chroma_db/ directory is created automatically and is excluded from Git. To verify the index:
python -c "from app.vector_store import get_collection; print(get_collection().count())"
4. Start the server
python -m uvicorn app.main:app --reload
Open the interactive API documentation at http://127.0.0.1:8000/docs.
5. Try a policy question
Invoke-RestMethod -Uri "http://127.0.0.1:8000/ask" -Method Post -ContentType "application/json" -Body '{"question":"How long does a UPI refund take?"}'
The expected policy answer is 2–4 hours after approval, with a citation to the Refund timelines section.
Automated testing and quality
The latest verified main-branch CI run reported 47 passed, 2 warnings and successful Ruff linting (22 December 2026).
Test module	Tests	Coverage focus
test_api.py	9	Health status, input validation, HTTP methods and upstream failure
test_ask.py	3	Cited answer, validation failure and safe API error
test_chunking.py	8	Heading parsing, metadata, final section, 20-chunk loading and fixed-size chunking
test_embeddings.py	6	Dot product, vector magnitude, cosine similarity and zero vector
test_llm_client.py	4	JSON parsing, invalid/missing fields and error schema
test_models.py	3	Pydantic validation and confidence bounds
test_rag.py	9	Context construction, threshold boundary, abstention, citations and retry helper
test_vector_store.py	5	Chunk IDs, indexing, repeated ingestion and retrieval
Total	47	
Run the suite:
python -m pytest -v
Run lint checks:
ruff check .
The automated suite uses fake LLM responses and embeddings, pytest monkeypatching and temporary ChromaDB directories; a live OpenAI API key is not needed for these tests. These tests verify deterministic code behaviour, not live-model answer accuracy.

The GitHub Actions workflow runs on pushes to main and on pull requests. It checks out the code, sets up Python 3.14, installs dependencies, runs Ruff and executes pytest. The status badge above reflects the workflow status.
RAG evaluation
[gate_questions.md](data/gate_questions.md) currently contains 20 manually authored evaluation cases: 15 answerable policy questions and five out-of-scope or near-miss questions. It is outside the ingestion folder to avoid leaking expected answers into retrieval.

The evaluation set can be used to assess source retrieval, answer correctness, grounding and appropriate abstention. A fully automated RAG evaluation pipeline and quality gate are planned, not currently implemented. Passing the unit tests does not establish a measured hallucination rate or live retrieval accuracy.
Current limitations and roadmap
Current limitations
- The distance threshold of 0.6 is a heuristic and needs calibration on representative questions.
- The LLM is instructed to cite retrieved sections; citations are cleaned of surrounding brackets but are not independently verified against retrieved evidence.
- The current implementation maps the model's human-escalation flag to abstained; it does not yet distinguish all escalation cases from insufficient evidence.
- An exponential-backoff retry helper is implemented and unit-tested (up to three attempts with 1- and 2-second waits), but is not yet wired into the live RAG answer path.
- The baseline /chat route can generate unsupported statements and its missing-key error is not handled by the same error-result path.
- Human escalation is a response flag, not an integration with a real customer support system. No production authentication, deployment or order-management integration is claimed.
Next steps
- [ ] Connect the retry helper to the RAG endpoint and distinguish transient from permanent failures.
- [ ] Validate generated citations against retrieved context and improve abstention logic.
- [ ] Automate evaluation using recall@k, answer relevance, faithfulness and abstention accuracy.
- [ ] Add prompt-injection, PII and adversarial policy tests.
- [ ] Introduce evaluation-gated CI after establishing reliable baseline metrics.
- [ ] Add deployment documentation, monitoring, latency and token-cost tracking.
Author
ARUNPRASAD — Software QA Engineer transitioning toward AI engineering and AI quality engineering.