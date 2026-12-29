from app.guardrails import redact_phone, redact_email
from app.rag import answer_question


def test_phone_is_hidden_before_search(monkeypatch):
    seen = []

    def fake_search(question):
        seen.append(question)
        return []

    monkeypatch.setattr("app.rag.hybrid_search", fake_search)
    answer_question("call me on 9876543210")
    assert seen == ["call me on [PHONE]"]


def test_phone_with_full_stop(monkeypatch):

    phone = redact_phone("call 9876543210")
    assert phone == "call [PHONE]"


def test_phone_email_hidden():
    email = redact_email("mail arun@gmail.com please")

    assert email == "mail [EMAIL] please"


def test_amount_is_not_hidden(monkeypatch):
    seen = []

    def fake_search(question):
        seen.append(question)
        return []

    monkeypatch.setattr("app.rag.hybrid_search", fake_search)
    answer_question("refund 500 please")
    assert seen == ["refund 500 please"]


def test_question_mark_is_kept(monkeypatch):
    seen = []

    def fake_search(question):
        seen.append(question)
        return []

    monkeypatch.setattr("app.rag.hybrid_search", fake_search)
    answer_question("can I get a refund?")
    assert seen == ["can I get a refund?"]
