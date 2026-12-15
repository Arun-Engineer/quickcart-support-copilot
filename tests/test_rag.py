from app.rag import build_context, should_abstain, answer_question, IDK_MESSAGE

CLOSE_HITS = [
    {"text": "Perishable items: report within 2 hours with a photo", "source": "refunds.md", "section": "Perishable items", "distance": 0.391},
    {"text": "Refund timelines: UPI 2-4 hours", "source": "refunds.md", "section": "Refund timelines", "distance": 0.52},
]

FAR_HITS = [
    {"text": "Price differences: we rfund the difference", "source": "substituions.md", "section": "Price differences", "distance": 0.772},
]


def fake_search_close(question, k= 3):
    return CLOSE_HITS

def fake_search_far(question, k= 3):
    return FAR_HITS

def fake_llm_good(user_message):
    return {"answer": "Report it within 2 hours with a photo", "citations": ["refunds.md > Perishable items"], "needs_human": False}

def fake_llm_must_not_be_called(user_message):
    raise AssertionError("LLM was called, but Layer 1 should have abstained.")

def test_build_context_lables_every_hit():
    context = build_context(CLOSE_HITS)

    assert "[refunds.md > Perishable items]" in context
    assert "[refunds.md > Refund timelines]" in context
    assert "report within 2 hours" in context

def test_should_abstain_when_no_hits():
    assert should_abstain([], 0.6) is True

def test_should_not_abstain_for_close_hits():
    assert should_abstain(CLOSE_HITS, 0.6) is False

def test_should_abstain_for_far_hits():
    assert should_abstain(FAR_HITS, 0.6) is True    

def test_answer_question_abstains_without_calling_llm(monkeypatch):
    monkeypatch.setattr("app.rag.search", fake_search_far)
    monkeypatch.setattr("app.rag.call_rag_llm", fake_llm_must_not_be_called)

    result = answer_question("Do you sell electronics?")

    assert result["abstained"] is True
    assert result["answer"] == IDK_MESSAGE

def test_answer_question_returns_citations(monkeypatch):
    monkeypatch.setattr("app.rag.search", fake_search_close)
    monkeypatch.setattr("app.rag.call_rag_llm", fake_llm_good)

    result = answer_question("The milk I bought was spoiled. What should I do?")

    assert result["abstained"] is False
    assert result["answer"] == "Report it within 2 hours with a photo"
    assert result["citations"] == ["refunds.md > Perishable items"]

def fake_search(question, k= 3):
    return [{"text": "Some text", "source": "some_source.md", "section": "Some section", "distance": 0.6}]

def test_answer_question_answers_at_exact_threshold(monkeypatch):
    monkeypatch.setattr("app.rag.search", fake_search)
    monkeypatch.setattr("app.rag.call_rag_llm", fake_llm_good)

    result = answer_question("Is this a test?")

    assert result["abstained"] is False
    assert result["needs_human"] is False

def test_answer_question_abstains_without_calling_llm(monkeypatch):
    monkeypatch.setattr("app.rag.ABSTAIN_THRESHOLD", 0.65)

    monkeypatch.setattr(
        "app.rag.search",
        lambda question, k=3: [
            {
                "text": "Some text",
                "source": "some_source.md",
                "section": "Some section",
                "distance": 0.70,
            }
        ],
    )

    monkeypatch.setattr("app.rag.call_rag_llm", fake_llm_must_not_be_called)

    result = answer_question("Is this a test?")

    assert result["abstained"] is True
    assert result["needs_human"] is True
    assert result["citations"] == []

def test_answer_question_returns_citations(monkeypatch):
    monkeypatch.setattr("app.rag.search", fake_search_close)
    monkeypatch.setattr("app.rag.call_rag_llm", fake_llm_good)

    result = answer_question("The milk I bought was spoiled. What should I do?")

    assert result["needs_human"] is False
    assert result["citations"] == ["refunds.md > Perishable items"]