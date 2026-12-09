from app.vector_store import make_chunk_id, ingest, search

FAKE_CHUNKS = [
    {"text": "Refund timelines: UPI refunds take 2-4 hours.", "source": "refunds.md", "section": "Refunds timelines"},
    {"text": "Delivery slots: We deliver from 7 AM to 11 PM.", "source": "delivery.md", "section": "Delivery slots"},
    {"text": "QuickCart wallet: Maximum balance is 10,000.", "source": "payments.md", "section": "QuickCart wallet"},
]

def fake_load_all_chunks():
    return FAKE_CHUNKS

def fake_get_embedding(text):
    text = text.lower()
    if "refund" in text:
        return [1.0, 0.0, 0.0]
    if "deliver" in text:
        return [0.0, 1.0, 0.0]
    return [0.0, 0.0, 1.0]

def use_fakes(monkeypatch, tmp_path):
    monkeypatch.setattr("app.vector_store.CHROMA_DIR", tmp_path)
    monkeypatch.setattr("app.vector_store.load_all_chunks", fake_load_all_chunks)
    monkeypatch.setattr("app.vector_store.get_embedding", fake_get_embedding)

def test_search_finds_refund_chunk(monkeypatch, tmp_path):
    use_fakes(monkeypatch, tmp_path)
    ingest()

    hits = search("How long do refunds take?", k=1)

    assert hits[0]["source"] == "refunds.md"
    assert hits[0]["section"] == "Refund timelines"
    assert round(hits[0]["distance"], 4) == 0.0
