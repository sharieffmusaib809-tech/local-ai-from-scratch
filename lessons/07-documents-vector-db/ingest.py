"""Lesson 7, part 1: load documents, split them into chunks, embed them,
and store them in a Chroma vector database on disk.

Run once (and again whenever the documents change):  python ingest.py
"""
from pathlib import Path
import chromadb
from pypdf import PdfReader
from ollama_client import embed

DOCS_DIR = Path(__file__).parent / "docs"
DB_DIR = Path(__file__).parent / "chroma_db"
MAX_CHARS = 600        # chunk size limit, roughly 100-150 tokens

def load_text(path):
    """Read .md, .txt or .pdf files as plain text."""
    if path.suffix.lower() == ".pdf":
        return "\n\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")

def chunk(text, max_chars=MAX_CHARS):
    """Split on blank lines (paragraphs), then pack paragraphs into chunks
    up to max_chars, so related sentences stay together."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for p in paragraphs:
        if current and len(current) + len(p) > max_chars:
            chunks.append(current)
            current = ""
        current = f"{current}\n\n{p}" if current else p
    if current:
        chunks.append(current)
    return chunks

# 1. Load and chunk every document
ids, texts, metas = [], [], []
for path in sorted(DOCS_DIR.iterdir()):
    if path.suffix.lower() not in {".md", ".txt", ".pdf"}:
        continue
    pieces = chunk(load_text(path))
    print(f"{path.name}: {len(pieces)} chunks")
    for i, piece in enumerate(pieces):
        ids.append(f"{path.name}#{i}")
        texts.append(piece)
        metas.append({"source": path.name, "chunk": i})

# 2. Embed all chunks (same prefix rule as Lesson 5)
vectors = embed(["search_document: " + t for t in texts])

# 3. Store in Chroma. Delete the old collection first so re-running starts clean.
client = chromadb.PersistentClient(path=str(DB_DIR))
try:
    client.delete_collection("handbook")
except Exception:
    pass
collection = client.create_collection("handbook", metadata={"hnsw:space": "cosine"})
collection.add(ids=ids, documents=texts, metadatas=metas, embeddings=vectors)

print(f"\nStored {collection.count()} chunks in {DB_DIR.name}/")
