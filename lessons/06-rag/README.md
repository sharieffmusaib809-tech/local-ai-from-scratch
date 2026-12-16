# Lesson 6: My first RAG

**RAG = Retrieval-Augmented Generation**: find relevant documents, add them to the prompt, let the LLM answer from them.

```
Question
  → 1. Index:     embed all documents once (at startup)
  → 2. Retrieve:  embed the question, find the top 3 closest documents
  → 3. Guard:     best score below 0.5? Reply "I don't have that information" and stop
  → 4. Augment:   prompt = system rules + the 3 documents + the question
  → 5. Generate:  the LLM answers from those documents (temperature 0, no thinking)
```

## What RAG physically is here
| Part | What it is |
|---|---|
| Documents | 6 sentences in `rag.py` |
| Embedding model | `nomic-embed-text` via Ollama |
| Vector store | Vectors held in memory while the script runs |
| LLM | `qwen3.5:4b` via Ollama |
| Orchestration | `rag.py`: retrieve → guard → prompt → generate |

## Run
```bash
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
python rag.py
```

## My results
```
Where can I get food?
  0.609  Agents can set their status to Away, Break, or Meal from the presence menu.
  0.604  The cafeteria on floor 3 serves lunch from 12 to 2 pm.
  0.566  IVR flows route callers to the right department using menu choices.
Answer: You can get food at the cafeteria on floor 3, which serves lunch from 12 to 2 pm.

Can my manager listen to my calls?
  0.729  Supervisors can monitor live calls silently or barge in to help an agent.
  0.654  Call recordings are stored and can be searched and exported by supervisors.
Answer: Yes, supervisors can monitor live calls silently or barge in to help an agent ...
        Additionally, call recordings are stored and can be searched by supervisors.

What is the capital of France?
  0.463  IVR flows route callers to the right department using menu choices.
Answer: I don't have that information. (best score below threshold)

How long are call recordings kept?
  0.766  Call recordings are stored and can be searched and exported by supervisors.
Answer: The provided context does not specify how long call recordings are kept ...
        I don't have that information.
```

## What I learned
| Test | Result | Lesson |
|---|---|---|
| Food | Search ranked "Meal status" first; the LLM picked the cafeteria | Pass the **top 3**, not 1: the LLM corrects rough retrieval |
| Manager | Answer combined two documents | RAG can synthesise across chunks |
| France | Refused before calling the LLM | The **threshold guard** blocks out-of-scope questions cheaply |
| Retention | Top doc scored 0.766 but had no answer; model said it didn't know | **A high score means on-topic, not that the answer is there.** The system prompt rule is needed as a second layer |

- The model didn't reply *exactly* with the requested phrase: small models follow instructions loosely, so real systems need **evaluation** across many questions.
- RAG can still hallucinate: the model mixes in training knowledge, wants to be helpful, or gets weak instructions. Clear rules, temperature 0 and testing reduce it.
- Prompts grew to ~120 tokens because retrieved documents are part of the prompt.
