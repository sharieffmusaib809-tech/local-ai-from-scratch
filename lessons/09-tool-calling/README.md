# Lesson 9: Tool calling

An LLM on its own can only write text. It can't check the time, it gets big arithmetic wrong (it predicts digits like words), and it can't look anything up. **Tool calling** fixes that: you describe some functions to the model, and when it needs one, it replies with a **request to call it** instead of an answer. Your code runs the function and hands back the result.

The model never runs anything itself. It only writes a structured request; your code decides whether and how to run it.

## How one tool call works

```
You:     "What is 1234 × 5678?"
Code  →  model:   the question + the list of available tools
Model →  code:    {"tool_calls": [{"function": {"name": "calculate",
                                                 "arguments": {"expression": "1234 * 5678"}}}]}
Code:             runs calculate("1234 * 5678")  →  "7006652"
Code  →  model:   {"role": "tool", "content": "7006652"}
Model →  you:     "1234 × 5678 = 7,006,652"
```

Under the hood this is still next-token prediction (Lesson 1). The tool descriptions are just more text in the prompt, and the model was trained to answer in a special format when a tool fits. Ollama turns that format into the `tool_calls` field.

## The tool request is also just text
An LLM can only write text, and tool calling doesn't change that. The "request" is text in a trained format, roughly:

```
<tool_call>
{"name": "calculate", "arguments": {"expression": "1234 * 5678"}}
</tool_call>
```

| Step | Who | Is it text? |
|---|---|---|
| Model asks for a tool | The LLM | Yes, specially formatted text |
| Running `calculate()` | Your Python code | No, real code runs here |
| Result sent back | Your code → LLM | Yes, text |
| Final answer | The LLM | Yes, text |

## Who writes the tools?
| Who | What they do |
|---|---|
| The model's creators (Alibaba for Qwen) | Trained the model to recognise when a tool helps and to write the request format |
| **You, the app developer** | Write the functions, describe them to the model, and run them when asked |
| The model | Reads the descriptions, decides whether a tool is needed, writes the request. It never runs anything |

The tool functions are not inside the model. ChatGPT and Claude work the same way: when they search the web or run code, the company's app code does the work.

## Files
| File | Job |
|---|---|
| `tools.py` | Three tools, each a Python function plus a JSON description the model reads |
| `tool_calling.py` | The loop: ask the model, run any tools it requests, send results back, repeat until it answers |

## The three tools
| Tool | Why the model needs it |
|---|---|
| `get_current_time` | A model has no clock; it only knows its training data |
| `calculate` | Models get large arithmetic wrong. This one is safe: it only accepts numbers and `+ - * / ** %`, never `eval()` |
| `search_handbook` | Lesson 7's vector database, offered as a tool. The model decides when to look something up |

## Safety built in
- **The model only requests; your code executes.** You choose which functions exist and what they can do.
- **No `eval()`.** The calculator parses the expression and rejects anything that isn't arithmetic, so a request like `__import__("os")` returns an error.
- **`MAX_ROUNDS = 3`** stops a model that keeps asking for tools forever.
- **Errors go back as text**, so a bad request doesn't crash the program; the model sees the error and can try again.

## Run
Needs Ollama running and Lesson 7's database (`python ingest.py` in `07-documents-vector-db`).

```bash
python tool_calling.py              # tools on
python tool_calling.py --no-tools   # same model, no tools, to compare
python tool_calling.py --raw        # also show exactly what the model sends back
```

## My results

### Without tools (`--no-tools`)
```
What is 1234 * 5678?
Answer: 7007244                      ← wrong (correct is 7,006,652), and stated confidently

What day is it today?
Answer: I don't have access to real-time data, so I can't tell you what day it is.
```

### With tools
```
What is the capital of France?
Answer: The capital of France is Paris.          ← no tool used, correctly

How long are call recordings kept, and how many weeks is that?
  → model asks for search_handbook({"query": "call recordings retention duration"})
  ← tool returns: [recordings-policy.md] # Call recording policy ...
Answer: Call recordings are kept for 90 days.
        That is approximately 13 weeks (since 90 divided by 7 is roughly 12.86).
```

### What the model really sends back (`--raw`)
```
What is 1234 * 5678?
  raw: {"role": "assistant", "content": "", "tool_calls": [{"id": "call_kh0hoq9o",
        "function": {"index": 0, "name": "calculate", "arguments": {"expression": "1234 * 5678"}}}]}
  → model asks for calculate({"expression": "1234 * 5678"})
  ← tool returns: 7006652
  raw: {"role": "assistant", "content": "The result of 1234 * 5678 is 7,006,652."}
```

## What I learned

| Finding | Lesson |
|---|---|
| Without tools, 1234 × 5678 came out as 7,007,244, off by 592, with no warning | Models predict digits like words; exact arithmetic needs a tool |
| With the calculator, the answer was exactly 7,006,652 | The tool did the math; the model only asked for it and wrote the sentence |
| The `--raw` reply has empty `content` and a `tool_calls` field | When the model wants a tool, its whole reply is the request, not an answer |
| "Capital of France?" was answered directly, with no tool | The model decides when a tool is needed, and skipped it correctly |
| For "how many weeks", it searched the handbook but did the 90 ÷ 7 division itself, although the prompt said to use the calculator for any arithmetic | Small models follow instructions loosely and may skip a tool when they think they can manage. The answer was right here, but it isn't guaranteed |
| Without tools, "what day is it?" got an honest "I don't know" | Good behaviour, but a tool turns that refusal into a real answer |

If a tool **must** be used every time, don't rely on the prompt alone: call it from code, use a stronger model, or check the answer with an eval (Lesson 8).

## Why this matters
This is the foundation of agents (Lesson 10) and MCP (Lessons 11–12). MCP is a standard way for a program to publish a list of tools like these and run them when a model asks, so any AI app can use any tool server.
