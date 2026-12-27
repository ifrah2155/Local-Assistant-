"""Run all test questions. Usage: python evaluate.py doc.pdf --retrieval bm25"""
import argparse, csv, subprocess, time
from app import Assistant

args = argparse.ArgumentParser()
args.add_argument("pdf")
args.add_argument("--retrieval", choices=["bm25", "embed"], default="bm25")
a = args.parse_args()
bot = Assistant(a.pdf, a.retrieval)
rows = []
with open("questions.csv", encoding="utf-8") as f:
    for q in csv.DictReader(f):
        start = time.time()
        answer, sources = bot.ask(q["question"])
        rows.append({**q, "answer": answer,
                     "pages": " ".join(str(p) for p, _ in sources),
                     "seconds": round(time.time() - start, 2),
                     "correct (1/0)": "", "made_up (1/0)": ""})
        print(len(rows), q["question"], "->", answer[:80])

with open(f"results_{a.retrieval}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

print("Average seconds:", round(sum(r["seconds"] for r in rows) / len(rows), 2))
print(subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout)  # model memory
