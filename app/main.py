# app/main.py

from fastapi import FastAPI, HTTPException
from app.models import ChatRequest, AskResponse
from app.llm_client import ask_llm
from app.rag import answer_question

app = FastAPI(title = "Quickcart Support Copilot")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest):
    result = ask_llm(request.question)
    if result["error"] is not None:
        raise HTTPException(status_code = 503, detail = result)
    return result

@app.post("/ask", response_model = AskResponse)
def ask(request: ChatRequest):
    try:
        result = answer_question(request.question)

    except Exception:
        raise HTTPException(
    status_code=503,
    detail="Policy assistant is temporarily unavailable. Please try again.")

    return result