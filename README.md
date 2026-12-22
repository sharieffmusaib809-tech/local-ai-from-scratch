# Local AI from scratch

A hands-on learning journey from "how does an LLM actually work?" to a **chat assistant that answers questions from documents, running entirely on my own Mac** with no cloud services.

It's written for people who are new to AI. Every lesson explains the idea in plain words, has small runnable code, and shows **my real results**, including where things went wrong.

> Learning project only. Uses public open-source tools and made-up sample data. No company code, data or internal information.

---

## New to AI? Start here

**An LLM (large language model)** is the technology behind ChatGPT and Claude. Underneath, it does one simple thing: given some text, it predicts the next word (more precisely, the next *token*), adds it, and repeats. A 100-word answer is that step repeated about 130 times.

**The problem:** an LLM only knows what it saw during training. It doesn't know your company's handbook, and when it doesn't know, it can confidently make things up.

**The fix is RAG (retrieval-augmented generation)**, which works like an open-book exam:

1. **Find** the pages of your documents that relate to the question
2. **Give** those pages to the LLM together with the question
3. **Answer** using only those pages, and say which page each fact came from

**Why "local"?** Everything here runs on a laptop: the models, the database and the app. Nothing is sent to the internet, it costs nothing per question, and you can see every step.

For one-line definitions of every term (token, embedding, vector, threshold, top-k, eval…), see the [AI cheatsheet](AI_CHEATSHEET.md).

---

## What I built: the Handbook assistant

A chat page that answers questions about a (fictional) contact-center handbook, with sources for every answer and a refusal when the answer isn't in the documents.

```
You:        How long are call recordings kept?
Assistant:  Call recordings are kept for 90 days [1].
            Sources: [1] 0.852 recordings-policy.md · chunk 0

You:        When should I escalate a refund?
Assistant:  You should escalate a refund if it is above 500 dollars [1].
            Sources: [1] 0.769 escalations.md · chunk 0

You:        What is my name?
Assistant:  I don't have that information.
            Stopped by the relevance guard (best score 0.45)
```

It passes **14 out of 14** questions in its test set (the "eval"): 11 it should answer and 3 it should refuse.

### How it works

```mermaid
flowchart LR
    subgraph Prepare["1. Prepare documents (once)"]
        D[Handbook files<br/>.md .txt .pdf] --> C[Cut into<br/>paragraph chunks]
        C --> E1[Turn each chunk<br/>into 768 numbers]
        E1 --> V[(Vector database<br/>Chroma)]
    end
    subgraph Answer["2. Answer a question (every time)"]
        B[Chat page] --> Q[Question]
        Q --> E2[Turn question<br/>into 768 numbers]
        E2 --> R[Find the 3 closest<br/>chunks]
        V --> R
        R --> G{Close enough?<br/>score ≥ 0.6}
        G -- no --> N["I don't have that information"]
        G -- yes --> L[Local LLM reads<br/>the 3 chunks]
        L --> A["Answer with sources [1] [2]"]
        A --> B
        N --> B
    end
```

| Piece | What it is | Tool |
|---|---|---|
| Embedding model | Turns text into 768 numbers that capture its meaning, so similar meanings get similar numbers | `nomic-embed-text` |
| Vector database | Stores the chunks and their numbers, and finds the closest ones fast | Chroma |
| LLM | Reads the chosen chunks and writes the answer | `qwen3.5:4b` |
| Model runner | Runs both models on the Mac and gives them an API | Ollama |
| App | A small web server and chat page | Python standard library + HTML |

---

## Try it yourself, step by step

Tested on a MacBook Pro (Apple M5 Pro, 48 GB). Any Apple Silicon Mac with 16 GB or more should work.

