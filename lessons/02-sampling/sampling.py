"""Lesson 2: how the model turns scores (logits) into a chosen token.

Run:  python sampling.py   (standard library only)
"""
import math, random

# Made-up logits for the prompt "The cat sat on the"
logits = {" mat": 5.0, " floor": 4.0, " sofa": 3.5, " roof": 2.5, " moon": 1.0, " banana": -1.0}

def softmax(logits, temperature=1.0):
    scaled = {t: z / temperature for t, z in logits.items()}
    m = max(scaled.values())                       # subtract max so exp() can't overflow
    exps = {t: math.exp(z - m) for t, z in scaled.items()}
    total = sum(exps.values())
    return {t: e / total for t, e in exps.items()}

def top_k_filter(probs, k=3):
    kept = dict(sorted(probs.items(), key=lambda x: -x[1])[:k])
    total = sum(kept.values())
    return {t: p / total for t, p in kept.items()}

def top_p_filter(probs, p=0.9):
    kept, cum = {}, 0.0
    for t, pr in sorted(probs.items(), key=lambda x: -x[1]):
        kept[t] = pr
        cum += pr
        if cum >= p:
            break
    total = sum(kept.values())
    return {t: pr / total for t, pr in kept.items()}   # rescale to sum to 1

def sample(probs):
    return random.choices(list(probs), weights=list(probs.values()))[0]

for T in [0.2, 1.0, 2.0]:
    probs = softmax(logits, T)
    print(f"\nT={T}: " + ", ".join(f"{t.strip()}={p:.2f}" for t, p in probs.items()))
    print("  top-p 0.9 keeps:", [t.strip() for t in top_p_filter(probs, 0.9)])
    print("  top-k 3 keeps:  ", [t.strip() for t in top_k_filter(probs, 3)])
    picks = [sample(top_p_filter(probs, 0.9)) for _ in range(20)]
    print("  20 samples:", " ".join(p.strip() for p in picks))
