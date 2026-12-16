# Local AI from scratch

A hands-on learning journey from "how does an LLM work?" to a working **RAG system running fully on my own Mac**, with no cloud APIs. The goal is a local LLM with my own RAG and my own MCP server, understanding every layer along the way.

Each lesson has a short explanation, runnable code (Python standard library only up to Lesson 6) and **my real results**.

## What I built so far

A RAG pipeline that answers questions from my own documents, using two local models served by [Ollama](https://ollama.com):

- `nomic-embed-text` turns text into 768-number vectors for semantic search
- `qwen3.5:4b` writes the answers

```mermaid
flowchart LR
    Q[Question] --> E[Embed question]
    D[Documents] --> I[Embed once<br/>store vectors]
    E --> R[Retrieve top 3<br/>cosine similarity]
    I --> R
    R --> G{Best score<br/>below 0.5?}
    G -- yes --> N["I don't have that information"]
    G -- no --> P[Prompt = rules + docs + question]
    P --> L[Local LLM<br/>temperature 0]
    L --> A[Answer]
```

## Lessons

| # | Lesson | What I learned | Code |
|---|---|---|---|
| 1 | [Tokens](lessons/01-tokens) | LLMs read tokens, not words. An LLM is a next-token predictor in a loop. | `tokens.py` |
| 2 | [Sampling and temperature](lessons/02-sampling) | Logits → softmax → probabilities → pick. Temperature, top-k, top-p. | `sampling.py` |
| 3 | [Attention](lessons/03-attention) | How each token takes meaning from earlier tokens. Q, K, V, causal mask, KV cache. | `attention.py` |
| 4 | [Local LLM with Ollama](lessons/04-local-llm-ollama) | Running Qwen locally, quantization, MoE, thinking vs non-thinking, calling the API. | `ollama_chat.py` |
| 5 | [Embeddings and semantic search](lessons/05-embeddings-search) | Vectors, 768 dimensions, cosine similarity, search by meaning. | `semantic_search.py` |
| 6 | [RAG](lessons/06-rag) | Retrieve → guard → augment → generate. Grounded answers and refusals. | `rag.py` |
| 7 | [Documents and a vector database](lessons/07-documents-vector-db) | Loading files and PDFs, chunking, Chroma, answers with cited sources. | `ingest.py`, `ask.py` |

Also see [interview notes](INTERVIEW_NOTES.md).

## Key results

| Experiment | Result |
|---|---|
| Generation speed, `qwen3.5:4b` on M5 Pro | **~72 tokens/s**, 100% GPU, 4.1 GB in memory |
| Same answer, thinking on vs off | **1,717 tokens / 24 s** vs **53 tokens / 0.8 s** |
| Temperature 0 vs 1.5 (name ideas) | Nexus ×3 vs Botch, TalkBot, Nexus |
| "Can my manager listen to my calls?" | Matched "Supervisors can monitor live calls" (0.729), no shared words |
| "Where can I get food?" | Search ranked "Meal status" first; the LLM still answered with the cafeteria |
| "Capital of France?" | Best score 0.463, refused by the 0.5 threshold without calling the LLM |
| "How long are recordings kept?" | Top doc scored 0.766 but had no answer; the model correctly said it didn't know |

## Setup

Tested on a MacBook Pro (M5 Pro, 48 GB).

```bash
# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Ollama (install the app from https://ollama.com/download), then:
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
```

Run any lesson, for example:

```bash
python lessons/06-rag/rag.py
```

## Roadmap

- [x] How LLMs work: tokens, sampling, attention
- [x] Local LLMs with Ollama
- [x] Embeddings and vector search
- [x] First RAG
- [x] Real documents: loading PDFs, chunking, a vector database (Chroma), citing sources
- [ ] Web chat UI and evaluation set
- [ ] Tool calling and agents
- [ ] My own MCP server connected to the local LLM
- [ ] Production: evals, observability, guardrails

## Approach

Build first, then open the hood: get each piece working with minimal code and no frameworks, see where it breaks, learn the theory that explains it, then improve it.
