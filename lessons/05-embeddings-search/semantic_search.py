"""Lesson 5: semantic search with embeddings and cosine similarity.

Needs Ollama running and:  ollama pull nomic-embed-text
Run:  python semantic_search.py   (standard library only)
"""
import json, math, urllib.request

URL = "http://localhost:11434/api/embed"
MODEL = "nomic-embed-text"

docs = [
    "To move a live interaction to a different queue, use the blind or consult transfer option.",
    "Agents can set their status to Away, Break, or Meal from the presence menu.",
    "Supervisors can monitor live calls silently or barge in to help an agent.",
    "Call recordings are stored and can be searched and exported by supervisors.",
    "IVR flows route callers to the right department using menu choices.",
    "The cafeteria on floor 3 serves lunch from 12 to 2 pm.",
]

def embed(texts):
    body = {"model": MODEL, "input": texts}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["embeddings"]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

# Embed every document once. The prefixes tell this model what each text is.
doc_vecs = embed(["search_document: " + d for d in docs])
print(f"Each text became a vector of {len(doc_vecs[0])} numbers")
print("First 5 numbers of doc 1:", [round(x, 3) for x in doc_vecs[0][:5]])

while True:
    q = input("\nAsk a question (or 'quit'): ").strip()
    if q.lower() == "quit":
        break
    q_vec = embed(["search_query: " + q])[0]
    scored = sorted(((cosine(q_vec, v), d) for v, d in zip(doc_vecs, docs)), reverse=True)
    for score, d in scored[:3]:
        print(f"  {score:.3f}  {d}")
