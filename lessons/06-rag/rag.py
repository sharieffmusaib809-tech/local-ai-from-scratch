"""Lesson 6: a minimal RAG pipeline (retrieve, guard, augment, generate).

Needs Ollama running and:  ollama pull qwen3.5:4b && ollama pull nomic-embed-text
Run:  python rag.py   (standard library only)
"""
import json, math, urllib.request

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3.5:4b"
TOP_K = 3          # how many documents to give the LLM
THRESHOLD = 0.5    # below this, nothing is relevant enough

docs = [
    "To move a live interaction to a different queue, use the blind or consult transfer option.",
    "Agents can set their status to Away, Break, or Meal from the presence menu.",
    "Supervisors can monitor live calls silently or barge in to help an agent.",
    "Call recordings are stored and can be searched and exported by supervisors.",
    "IVR flows route callers to the right department using menu choices.",
    "The cafeteria on floor 3 serves lunch from 12 to 2 pm.",
]

RULES = ("You are a helpful assistant. Answer using ONLY the context provided. "
         "If the context does not contain the answer, reply exactly: "
         "\"I don't have that information.\" Keep answers to 1-2 sentences.")

def post(path, body):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def embed(texts):
    return post("/api/embed", {"model": EMBED_MODEL, "input": texts})["embeddings"]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

# Step 1. Index: embed every document once, at startup
doc_vecs = embed(["search_document: " + d for d in docs])

# Step 2. Retrieve: find the documents closest in meaning to the question
def retrieve(question):
    q_vec = embed(["search_query: " + question])[0]
    scored = sorted(((cosine(q_vec, v), d) for v, d in zip(doc_vecs, docs)), reverse=True)
    return scored[:TOP_K]

# Steps 4 and 5. Augment the prompt with the documents, then Generate the answer
def answer(question, hits):
    context = "\n".join(f"- {d}" for _, d in hits)
    res = post("/api/chat", {
        "model": CHAT_MODEL,
        "messages": [
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    })
    return res["message"]["content"].strip(), res["prompt_eval_count"]

while True:
    q = input("\nAsk a question (or 'quit'): ").strip()
    if q.lower() == "quit":
        break
    hits = retrieve(q)
    print("Retrieved:")
    for score, d in hits:
        print(f"  {score:.3f}  {d}")
    # Step 3. Guard: if even the best match is weak, don't ask the LLM at all
    if hits[0][0] < THRESHOLD:
        print("Answer: I don't have that information. (best score below threshold)")
        continue
    text, n_in = answer(q, hits)
    print(f"Answer ({n_in} prompt tokens): {text}")
