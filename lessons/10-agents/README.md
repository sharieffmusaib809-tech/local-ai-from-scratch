# Lesson 10: Agents

## In plain words

In Lesson 9 you asked the model a **question** and it used a tool or two to answer. An **agent** is given a **task** instead, and works through it on its own, step by step, until the job is done.

Think of a new employee on their first day. You give them:

- **a job description** (the rules: "check the handbook before escalating anything")
- **a set of tools** (the ticket system, the handbook, a calculator, a way to save reports)
- **a task** ("tell me which open tickets need escalating")

They decide for themselves what to look at first, what to check next, and when they're done. That's an agent:

```
agent = LLM + tools + a loop + a goal + a stopping rule
```

## The agent loop: think, act, observe

Every agent repeats the same three steps:

```
THINK    → the model decides what to do next
ACT      → our code runs the tool it asked for
OBSERVE  → the result goes back to the model
...repeat until the model says it's done
```

This is what happened in my run of task 1:

```
Task: "Which open tickets must be escalated?"

Step 1  THINK + ACT   → list_open_tickets()            ← 5 open tickets (ids and summaries)
                      → search_handbook("escalation")  ← the escalation rules
Step 2  THINK + ACT   → get_ticket("T-1001") ... get_ticket("T-1005")   ← all 5 at once
Step 3  ANSWER        "Escalate T-1001, T-1003 and T-1004, because..."
```

**Nobody wrote that order in the code.** The model chose it from the task and from what each tool returned. That's the difference between an agent and a normal script.

## Who decides what?

The agent's behaviour comes from three places:

| What | Who | Where |
|---|---|---|
| The general skill of using tools | The model's creators | Training, before we downloaded it |
| The rules ("check the handbook before escalating", "use the calculator") | **Me** | The `SYSTEM` prompt in `agent.py` |
| Which tools exist and what they do | **Me** | `agent_tools.py` |
| Which tool to call next, with which arguments | **The model** | Decided fresh at every step, from everything so far |
| When the task is finished | **The model** | It replies with text and no tool request |
| Running the tools | **My code** | `run_tool()` |
| Limits: 12 steps, approval, stop after a refusal | **My code** | `agent.py` and `agent_tools.py` |

There's no separate "thinking" module. Each "think" is one call to the model: *given the rules, the task and everything that's happened so far, what's next?*

The prompt **guides** the model but doesn't **control** it. In my runs it followed some rules and ignored others (see results), which is why the important rules are enforced in code.

## How the code works

```python
for step in range(1, MAX_STEPS + 1):     # at most 12 rounds
    res = chat(messages)                 # ask the model: "what next?"
    messages.append(msg)                 # the history is the agent's memory

    if not calls:                        # no tool requested, so the task is done
        print("[Final answer]")
        break

    for call in calls:                   # the model asked for one or more tools
        if name in denied: stop          # a refused action is never retried
        result = run_tool(name, args)    # our code runs it
        messages.append(result)          # the result goes back into the memory
```

The loop knows nothing about tickets or planning. It keeps asking "what next?", runs whatever the model requests, and stops when the model is done or a limit is hit. It's almost the same loop as Lesson 9; the differences are a task instead of a question, more tools, a higher step limit and guardrails.

## Files
| File | Job |
|---|---|
| `agent.py` | The agent loop, the rules (system prompt), a step-by-step log and a cost summary (steps, tool calls, tokens, time) |
| `agent_tools.py` | Lesson 9's three tools plus `list_open_tickets`, `get_ticket` and `write_report` |
| `tickets.json` | Six made-up customer tickets (five open, one closed) |

## Guardrails
An agent acts on its own, so it needs limits:

| Guardrail | Why |
|---|---|
| `MAX_STEPS = 12` | A confused agent can loop forever; this stops it |
| **Human approval** for `write_report` | A tool that changes something waits for you to type `y` ("human in the loop") |
| **A refusal is final, enforced in code** | If the agent tries a refused action again, you aren't asked again and the run stops. A polite prompt alone wasn't enough (see results) |
| Reports are only written inside `reports/` | The file name is cleaned, so a request like `../../etc/x` still lands in `reports/` |
| `list_open_tickets` returns only id and summary | The agent must fetch details, so it can't answer from guesses |
| Errors go back as text | A bad ticket id doesn't crash the agent; it sees the error and can recover |
| Token and step counts printed | Agents re-send the whole history every step, so they cost far more than one question |

