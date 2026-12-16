"""Lesson 1: see how text is split into tokens.

Run:  python tokens.py   (needs: pip install tiktoken)
"""
import tiktoken

TEXTS = ["Hello world", "Genesys Cloud routing", "नमस्ते", "def foo(x): return x*2"]

for name in ["cl100k_base", "o200k_base"]:      # older vs newer, bigger vocabulary
    enc = tiktoken.get_encoding(name)
    print(f"\n== {name} ==")
    for text in TEXTS:
        ids = enc.encode(text)
        print(len(ids), [enc.decode([i]) for i in ids])
