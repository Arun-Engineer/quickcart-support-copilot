# tests/test_chunking.py

from app.chunking import chunk_by_heading, load_all_chunks, chunk_fixed_size

SAMPLE_TEXT = "# Refund Policy\n## Refund timelines\nUPI refunds take 2-4 hours.\n## Perishable items\nSpoiled milk is eligible within 2 hours."

def test_two_sections_give_two_chunks():
    chunks = chunk_by_heading(SAMPLE_TEXT, "refunds.md")

    assert len(chunks) == 2

def test_chunk_has_source_and_selection():
    chunks = chunk_by_heading(SAMPLE_TEXT, "refunds.md")

    assert chunks[0]["source"] == "refunds.md"
    assert chunks[0]["section"] == "Refund timelines"

def test_heading_is_in_text():
    chunks = chunk_by_heading(SAMPLE_TEXT, "refunds.md")

    assert chunks[0]["text"] == "Refund timelines: UPI refunds take 2-4 hours."

def test_title_line_is_skipped():
    chunks = chunk_by_heading(SAMPLE_TEXT, "refunds.md")

    for chunk in chunks:
        assert "Refund Policy" not in chunk["text"]

def test_last_section_is_kept():
    chunks = chunk_by_heading(SAMPLE_TEXT, "refunds.md")

    assert chunks[-1]["section"] == "Perishable items"

def test_no_headings_gives_no_chunks():
    chunks = chunk_by_heading("just some text\nno headings", "notes.md")

    assert chunks == []

def test_load_all_chunks_finds_twenty():
    chunks = load_all_chunks()

    assert len(chunks) == 20

def test_chunk_size_fixed():
    chunk_size_fixed = chunk_fixed_size()
    assert chunk_size_fixed("ABCDEFGHIJ", 4, 1) == ["ABCD", "DEFG", "GHIJ", "J"]
    assert chunk_size_fixed("AB", 4, 1) == ["AB"]
    assert chunk_size_fixed("", 4, 1) == []

  