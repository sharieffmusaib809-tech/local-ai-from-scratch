# Lesson 8: A web chat page and an evaluation set

Two things that turn a script into something you can show and trust:

1. **A web chat page**, so the RAG looks like a real app instead of a terminal
2. **An evaluation set**, a fixed list of test questions with expected answers, so every change can be measured instead of guessed

Both reuse Lesson 7's vector database, so run `lessons/07-documents-vector-db/ingest.py` first.

## How the web app works

```
Browser (index.html)
   │  POST /ask  {"question": "..."}
   ▼
app.py  (Python's built-in web server, no framework)
   │  ask(question)
   ▼
rag_core.py  → embed question → Chroma top 3 → guard → Ollama chat
   │
   ▼
JSON back to the browser: answer, sources with scores, prompt tokens
```

Every chat app works like this: a page sends the question to a server, the server runs the AI logic, and JSON comes back.

## Files
| File | Job |
|---|---|
| `rag_core.py` | Lesson 7's RAG as one function, `ask(question)`, used by both the app and the eval |
| `app.py` | Web server: serves the page at `/` and answers at `/ask` |
| `index.html` | The chat page: question box, answers, expandable sources with scores |
| `eval_set.json` | 14 test questions: 11 answerable (with expected source file and key facts) and 3 that should be refused |
| `eval.py` | Runs every test question and scores the results |

## What the eval measures
| Metric | Question it answers |
|---|---|
| Retrieval hit rate | Did search put the right file in the top results? |
| Correct answers | Did the answer contain the expected facts (like "90" for retention)? |
| Correct refusals | Did out-of-scope questions get "I don't have that information"? |
| Average time | How long does each answer take? |

Each expected fact is a list of acceptable words, so "two", "2" or "twice" all count.

## Run
```bash
# Chat page
python app.py            # then open http://localhost:8000

# Evaluation
python eval.py                    # current settings
python eval.py --top-k 5          # try a different top-k
python eval.py --threshold 0.5    # try a different threshold
```

The server only listens on `127.0.0.1`, so the page is reachable from this Mac only.

## My results

### The chat page
```
what is my name
  I don't have that information.
  Stopped by the relevance guard (best score 0.45) · 0.0 s

When should I escalate a refund?
  You should escalate a refund if it is above 500 dollars [1].
  335 prompt tokens · 0.7 s      Sources: [1] 0.769 escalations.md · chunk 0 ...

How long are call recordings kept?
  Call recordings are kept for 90 days [1].
  384 prompt tokens · 4.1 s      Sources: [1] 0.852 recordings-policy.md · chunk 0 ...
```

### The eval

| Run | Retrieval hit rate | Correct answers | Correct refusals | Overall | Avg time |
|---|---|---|---|---|---|
| `--top-k 5` (threshold 0.5) | 11/11 | 11/11 | 3/3 | **14/14** | 1.0 s |
| `--threshold 0.6` (top-k 3) | 11/11 | 11/11 | 3/3 | **14/14** | **0.6 s** |

Top scores per question:
```
Relevant questions:     0.620  0.689  0.702  0.730  0.768  0.769  0.805  0.821  0.834  0.852  0.871
Irrelevant questions:   0.467 (capital of France)  0.503 (laptop password)  0.530 (parental leave)
```

## What I learned

| Finding | Lesson |
|---|---|
| "Laptop password" (0.503) and "parental leave" (0.530) passed the 0.5 guard; the **model** refused them | Two safety layers worked, but the LLM was called when it didn't need to be |
| At threshold 0.6 the **guard** blocked them instantly (0.0 s) and every good question still passed | The best threshold sits in the gap: highest irrelevant score (0.53) < threshold < lowest relevant score (0.62) |
| Top-3 and top-5 both found the right file 11/11 times; top-5 averaged 1.0 s vs 0.6 s | More chunks cost more tokens and time; top-3 is enough for these documents |
| "Can I combine my two breaks?" answered "No, you cannot…" although the doc says *yes, with supervisor approval*, and the eval still passed | Keyword checks are a rough first step; meaning needs a human or an LLM grader |
| Nobody hands you 0.5 or top-k 3 | The model produces the scores; the engineer picks the settings, using the eval as evidence |

Based on this, `rag_core.py` now uses **`THRESHOLD = 0.6`** and **`TOP_K = 3`**.

## Top-k vs chunk size
These are two different settings that are easy to mix up:

| Setting | When it acts | What it controls | Value here |
|---|---|---|---|
| `MAX_CHARS` (Lesson 7 `ingest.py`) | Once, when documents are loaded | How big each chunk is, so how many chunks exist | 600 characters → 9 chunks |
| `TOP_K` (`rag_core.py`) | On every question | How many of those chunks are sent to the LLM | 3 |

Top-k never cuts anything. The question becomes one vector, every stored chunk gets a score, and the best `TOP_K` are sent.

## Next experiments
- Add a few harder questions to `eval_set.json` (questions that need two documents, or tricky wording).
- Grade answers by meaning: ask the LLM "does this answer match the expected answer?" instead of checking keywords.
- Change `MAX_CHARS` in Lesson 7, re-run `ingest.py`, then re-run `eval.py` and compare.