## The sample tickets (made up)
| Ticket | Open? | Key facts | Should it be escalated? |
|---|---|---|---|
| T-1001 | Yes | Refund $650 | **Yes**: refund above $500 |
| T-1002 | Yes | 1 transfer | No |
| T-1003 | Yes | 2 transfers, waiting 135 minutes | **Yes**: transferred twice |
| T-1004 | Yes | Customer asked for a manager | **Yes**: asked for a manager |
| T-1005 | Yes | Refund $120, 1 transfer | No |
| T-1006 | **Closed** | Refund $900 | No: it isn't open (a trap) |

This table is the answer key for task 1.

## Run
Needs Ollama running and Lesson 7's database.

```bash
python agent.py
```

Pick a task by number or type your own:

1. Which open tickets must be escalated, and why?
2. How many hours has T-1003 waited, and how many minutes until 3 hours?
3. Write today's escalation report and save it (you'll be asked to approve the save)

## My results

### Task 1: which tickets need escalating? Correct
```
[Step 1]
  → list_open_tickets({})
  → search_handbook({"query": "escalation rules supervisor manager"})
[Step 2]
  → get_ticket({"ticket_id": "T-1001"})  ... get_ticket({"ticket_id": "T-1005"})
[Final answer]
  1. T-1001 - Refund amount of $650 exceeds the $500 threshold
  2. T-1003 - Case has been transferred twice
  3. T-1004 - Customer asked for a manager
  Not escalated: T-1002, T-1005

(3 steps, 7 tool calls, 4023 tokens, 16.6s)
```

### Task 2: how long has T-1003 waited? Correct
```
[Step 1]  → get_ticket({"ticket_id": "T-1003"})
[Step 2]  → calculate({"expression": "135 / 60"})   ← 2.25
[Final answer]  2.25 hours ... 180 - 135 = 45 more minutes

(3 steps, 2 tool calls, 2848 tokens, 4.6s)
```

### Task 3, first run: correct report, saved after approval
```
[Step 1]  → list_open_tickets, search_handbook, get_current_time
[Step 2]  → get_ticket × 5
[Step 3]  → write_report("escalations-today", ...)
          Allow this? [y/N] y   ← Saved to reports/escalations-today.md
[Final answer]  T-1001, T-1003, T-1004 need escalation

(4 steps, 9 tool calls, 6366 tokens, 22.2s)
```

### Task 3, second run: wrong report, and a retry loop
```
[Step 3]  → write_report(...)          ← the report now said "T-1001: No escalation" (wrong)
          Allow this? [y/N] n   ← The user did not allow saving the report.
[Step 4]  Model: I apologize for the error. Let me try again with the correct approach.
          → write_report(...)  Allow this? [y/N] N
[Step 5]  Model: I apologize for the error. Let me try again with the correct approach.
          → write_report(...)  Allow this? [y/N] N
[Step 6]  ... and again
```

## What I learned

| Finding | Lesson |
|---|---|
| Task 1 got all three escalations right and ignored the closed ticket | The model planned the order itself: list, read rules, fetch details, decide |
| In step 2 it fetched all five tickets at once | Models can request several tools in parallel in one step |
| Task 1 used 4,023 tokens; one question in Lesson 9 used about 300 | Every step re-sends the whole history, so agents are much more expensive |
| The prompt said "start with a one-line plan"; no plan was printed | The prompt guides the model but doesn't control it |
| In task 2 it used the calculator for 135 ÷ 60 but did 180 − 135 itself | Same as Lesson 9: small models follow tool rules loosely |
| The first report added "Priority 2", which isn't in the ticket data | Agents can embellish; facts in reports should come from tools |
| **The same task gave a different, wrong answer** on the second run (T-1001 not escalated), at temperature 0; only the time in the input had changed (14:35 → 14:36) | Tiny input changes can flip a small model's decision. Never trust one run; test agents with evals |
| **After a refusal, the agent kept retrying**, apologising for "the error" | A refusal in the prompt isn't enough. Common real-world agent failure: retry loops |

### The fix for the retry loop
1. The refusal message is now unambiguous: *"DENIED by the user. Do not call write_report again. Tell the user the report was not saved."*
2. `agent.py` remembers refused actions. If the agent tries one again, it isn't asked again; the run stops with `[Stopped] The agent tried write_report again after you refused it.`

I tested the fix with a simulated agent that keeps retrying: after one refusal it stopped at the next attempt, and nothing was saved.

**Rule of thumb:** anything that must always or never happen (refusals, limits, permissions) belongs in code. The prompt is for guidance.
