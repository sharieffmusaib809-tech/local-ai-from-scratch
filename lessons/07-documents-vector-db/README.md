# Lesson 7: Real documents, chunking and a vector database

Lesson 6 used 6 sentences typed into the code. This lesson works like a real RAG system:

1. **Load** real files from a `docs/` folder (`.md`, `.txt` and `.pdf`)
2. **Chunk** them into small pieces
3. **Embed** each chunk and **store** it in a vector database (Chroma) on disk
4. **Ask** questions and get answers that **cite their sources**

The two steps run separately, as in production: **ingest** once when documents change, **ask** as often as you like.

```
ingest.py:  docs/*.md|pdf → load → chunk → embed → Chroma (chroma_db/ folder)
ask.py:     question → embed → Chroma top 3 → guard → prompt with [1] [2] [3] → answer + citations
```

## Files
| File | Job |
|---|---|
| `docs/` | The knowledge base: a fictional contact-center handbook (4 files) |
| `ollama_client.py` | `embed()` and `chat()` helpers, shared by both scripts |
| `ingest.py` | Load, chunk, embed and store |
| `ask.py` | Retrieve, guard, generate with citations |

## Why chunking?
- An embedding is always 768 numbers. Squeeze a whole document into it and the meaning gets blurry; a small chunk keeps it sharp.
- Only the retrieved chunks go into the prompt, so small chunks keep prompts short and focused.
- Too small is also bad: a chunk cut mid-explanation loses context.

This lesson splits on blank lines (paragraphs) and packs paragraphs into chunks of up to 600 characters, so related sentences stay together.

## Why a vector database?
- **Persistence:** vectors are saved to disk, so you don't re-embed every document on every run.
- **Speed at scale:** it uses an index (HNSW) to find nearest neighbours without comparing against every vector.
- **Metadata:** each chunk keeps its source file and chunk number, which is how answers can cite sources.

Chroma returns a **distance**; with cosine, similarity = 1 − distance.

## Run
```bash
pip install chromadb pypdf
python ingest.py
python ask.py
```

To use your own documents, put `.md`, `.txt` or `.pdf` files in `docs/` and run `python ingest.py` again.

## What's on disk
```
chroma_db/
├── chroma.sqlite3     chunk text, IDs, metadata (source file, chunk number)
└── 4f0ab79e-.../      the vector index for the "handbook" collection
```
A vector database is ordinary storage for the text and labels, plus an index for fast similarity search. `chroma_db/` is in `.gitignore`; rebuild it any time with `python ingest.py`.

## My results

`ingest.py`:
```
breaks-and-status.md: 2 chunks
escalations.md: 2 chunks
recordings-policy.md: 2 chunks
transfers.md: 3 chunks

Stored 9 chunks in chroma_db/
```

`ask.py`:
```
How long are call recordings kept?
  [1] 0.852  recordings-policy.md (chunk 0)
  [2] 0.691  recordings-policy.md (chunk 1)
  [3] 0.584  escalations.md (chunk 1)
Answer (384 prompt tokens): Call recordings are kept for 90 days [1].

What should I do if a customer has been transferred twice?
  [1] 0.806  transfers.md (chunk 2)
  [2] 0.748  transfers.md (chunk 1)
  [3] 0.709  transfers.md (chunk 0)
Answer (322 prompt tokens): You should escalate to a supervisor instead of transferring the customer
again [1]. If you must transfer, use a consult transfer to speak to the receiving agent before
handing over the customer [2].

Can I combine my two breaks into one longer break?
  [1] 0.620  breaks-and-status.md (chunk 0)
  [2] 0.508  transfers.md (chunk 2)
  [3] 0.495  recordings-policy.md (chunk 1)
Answer (355 prompt tokens): No, breaks cannot be combined into a single longer break without
supervisor approval [1].

Who can listen to recordings?
  [1] 0.713  recordings-policy.md (chunk 1)
  [2] 0.654  recordings-policy.md (chunk 0)
  [3] 0.536  escalations.md (chunk 1)
Answer (383 prompt tokens): Only supervisors and quality analysts can listen to recordings [1].
Agents can request access to their own recordings through their supervisor for self-review [1].

What is the capital of France?
  [1] 0.467  breaks-and-status.md (chunk 1)
Answer: I don't have that information. (best score below threshold)
```

## What I learned

| Finding | Lesson |
|---|---|
| Recordings question scored 0.852 here vs 0.766 in Lesson 6 | Fuller, paragraph-sized chunks match questions better than single sentences |
| Answer said "90 days" but left out the legal-hold exception | The prompt ("1–3 sentences") controls how complete answers are |
| All top 3 for "transferred twice" came from `transfers.md`, so `escalations.md` never reached the LLM | One document's chunks can crowd out others. Fixes: higher top-k, or diversity search (MMR) |
| The sample docs contradict each other about a customer transferred twice, and the answer repeated it | RAG is only as good as its documents; the fix belongs in the docs, not the code |
| Unrelated chunks at ~0.50 were ignored by the LLM | Passing the top few and letting the LLM choose works |
| Prompts grew to ~320–384 tokens (from ~120 in Lesson 6) | Bigger chunks give more context but cost more tokens |
| Citations like [1] point to a file and chunk | Users can check where each answer came from |

## Next experiments
- Change `MAX_CHARS` to 200 and 2000, re-run `ingest.py`, and compare chunk counts and answers.
- Add a real non-confidential PDF to `docs/`.
- Fix the contradiction in the sample docs and confirm the answer changes.
