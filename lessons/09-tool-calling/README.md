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

## Why this matters
This is the foundation of agents (Lesson 10) and MCP (Lessons 11–12). MCP is a standard way for a program to publish a list of tools like these and run them when a model asks, so any AI app can use any tool server.
