from rank_bm25 import BM25Okapi
from app.chunking import load_all_chunks
from app.vector_store import make_chunk_id, search


def tokenize(text):
    return text.lower().split()


def build_bm25_index():
    chunks = load_all_chunks()
    tokenize_corpus = [tokenize(chunk["text"]) for chunk in chunks]
    bm25 = BM25Okapi(tokenize_corpus)
    return bm25, chunks


def get_bm25_score(item):
    return item["bm25_score"]


def bm25_search(bm25, chunks, question, k=3):
    tokenized_question = tokenize(question)
    scores = bm25.get_scores(tokenized_question)

    scored_chunks = []

    index = 0

    for chunk in chunks:
        score = scores[index]
        scored_chunks.append(
            {
                "text": chunk["text"],
                "source": chunk["source"],
                "section": chunk["section"],
                "bm25_score": score,
            }
        )
        index = index + 1

    scored_chunks.sort(key=get_bm25_score, reverse=True)
    return scored_chunks[:k]


def reciprocal_rank_fusion(vector_hits, bm25_hits, k=60):

    scores = {}
    all_hits = {}

    rank = 1
    for hit in vector_hits:
        chunk_id = make_chunk_id(hit)
        scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (rank + k)
        all_hits[chunk_id] = hit
        rank = rank + 1

    rank = 1
    for hit in bm25_hits:
        chunk_id = make_chunk_id(hit)
        scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (rank + k)
        if chunk_id in all_hits:
            merged_hit = dict(all_hits[chunk_id])
            merged_hit["bm25_score"] = hit["bm25_score"]
            all_hits[chunk_id] = merged_hit
        else:
            all_hits[chunk_id] = hit
        rank = rank + 1

    def get_fused_score(chunk_id):
        return scores[chunk_id]

    sorted_ids = sorted(scores.keys(), key=get_fused_score, reverse=True)

    fused_hits = []
    for chunk_id in sorted_ids:
        fused_hits.append(all_hits[chunk_id])

    return fused_hits


bm25, chunks = build_bm25_index()


def hybrid_search(question, k=3, pool_size=10):
    vector_hits = search(question, k=pool_size)
    bm25_hits = bm25_search(bm25, chunks, question, k=pool_size)
    fused_hits = reciprocal_rank_fusion(vector_hits, bm25_hits)
    return fused_hits[:k]


question2 = "Is there a spending ceiling when I don't pay online upfront?"
