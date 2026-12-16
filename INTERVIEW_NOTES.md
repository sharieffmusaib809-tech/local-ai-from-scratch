# Interview notes

## What is a vector in AI?
**Short:** "A vector is a list of numbers that represents something, like a word, sentence or image, as a point in a high-dimensional space. Embedding models are trained so similar meanings end up close together, which lets us compare meaning mathematically."

**Longer:** "For example, nomic-embed-text turns a sentence into 768 numbers. 'How do I transfer a call?' and 'Send a caller to another queue' use different words but point in almost the same direction. We measure that with cosine similarity. This powers semantic search and RAG: embed documents once into a vector database, embed the question, find the nearest documents and pass them to the LLM as context."

| Question | Answer |
|---|---|
| What's an embedding? | The vector an embedding model produces for a piece of text. |
| Why cosine and not distance? | Cosine measures direction (meaning) and ignores length. |
| What's a vector database? | Stores embeddings and finds the nearest ones fast with approximate nearest-neighbour indexes (Chroma, pgvector, Qdrant, Pinecone). |
| Do LLMs use vectors internally? | Yes: tokens become vectors, attention mixes them, the output is a vector of scores over the vocabulary. |
| What are the dimensions? | Learned features, not hand-designed, so individual dimensions aren't human-readable. |

## What is RAG and how do you show it?
"RAG is a pattern, not a single file: documents, an embedding model, a vector store, an LLM and orchestration code. I'd demo it live, show the architecture, explain the design decisions, then the code."

## My RAG, in one answer
"I built a RAG system on a local model with Ollama: nomic-embed-text for retrieval and Qwen for generation. I pass the top 3 chunks because retrieval alone ranked the wrong document first and the LLM corrected it. A similarity threshold refuses out-of-scope questions without calling the LLM. I also found that a high similarity score doesn't guarantee the answer is in the chunk, so the system prompt tells the model to admit when the context doesn't contain the answer."

## Temperature
"Temperature controls how adventurous the model is when picking the next token. I use 0–0.3 for RAG, code and tool calls so answers are consistent and grounded; higher for brainstorming. Low temperature means consistent, not correct."

## Ollama vs Qwen
"Ollama is the runtime: it loads models, runs them on the GPU and serves an API. Qwen is the LLM itself, an open-weight model file. Like a JVM running a JAR."
