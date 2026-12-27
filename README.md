# Offline document Q&A
Runs fully on a laptop after the first download. No paid API, no cloud model.

1. Install Python 3.10+ and Ollama (https://ollama.com)
2. `ollama pull qwen2.5:1.5b` and `ollama pull nomic-embed-text`
3. `pip install -r requirements.txt`
4. Save the document as `doc.pdf` in this folder
5. Ask: `python app.py doc.pdf`
6. Test: `python evaluate.py doc.pdf --retrieval bm25`, then `--retrieval embed`
