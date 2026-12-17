"""The RAG logic from Lesson 7, packaged as one function: ask(question).
Both the web app (app.py) and the evaluation (eval.py) use it.

It reuses Lesson 7's vector database and Ollama helpers, so run
lessons/07-documents-vector-db/ingest.py first.
"""
import sys
from pathlib import Path
import chromadb

LESSON7 = Path(__file__).resolve().parent.parent / "07-documents-vector-db"
sys.path.insert(0, str(LESSON7))           # lets us import Lesson 7's helper file
from ollama_client import embed, chat      # noqa: E402

TOP_K = 3          # chunks sent to the LLM; top-3 and top-5 both scored 11/11 in eval.py
THRESHOLD = 0.6    # chosen from eval.py: irrelevant questions scored up to 0.53, relevant ones at least 0.62
RULES = ("Answer using ONLY the numbered sources provided. "
         "Cite the sources you used like [1] or [2]. "
         "If the sources do not contain the answer, reply exactly: "
         "\"I don't have that information.\" Keep answers to 1-3 sentences.")

_collection = chromadb.PersistentClient(path=str(LESSON7 / "chroma_db")).get_collection("handbook")

def ask(question, top_k=TOP_K, threshold=THRESHOLD):
    """Retrieve, guard, generate. Returns a dict the web page and eval can both use."""
    res = _collection.query(query_embeddings=embed(["search_query: " + question]), n_results=top_k)
    sources = [
        {"n": i, "source": m["source"], "chunk": m["chunk"], "score": round(1 - d, 3), "text": doc}
        for i, (doc, m, d) in enumerate(
            zip(res["documents"][0], res["metadatas"][0], res["distances"][0]), 1)
    ]

    if not sources or sources[0]["score"] < threshold:
        return {"answer": "I don't have that information.", "refused": True,
                "guard": True, "sources": sources, "prompt_tokens": 0}

    context = "\n\n".join(f"[{s['n']}] {s['text']}" for s in sources)
    text, n_in = chat(RULES, f"Sources:\n{context}\n\nQuestion: {question}")
    refused = "don't have that information" in text.lower().replace("’", "'")
    return {"answer": text, "refused": refused, "guard": False,
            "sources": sources, "prompt_tokens": n_in}
