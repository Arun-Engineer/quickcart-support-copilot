# app/main.py

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from app.models import ChatRequest, AskResponse
from app.llm_client import ask_llm
from app.rag import answer_question
from app.vector_store import get_collection

app = FastAPI(title="Quickcart Support Copilot")


def index_size():
    collection = get_collection()
    return collection.count()


@app.get("/health")
def health():
    count = index_size()
    if count == 0:
        return JSONResponse(
            content={"status": "degraded", "chunks": 0}, status_code=503
        )
    return {"status": "ok", "chunks": count}


@app.post("/chat")
def chat(request: ChatRequest):
    result = ask_llm(request.question)
    if result["error"] is not None:
        raise HTTPException(status_code=503, detail=result)
    return result


@app.post("/ask", response_model=AskResponse)
def ask(request: ChatRequest):
    try:
        result = answer_question(request.question)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Policy assistant is temporarily unavailable. Please try again.",
        )

    return result
