"""Lesson 7, part 2: ask questions against the Chroma database and get
answers with sources.

Run after ingest.py:  python ask.py
"""
from pathlib import Path
import chromadb
from ollama_client import embed, chat

DB_DIR = Path(__file__).parent / "chroma_db"
TOP_K = 3
THRESHOLD = 0.5

RULES = ("Answer using ONLY the numbered sources provided. "
         "Cite the sources you used like [1] or [2]. "
         "If the sources do not contain the answer, reply exactly: "
         "\"I don't have that information.\" Keep answers to 1-3 sentences.")

collection = chromadb.PersistentClient(path=str(DB_DIR)).get_collection("handbook")
print(f"Loaded {collection.count()} chunks.")

while True:
    q = input("\nAsk a question (or 'quit'): ").strip()
    if q.lower() == "quit":
        break

    # Retrieve: Chroma does the cosine comparison for us
    res = collection.query(query_embeddings=embed(["search_query: " + q]), n_results=TOP_K)
    chunks, metas = res["documents"][0], res["metadatas"][0]
    scores = [1 - d for d in res["distances"][0]]    # Chroma returns distance = 1 - similarity

    print("Retrieved:")
    for i, (s, m) in enumerate(zip(scores, metas), 1):
        print(f"  [{i}] {s:.3f}  {m['source']} (chunk {m['chunk']})")

    # Guard
    if scores[0] < THRESHOLD:
        print("Answer: I don't have that information. (best score below threshold)")
        continue

    # Augment + generate
    sources = "\n\n".join(f"[{i}] {c}" for i, c in enumerate(chunks, 1))
    text, n_in = chat(RULES, f"Sources:\n{sources}\n\nQuestion: {q}")
    print(f"\nAnswer ({n_in} prompt tokens): {text}")
