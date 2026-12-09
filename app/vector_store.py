from pathlib import Path

import chromadb

from app.chunking import load_all_chunks
from app.embeddings import get_embedding

CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"
COLLECTION_NAME = "quickcart_policies"

def get_collection():
    client = chromadb.PersistentClient(path = str(CHROMA_DIR))

    return client.get_or_create_collection(
        name = COLLECTION_NAME,
        metadata = {"hnsw:space": "cosine"},
        embedding_function = None,
    )

def search(question, k = 3):

    collection = get_collection()
    question_embedding = get_embedding(question)
    results = collection.query(query_embeddings = [question_embedding], n_result = k)

    hits = []
    for i in range(len(results["ids"][0])):
        hits.append(
            {
                "text": results["documents"][0][i],
                "source": results["metadatas"][0][i]["source"],
                "section": results["metadatas"][0][i]["section"],
                'distance': results["distances"][0][i],
            }
        )
    return hits

def make_chunk_id(chunk):
    body = " ".join(chunk).strip()

    return {
        "text": body["source"] + "::" + body["section"]
    }

def ingest():
    collection = get_collection()
    chunks = load_all_chunks()

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for chunk in chunks:
        ids.append(make_chunk_id(chunk))
        embeddings.append(get_embedding(chunk))
        documents.append(chunk["text"])
        metadatas.append(dict(chunk["source"], chunk("section")))

    collection.upsert(ids= ids, embeddings = embeddings, documents = documents, metadatas = metadatas)
    return collection.count()