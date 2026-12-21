"""Lesson 9: tool calling with a local model.

Run:  python tool_calling.py            (with tools)
      python tool_calling.py --no-tools (same model, no tools, to compare)
      python tool_calling.py --raw      (also print exactly what the model sends back)
"""
import json, sys, urllib.request
from tools import TOOLS, run_tool

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"
MAX_ROUNDS = 3                      # safety limit on how many times the model may call tools
USE_TOOLS = "--no-tools" not in sys.argv
SHOW_RAW = "--raw" in sys.argv

SYSTEM = ("You are a helpful assistant. Use a tool whenever it gives a more reliable answer: "
          "the calculator for any arithmetic, the clock for dates and times, and the handbook "
          "search for questions about contact-center rules. When you use the handbook, answer "
          "only from what it returns. Keep answers short.")

def chat(messages):
    body = {"model": MODEL, "messages": messages, "stream": False, "think": False,
            "options": {"temperature": 0}}
    if USE_TOOLS:
        body["tools"] = TOOLS                 # the tool descriptions go with every request
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["message"]

print(f"Tools {'ON' if USE_TOOLS else 'OFF'}: {', '.join(t['function']['name'] for t in TOOLS) if USE_TOOLS else 'none'}")

while True:
    q = input("\nAsk something (or 'quit'): ").strip()
    if q.lower() == "quit":
        break
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]

    for _ in range(MAX_ROUNDS):
        msg = chat(messages)
        if SHOW_RAW:
            print("  raw:", json.dumps(msg, ensure_ascii=False))
        messages.append(msg)                              # keep the model's turn in the history

        calls = msg.get("tool_calls") or []
        if not calls:                                     # no tool needed: this is the answer
            print(f"\nAnswer: {msg.get('content', '').strip()}")
            break

        for call in calls:                                # the model asked for one or more tools
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args or "{}")
            print(f"  → model asks for {name}({json.dumps(args)})")
            result = run_tool(name, args)                 # OUR code runs it, not the model
            print(f"  ← tool returns: {result[:160]}{'…' if len(result) > 160 else ''}")
            messages.append({"role": "tool", "tool_name": name, "content": result})
    else:
        print("\nStopped: the model kept asking for tools.")
