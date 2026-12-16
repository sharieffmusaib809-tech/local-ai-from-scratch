"""Lesson 3: a toy attention step. Watch "bank" take meaning from context.

Run:  python attention.py   (standard library only)
"""
import math

# Toy 2-D embeddings. Dimension 0 = "nature", dimension 1 = "finance"
emb = {
    "the":   [0.0, 0.0],
    "river": [3.0, 0.0],
    "money": [0.0, 3.0],
    "bank":  [1.0, 1.0],   # ambiguous on its own
}

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def softmax(xs):
    m = max(xs)
    e = [math.exp(x - m) for x in xs]
    s = sum(e)
    return [v / s for v in e]

def attention(tokens):
    vecs = [emb[t] for t in tokens]
    d = len(vecs[0])
    results = []
    for i, q in enumerate(vecs):              # each token takes a turn as the "query"
        visible = vecs[: i + 1]               # causal mask: can only look back
        scores = [dot(q, k) / math.sqrt(d) for k in visible]
        weights = softmax(scores)             # same softmax as Lesson 2
        out = [sum(w * v[j] for w, v in zip(weights, visible)) for j in range(d)]
        results.append((tokens[i], weights, out))
    return results

for sentence in (["the", "river", "bank"], ["the", "money", "bank"]):
    print("\nSentence:", " ".join(sentence))
    for tok, weights, out in attention(sentence):
        w = ", ".join(f"{sentence[j]}={x:.2f}" for j, x in enumerate(weights))
        print(f"  {tok:6s} looks at -> {w:32s} new vector = [{out[0]:.2f}, {out[1]:.2f}]")
