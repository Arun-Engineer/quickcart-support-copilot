from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def fake_answer_question(question):
    return {
        "answer": "Report spoiled milk within 2 hours with a photo.",
        "citations": ["refunds.md > Perishable items"],
        "needs_human": False,
        "abstained": False,
    }

def test_ask_returns_cited_answer(monkeypatch):
    monkeypatch.setattr("app.main.answer_question", fake_answer_question)
    response = client.post("/ask", json={"question": "My milk was spoiled"})
    assert response.status_code == 200
    body = response.json()
    assert body["citations"] == ["refunds.md > Perishable items"]
    assert body["abstained"] is False