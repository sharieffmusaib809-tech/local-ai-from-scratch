# Lesson 3: Attention

## Key idea
Every token starts with a fixed vector, so "bank" in "river bank" and "money bank" starts the same. **Attention** lets each token look at earlier tokens and mix their meaning into its own vector:

1. **Score**: dot product between the current token and each earlier token
2. **Scale**: divide by √(vector size)
3. **Softmax**: turn scores into weights (same as Lesson 2)
4. **Mix**: new vector = weighted average of the attended vectors

Real models use learned matrices to make three vectors per token:
- **Query**: what am I looking for?
- **Key**: what do I contain?
- **Value**: what do I pass on?

A token can only look backward (**causal mask**), which is why models generate left to right.

## Run
```bash
python attention.py
```

## My results
```
bank alone:      [1.00, 1.00]   ambiguous
the river bank:  [2.17, 0.31]   nature   (river=0.62 weight)
the money bank:  [0.31, 2.17]   finance  (money=0.62 weight)
```

## Toy vs real
| Toy | Real LLM (e.g. Llama 3 8B) |
|---|---|
| 2 dimensions | 4,096 |
| Raw vectors as Q, K, V | Learned Q, K, V matrices |
| 1 attention step | 32 heads per layer |
| 1 layer | 32 layers |

## What I learned
- **Long prompts are expensive**: every token compares with every earlier token, so doubling the length roughly quadruples the attention work.
- **KV cache**: keys and values of earlier tokens are stored so they aren't recomputed. It uses RAM, which matters for local LLMs.
- **RAG works through attention**: retrieved text in the prompt is just more tokens the question attends to.
- **Lost in the middle**: very long contexts get less attention in the middle, so put the most relevant chunks first.
