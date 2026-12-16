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
