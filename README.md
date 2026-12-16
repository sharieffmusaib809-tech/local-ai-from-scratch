# Local AI from scratch

A hands-on learning journey from "how does an LLM actually work?" to a **RAG system that answers questions from documents, running entirely on my own Mac** with no cloud APIs.

The end goal is my own local LLM setup with my own RAG and my own MCP server, understanding every layer along the way. Each lesson has a short explanation, runnable code and **my real results**, including where things went wrong.

> Learning project only. Uses public open-source tools and made-up sample data. No company code, data or internal information.

## What I built so far

A RAG pipeline over a folder of documents, with two local models served by [Ollama](https://ollama.com):

- `nomic-embed-text` turns each chunk of text into 768 numbers (an embedding) for search by meaning
- `qwen3.5:4b` reads the retrieved chunks and writes the answer, citing its sources
- [Chroma](https://www.trychroma.com) stores the chunks and vectors on disk

```mermaid
flowchart LR
    subgraph Ingest["ingest.py (run once)"]
        D[docs/ .md .txt .pdf] --> C[Chunk by paragraph]
        C --> E1[Embed chunks]
        E1 --> V[(Chroma<br/>vector DB)]
    end
    subgraph Ask["ask.py (every question)"]
        Q[Question] --> E2[Embed question]
        E2 --> R[Top 3 chunks]
        V --> R
        R --> G{Best score<br/>below 0.5?}
        G -- yes --> N["I don't have that information"]
        G -- no --> P[Prompt: rules + numbered sources + question]
        P --> L[Local LLM, temperature 0]
        L --> A["Answer with citations [1] [2]"]
    end
```

Example from my run:

```
Ask a question: How long are call recordings kept?
Retrieved:
  [1] 0.852  recordings-policy.md (chunk 0)
  [2] 0.691  recordings-policy.md (chunk 1)
  [3] 0.584  escalations.md (chunk 1)

Answer (384 prompt tokens): Call recordings are kept for 90 days [1].
```

## Lessons

| # | Lesson | What I learned | Code |
|---|---|---|---|
| 1 | [Tokens](lessons/01-tokens) | LLMs read tokens, not words. An LLM is a next-token predictor in a loop. | `tokens.py` |
| 2 | [Sampling and temperature](lessons/02-sampling) | Logits → softmax → probabilities → pick. Temperature, top-k, top-p. | `sampling.py` |
| 3 | [Attention](lessons/03-attention) | How each token takes meaning from earlier tokens. Q, K, V, causal mask, KV cache. | `attention.py` |
| 4 | [Local LLM with Ollama](lessons/04-local-llm-ollama) | Running Qwen locally, quantization, MoE, thinking vs non-thinking, calling the API. | `ollama_chat.py` |
| 5 | [Embeddings and semantic search](lessons/05-embeddings-search) | Vectors, 768 dimensions, cosine similarity, search by meaning. | `semantic_search.py` |
| 6 | [First RAG](lessons/06-rag) | Retrieve → guard → augment → generate. Grounded answers and refusals. | `rag.py` |
| 7 | [Documents and a vector database](lessons/07-documents-vector-db) | Loading files and PDFs, chunking, Chroma, answers with cited sources. | `ingest.py`, `ask.py` |

Also see my [AI cheatsheet](AI_CHEATSHEET.md): quick answers to "what is all this AI stuff?"

## Key results

| Lesson | Experiment | Result |
|---|---|---|
| 1 | Tokens for one greeting | "Hello" = 1 token, "नमस्ते" = 6 tokens |
| 4 | Generation speed, `qwen3.5:4b` on M5 Pro | **~72 tokens/s**, 100% GPU, 4.1 GB in memory |
| 4 | Same answer, thinking on vs off | **1,717 tokens / 24 s** vs **53 tokens / 0.8 s** |
| 4 | Temperature 0 vs 1.5 (name ideas) | Nexus ×3 vs Botch, TalkBot, Nexus |
| 5 | "Can my manager listen to my calls?" | Matched "Supervisors can monitor live calls" (0.729) with no shared words |
| 5 | "Where can I get food?" | Search ranked "Meal status" above the cafeteria: embeddings capture topic, not intent |
| 6 | Same food question through RAG | The LLM read the top 3 and answered with the cafeteria |
| 6 | "How long are recordings kept?" (6 sentences) | Top doc scored 0.766 but had no answer; the model said it didn't know |
| 7 | Same question on real documents | Score rose to **0.852**; answered "90 days [1]" |
| 7 | "Capital of France?" | Best score ~0.46, refused by the 0.5 threshold without calling the LLM |
| 7 | "Customer transferred twice?" | All top 3 came from one file and the sample docs contradicted each other, so the answer did too |

## Project structure

```
local-ai-from-scratch/
├── README.md
├── AI_CHEATSHEET.md
├── requirements.txt
└── lessons/
    ├── 01-tokens/               tokens.py
    ├── 02-sampling/             sampling.py
    ├── 03-attention/            attention.py
    ├── 04-local-llm-ollama/     ollama_chat.py
    ├── 05-embeddings-search/    semantic_search.py
    ├── 06-rag/                  rag.py
    └── 07-documents-vector-db/  ingest.py, ask.py, ollama_client.py, docs/
```

Every lesson folder has its own README with the explanation, how to run it, my output and what I learned.

## Tech stack

| Part | Tool |
|---|---|
| LLM runtime | Ollama (MLX runner on Apple Silicon) |
| Chat model | `qwen3.5:4b` (4-bit, 4.1 GB) |
| Embedding model | `nomic-embed-text` (768 dimensions, 274 MB) |
| Vector database | Chroma, cosine similarity |
| PDF reading | pypdf |
| Language | Python 3, standard library for Lessons 1–6 |

## Setup

Tested on a MacBook Pro (M5 Pro, 48 GB).

```bash
# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Ollama: install the app from https://ollama.com/download, then
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
```

Run the latest RAG:

```bash
cd lessons/07-documents-vector-db
python ingest.py     # build the vector database from docs/
python ask.py        # ask questions
```

## Roadmap

- [x] How LLMs work: tokens, sampling, attention
- [x] Local LLMs with Ollama
- [x] Embeddings and vector search
- [x] First RAG
- [x] Real documents: loading PDFs, chunking, a vector database, citing sources
- [ ] Web chat UI and an evaluation set
- [ ] Tool calling and agents
- [ ] My own MCP server connected to the local LLM
- [ ] Production: evals, observability, guardrails

## Approach

Build first, then open the hood: get each piece working with minimal code and no frameworks, see where it breaks, learn the theory that explains it, then improve it. I used Claude as a tutor and pair programmer throughout; the experiments, results and notes are from my own runs.
