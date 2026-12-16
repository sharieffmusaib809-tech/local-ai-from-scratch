"""Small helpers for calling Ollama's API. Shared by ingest.py and ask.py."""
import json, urllib.request

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3.5:4b"

def post(path, body):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def embed(texts):
    """Turn a list of texts into a list of 768-number vectors."""
    return post("/api/embed", {"model": EMBED_MODEL, "input": texts})["embeddings"]

def chat(system, user):
    res = post("/api/chat", {
        "model": CHAT_MODEL,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "stream": False,
        "think": False,
        "options": {"temperature": 0},
    })
    return res["message"]["content"].strip(), res["prompt_eval_count"]
