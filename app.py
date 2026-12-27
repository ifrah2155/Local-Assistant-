"""Offline document Q&A. Usage: python app.py doc.pdf [--retrieval bm25|embed]"""
import argparse, re
import ollama
from pypdf import PdfReader
from rank_bm25 import BM25Okapi

LLM = "qwen2.5:1.5b"           # about 1.5 billion parameters (limit is 4B)
EMBEDDER = "nomic-embed-text"  # used only with --retrieval embed
NOT_FOUND = "Not found in the document."

def words(text):
    return re.findall(r"\w+", text.lower())

def load_chunks(path, size=180, overlap=40):
    """Cut each page into small overlapping pieces, remembering the page number."""
    chunks = []
    for page_no, page in enumerate(PdfReader(path).pages, start=1):
        w = (page.extract_text() or "").split()
        for i in range(0, len(w), size - overlap):
            chunks.append((page_no, " ".join(w[i:i + size])))
    return chunks

def embed(text):
    return ollama.embeddings(model=EMBEDDER, prompt=text)["embedding"]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / ((sum(x * x for x in a) ** 0.5) * (sum(y * y for y in b) ** 0.5))

class Assistant:
    def __init__(self, path, retrieval="bm25"):
        self.chunks = load_chunks(path)
        self.retrieval = retrieval
        if retrieval == "bm25":
            self.index = BM25Okapi([words(t) for _, t in self.chunks])
        else:
            self.vectors = [embed("search_document: " + t) for _, t in self.chunks]

    def search(self, question, k=4):
        if self.retrieval == "bm25":
            scores = self.index.get_scores(words(question))
        else:
            q = embed("search_query: " + question)
            scores = [cosine(q, v) for v in self.vectors]
        best = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [self.chunks[i] for i in best]

    def ask(self, question):
        sources = self.search(question)
        context = "\n\n".join(f"[Page {p}] {t}" for p, t in sources)
        prompt = (
            "Answer the question using only the passages below. "
            f"If the answer is not in them, reply exactly: {NOT_FOUND}\n\n"
            f"{context}\n\nQuestion: {question}\nAnswer:"
        )
        reply = ollama.generate(model=LLM, prompt=prompt,
                                options={"temperature": 0, "num_ctx": 4096})
        return reply["response"].strip(), sources

if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("pdf")
    args.add_argument("--retrieval", choices=["bm25", "embed"], default="bm25")
    a = args.parse_args()
    bot = Assistant(a.pdf, a.retrieval)
    while True:
        question = input("\nQuestion (blank to quit): ").strip()
        if not question:
            break
        answer, sources = bot.ask(question)
        print("\n" + answer)
        for page, text in sources:
            print(f"  Source, PDF page {page}: {text[:200]}...")
