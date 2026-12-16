# Lesson 1: Tokens

## Key idea
**An LLM is a function that predicts the next token.** It runs in a loop:

```
text → tokens → token IDs → vectors → transformer layers → scores → pick one token → append → repeat
```

Chat, RAG, tool calling and MCP are all ordinary software built around this loop:

- **RAG**: code finds relevant documents and pastes them into the input tokens.
- **Tool calling**: the model writes text like `{"tool": "get_weather"}`; code runs it and pastes the result back.
- **MCP**: a standard protocol for how code discovers and calls those tools.

## Tokens
- A tokenizer splits text into pieces from a fixed vocabulary (~32k–200k entries). Each piece has an ID.
- In English, 1 token ≈ ¾ of a word. Context size, cost and speed are all measured in tokens.
- Tokenizers work on raw bytes, so any input can be encoded (emoji, any language).

## Run
```bash
pip install tiktoken
python tokens.py
```

## My results (`cl100k_base`)
```
2 ['Hello', ' world']
5 ['Gen', 'es', 'ys', ' Cloud', ' routing']
6 ['न', 'म', 'स', '्', '', 'े']
8 ['def', ' foo', '(x', '):', ' return', ' x', '*', '2']
```

## What I learned
- Common English words are one token, and the leading space is part of the token.
- Rare words like "Genesys" get split into pieces. That's why LLMs struggle to count letters.
- Hindi took 6 tokens for one word vs 1 for "Hello": the vocabulary was learned mostly from English. Non-English text costs more, fills the context faster and generates slower.
- The blank token is part of one character's UTF-8 bytes (a Devanagari character is 3 bytes).
- Code splits on syntax: `(x` and `):` are tokens because they're common.