**1. Install Ollama** (runs the AI models locally): download it from [ollama.com/download](https://ollama.com/download) and open it.

**2. Download the two models** (a few GB in total):
```bash
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
```

**3. Get the code and set up Python:**
```bash
git clone https://github.com/sharieffmusaib809-tech/local-ai-from-scratch.git
cd local-ai-from-scratch
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**4. Build the document database** (once):
```bash
cd lessons/07-documents-vector-db
python ingest.py
```
You should see `Stored 9 chunks in chroma_db/`.

**5. Start the chat page:**
```bash
cd ../08-web-ui-and-evals
python app.py
```
Open **http://localhost:8000** and ask a question. Press Ctrl+C in the terminal to stop.

**6. Run the test set:**
```bash
python eval.py
```

### If something goes wrong
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'chromadb'` | Activate the environment: `source .venv/bin/activate` |
| `Connection refused` on port 11434 | Ollama isn't running. Open the Ollama app |
| `ollama ps` shows nothing | Normal: models unload after ~5 idle minutes and reload on the next question |
| An error saying the collection `handbook` doesn't exist | Run step 4 (`ingest.py`) first |
| Answers are slow the first time | The model is loading into memory; later answers take about 1 second |

---

## The learning path

Each lesson builds on the previous one. Lessons 1–3 explain how an LLM works inside; 4–8 build the assistant piece by piece; 9 onwards gives the model tools, leading to agents and MCP.

| # | Lesson | What you'll understand | What you build |
|---|---|---|---|
| 1 | [Tokens](lessons/01-tokens) | Models read tokens, not words; why non-English text costs more | See any text split into tokens |
| 2 | [Sampling and temperature](lessons/02-sampling) | How the model picks the next word, and what "temperature" changes | A word picker you can make calm or adventurous |
| 3 | [Attention](lessons/03-attention) | How a word takes meaning from the words before it | A toy attention step ("river bank" vs "money bank") |
| 4 | [Running an LLM locally](lessons/04-local-llm-ollama) | Ollama vs Qwen, model sizes, why "thinking" is slower | Calling a local model from Python |
| 5 | [Embeddings and search by meaning](lessons/05-embeddings-search) | Vectors, 768 numbers, cosine similarity | Search that finds "supervisors" when you type "manager" |
| 6 | [First RAG](lessons/06-rag) | Retrieve, guard, add to prompt, answer | A question-answering bot over 6 sentences |
| 7 | [Real documents and a vector database](lessons/07-documents-vector-db) | Chunking, Chroma, citing sources | RAG over real files, with sources |
| 8 | [Chat page and evaluation](lessons/08-web-ui-and-evals) | How chat apps work; testing AI with an eval set; choosing settings from evidence | The Handbook assistant and a 14-question test set |
| 9 | [Tool calling](lessons/09-tool-calling) | How a model "uses" tools: it writes a request, your code runs the function | A model with a clock, a safe calculator and handbook search |
| 10 | [Agents](lessons/10-agents) | How a model works through a multi-step task on its own; who decides what; why guardrails belong in code | A ticket-triage agent that checks the handbook, reads tickets and writes a report with your approval |
| 11 | [Building an MCP server](lessons/11-mcp-server) | What MCP is in practice (a protocol, not AI); host, client and server; where MCP sits; how it differs from built-in tools | An MCP server written by hand and again with the official SDK, plus clients to test both |

Every lesson folder has its own README with the explanation, how to run it, my output and what I learned.

---

## Key results

| Lesson | Experiment | Result |
|---|---|---|
| 1 | Tokens for one greeting | "Hello" = 1 token, "नमस्ते" = 6 tokens |
| 4 | Temperature 0 vs 1.5 (name ideas) | Nexus ×3 vs Botch, TalkBot, Nexus |
| 4 | Generation speed, `qwen3.5:4b` | **~72 tokens/s**, 100% GPU, 4.1 GB in memory |
| 4 | Same answer, thinking on vs off | **1,717 tokens / 24 s** vs **53 tokens / 0.8 s** |
| 5 | "Can my manager listen to my calls?" | Matched "Supervisors can monitor live calls" (0.729) with no shared words |
| 5 | "Where can I get food?" | Search ranked "Meal status" above the cafeteria: embeddings capture topic, not intent |
| 6 | Same question through RAG | The LLM read the top 3 and answered with the cafeteria |
| 6 | "How long are recordings kept?" (6 sentences) | Top match scored 0.766 but had no answer; the model said it didn't know |
| 7 | Same question on real documents | Score rose to **0.852**; answered "90 days [1]" |
| 7 | "Customer transferred twice?" | All top 3 came from one file, and contradictory sample docs gave a contradictory answer |
| 8 | Eval with top-k 5 / threshold 0.5, and top-k 3 / threshold 0.6 | Both **14/14**; at 0.6 the guard blocked out-of-scope questions instantly instead of calling the LLM |
| 8 | Choosing the threshold | Irrelevant questions scored up to 0.53, relevant ones at least 0.62, so 0.6 sits in the gap |
| 9 | 1234 × 5678 without vs with tools | **7,007,244** (wrong, stated confidently) vs **7,006,652** (correct, via the calculator tool) |
| 9 | "How many weeks are 90 days?" | The model searched the handbook but skipped the calculator and divided by itself: small models follow tool instructions loosely |
| 10 | Agent: which tickets need escalating? | Correct (3 of 3, closed ticket ignored) in 3 steps and 7 tool calls, but **4,023 tokens** vs ~300 for one question |
| 10 | Same report task, run twice | First run correct; second run wrongly skipped T-1001, after only the time in the input changed |
| 10 | Refusing the agent's save | It kept retrying ("I apologize for the error"), so refusals are now enforced in code |
| 11 | Running my MCP server | ~78 MB of memory, 0% CPU while waiting, no model loaded: an MCP server is ordinary code with no GPU |
| 11 | Official SDK client → my hand-written server | Same tools and answers; the client tried the newest protocol version, then fell back to the older handshake my server supports |
| 11 | Added a tool to the server only | The unchanged client discovered and called it (`count_open_tickets` → 5): write once, every app sees it |

---

## Project structure

```
local-ai-from-scratch/
├── README.md               ← you are here
├── AI_CHEATSHEET.md        ← plain answers to "what is all this AI stuff?"
├── requirements.txt
└── lessons/
    ├── 01-tokens/               tokens.py
    ├── 02-sampling/             sampling.py
    ├── 03-attention/            attention.py
    ├── 04-local-llm-ollama/     ollama_chat.py
    ├── 05-embeddings-search/    semantic_search.py
    ├── 06-rag/                  rag.py
    ├── 07-documents-vector-db/  ingest.py, ask.py, ollama_client.py, docs/
    ├── 08-web-ui-and-evals/     app.py, index.html, rag_core.py, eval.py, eval_set.json
    ├── 09-tool-calling/         tools.py, tool_calling.py
    ├── 10-agents/               agent.py, agent_tools.py, tickets.json
    └── 11-mcp-server/           mcp_server_raw.py, mcp_client_raw.py, mcp_server.py, mcp_client.py, shared_tools.py
```

## Tech stack

| Part | Tool |
|---|---|
| Model runner | Ollama (MLX runner on Apple Silicon) |
| Chat model | `qwen3.5:4b` (4-bit, 4.1 GB) |
| Embedding model | `nomic-embed-text` (768 dimensions, 274 MB) |
| Vector database | Chroma, cosine similarity |
| PDF reading | pypdf |
| Web app | Python's built-in `http.server` and plain HTML/JavaScript |
| MCP | Hand-written JSON-RPC server, and the official `mcp` Python SDK |
| Language | Python 3 |

## Roadmap

- [x] How LLMs work: tokens, sampling, attention
- [x] Running LLMs locally with Ollama
- [x] Embeddings and search by meaning
- [x] First RAG
- [x] Real documents, chunking, a vector database, cited sources
- [x] Web chat page and an evaluation set
- [x] Tool calling
- [x] Agents
- [x] My own MCP server
- [ ] Connect the local LLM to my MCP server
- [ ] Production: better evals, observability, guardrails

## Approach

Build first, then open the hood: get each piece working with minimal code and no frameworks, see where it breaks, learn the theory that explains it, then improve it and measure the result. I used Claude as a tutor and pair programmer throughout; the experiments, results and notes are from my own runs.
