# Lesson 5: Embeddings and semantic search

## Key ideas
- A **vector** is a list of numbers that describes something. Animals as `[size, danger]`: lion `[7, 8]` and tiger `[7, 9]` sit close; mouse `[1, 1]` is far away.
- An **embedding model** turns any text into a vector. `nomic-embed-text` (274 MB) always outputs **exactly 768 numbers**, whether the text is one word or one page.
- Nobody types the numbers. The model's creators trained it on millions of related text pairs so similar meanings get close vectors. On my Mac, it calculates them in milliseconds.
- Always use the **same model** for documents and questions; each model has its own coordinate system.
- Storage: 768 × 4 bytes ≈ **3 KB per chunk** (1M chunks ≈ 3 GB).

## Cosine similarity
One number between −1 and 1 comparing two vectors:
```
cosine(a, b) = (a · b) / (|a| × |b|)
```
Multiply matching numbers, add them up, divide by both lengths. Big numbers in the same places means similar meaning.

Worked example (made-up 3-number vectors):
```
Q  = [0.2, 0.8, 0.1]
D1 = [0.3, 0.7, 0.0]   → 0.62 / (0.831 × 0.762) = 0.98  similar
D2 = [0.9, 0.0, 0.4]   → 0.22 / (0.831 × 0.985) = 0.27  not similar
```

## Run
```bash
ollama pull nomic-embed-text
python semantic_search.py
```

## My results
```
Each text became a vector of 768 numbers
First 5 numbers of doc 1: [-0.011, -0.007, -0.182, -0.02, 0.093]

How do I send a caller to another team?
  0.630  To move a live interaction to a different queue, use the blind or consult transfer option.
  0.627  IVR flows route callers to the right department using menu choices.

Can my manager listen to my calls?
  0.729  Supervisors can monitor live calls silently or barge in to help an agent.
  0.654  Call recordings are stored and can be searched and exported by supervisors.

Where can I get food?
  0.609  Agents can set their status to Away, Break, or Meal from the presence menu.
  0.604  The cafeteria on floor 3 serves lunch from 12 to 2 pm.

What is the capital of France?
  0.463  IVR flows route callers to the right department using menu choices.
```

## What I learned
- "Manager" matched "supervisors" with no shared words: search by meaning works.
- Close scores (0.630 vs 0.627) mean the search can't clearly separate the two, so don't trust only the top result.
- **Embeddings capture topic, not always intent**: "food" ranked "Meal status" above the cafeteria.
- Unrelated text still scores about 0.45 with this model, so a cutoff around **0.5** separates relevant from irrelevant.
- Fixes: retrieve the **top few** results, use a **threshold** chosen by testing, and add a **reranker** in production.
