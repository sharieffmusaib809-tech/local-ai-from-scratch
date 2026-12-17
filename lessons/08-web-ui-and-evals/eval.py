"""Lesson 8, part 2: measure the RAG with a fixed set of test questions.

Run:  python eval.py
Try settings:  python eval.py --top-k 5 --threshold 0.55
"""
import argparse, json, time
from pathlib import Path
import rag_core

parser = argparse.ArgumentParser()
parser.add_argument("--top-k", type=int, default=rag_core.TOP_K)
parser.add_argument("--threshold", type=float, default=rag_core.THRESHOLD)
args = parser.parse_args()

cases = json.loads((Path(__file__).parent / "eval_set.json").read_text())
print(f"Running {len(cases)} test questions with top_k={args.top_k}, threshold={args.threshold}\n")

results = []
for c in cases:
    start = time.time()
    r = rag_core.ask(c["question"], top_k=args.top_k, threshold=args.threshold)
    secs = time.time() - start
    answer = r["answer"].lower()
    found = [s["source"] for s in r["sources"]]

    if c["should_answer"]:
        retrieval_ok = c["source"] in found                     # did search find the right file?
        answer_ok = (not r["refused"]) and all(                 # does the answer contain the facts?
            any(word.lower() in answer for word in group) for group in c["must_contain"])
    else:
        retrieval_ok = None                                     # nothing to find
        answer_ok = r["refused"]                                # it should refuse

    results.append({**c, "answer": r["answer"], "top_score": r["sources"][0]["score"],
                    "guard": r["guard"], "retrieval_ok": retrieval_ok, "answer_ok": answer_ok, "secs": secs})
    mark = "PASS" if answer_ok else "FAIL"
    print(f"{mark}  {r['sources'][0]['score']:.3f}  {secs:4.1f}s  {c['question']}")

answerable = [r for r in results if r["should_answer"]]
unanswerable = [r for r in results if not r["should_answer"]]
print("\n--- Summary ---")
print(f"Retrieval hit rate:   {sum(r['retrieval_ok'] for r in answerable)}/{len(answerable)}  (right file in the top {args.top_k})")
print(f"Correct answers:      {sum(r['answer_ok'] for r in answerable)}/{len(answerable)}")
print(f"Correct refusals:     {sum(r['answer_ok'] for r in unanswerable)}/{len(unanswerable)}")
print(f"Overall:              {sum(r['answer_ok'] for r in results)}/{len(results)}")
print(f"Average time:         {sum(r['secs'] for r in results) / len(results):.1f}s per question")

failures = [r for r in results if not r["answer_ok"]]
if failures:
    print("\n--- Failures ---")
    for r in failures:
        why = ("search missed the right file" if r["retrieval_ok"] is False
               else "should have refused" if not r["should_answer"]
               else "answer missing expected facts or refused")
        print(f"\nQ: {r['question']}\n   Why: {why}\n   Answer: {r['answer']}")
