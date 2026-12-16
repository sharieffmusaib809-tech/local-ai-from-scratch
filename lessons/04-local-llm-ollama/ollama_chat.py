"""Lesson 4: call a local LLM through Ollama's API and compare temperatures.

Needs Ollama running and:  ollama pull qwen3.5:4b
Run:  python ollama_chat.py   (standard library only)
"""
import json, urllib.request

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"

def ask(prompt, temperature):
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "think": False,                      # skip the "thinking" section
        "options": {"temperature": temperature},
    }
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

prompt = "Suggest a short name for a contact-center AI assistant. Reply with the name only."
for T in (0.0, 1.5):
    print(f"\n--- temperature {T} ---")
    for _ in range(3):
        res = ask(prompt, T)
        tps = res["eval_count"] / (res["eval_duration"] / 1e9)   # duration is in nanoseconds
        print(f"{res['message']['content'].strip():30s} [{res['prompt_eval_count']} in, "
              f"{res['eval_count']} out, {tps:.0f} tok/s]")
