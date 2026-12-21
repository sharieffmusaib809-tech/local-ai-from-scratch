"""Lesson 10: an agent, a model that works through a multi-step task with tools.

Run:  python agent.py
"""
import json, time, urllib.request
from agent_tools import TOOLS, run_tool

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"
MAX_STEPS = 12          # safety limit: the agent must finish within this many model turns

SYSTEM = """You are a contact-center operations agent. You complete tasks by calling tools step by step.
Rules:
- Start with a one-line plan of the steps you will take.
- Get facts from tools. Never guess ticket details or handbook rules.
- Before deciding whether a ticket needs escalation, look up the escalation rules in the handbook.
- Use the calculator for arithmetic.
- Only call write_report if the user asked for a report to be saved.
- When the task is done, give a short final answer."""

EXAMPLES = [
    "Which open tickets must be escalated to a supervisor according to the handbook? "
    "Give the ticket IDs and the reason for each.",
    "Ticket T-1003 has been waiting a while. How many hours has it waited, and how many more "
    "minutes until it reaches 3 hours?",
    "Write a short escalation report for today, with the date, which open tickets need escalation "
    "and why, and save it as escalations-today.",
]

def chat(messages):
    body = {"model": MODEL, "messages": messages, "tools": TOOLS, "stream": False,
            "think": False, "options": {"temperature": 0}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def run_agent(task):
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    tokens, n_calls, start = 0, 0, time.time()
    denied = set()                                             # actions the human has refused
    stop_reason = None

    for step in range(1, MAX_STEPS + 1):
        res = chat(messages)                                   # 1. THINK: the model decides what to do
        msg = res["message"]
        tokens += res.get("prompt_eval_count", 0) + res.get("eval_count", 0)
        messages.append(msg)                                   # the history is the agent's memory

        text = (msg.get("content") or "").strip()
        calls = msg.get("tool_calls") or []
        if not calls:                                          # no more tools: the task is done
            print(f"\n[Final answer]\n{text}")
            break

        print(f"\n[Step {step}]" + (f" Model: {text}" if text else ""))
        for call in calls:                                     # 2. ACT: run each requested tool
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args or "{}")
            shown = {k: (v[:60] + "…" if isinstance(v, str) and len(v) > 60 else v) for k, v in args.items()}
            print(f"  → {name}({json.dumps(shown)})")
            if name in denied:                                 # hard rule in code, not just a polite prompt
                stop_reason = f"The agent tried {name} again after you refused it."
                break
            result = run_tool(name, args)
            if result.startswith("DENIED"):
                denied.add(name)
            print(f"  ← {result[:150]}{'…' if len(result) > 150 else ''}")
            n_calls += 1
            messages.append({"role": "tool", "tool_name": name, "content": result})  # 3. OBSERVE
        if stop_reason:
            print(f"\n[Stopped] {stop_reason}")
            break
    else:
        print(f"\n[Stopped] Reached the limit of {MAX_STEPS} steps without finishing.")

    print(f"\n({step} steps, {n_calls} tool calls, {tokens} tokens, {time.time() - start:.1f}s)")

if __name__ == "__main__":
    print("Example tasks:")
    for i, e in enumerate(EXAMPLES, 1):
        print(f"  {i}. {e}")
    while True:
        task = input("\nTask (1-3, your own text, or 'quit'): ").strip()
        if task.lower() == "quit":
            break
        if task.isdigit() and 1 <= int(task) <= len(EXAMPLES):
            task = EXAMPLES[int(task) - 1]
            print(f"Task: {task}")
        if task:
            run_agent(task)
