# Evaluation report
Model: qwen2.5:1.5b (Ollama). Change tested: retrieval, BM25 to nomic-embed-text embeddings.

| Measure | Before (BM25) | After (embeddings) |
|---|---|---|
| Accuracy | 15/25 (60%) | 15/25 (60%) |
| Easy | 9/10 | 8/10 |
| Hard | 2/10 | 2/10 |
| Absent | 4/5 | 5/5 |
| Made-up answers | 8/25 | 7/25 |

Response time: about 5-7 s for a new question and 2-3 s for a repeat, observed by hand (not logged per question).
Memory: Ollama used 1,427.7 MB in Windows Task Manager (one reading; excludes Python).
Method: questions were asked one at a time in app.py; answers in the result files are summarised and hand-marked.

## Three worst failures
1. BM25 named a textbook author as the assigned faculty. Fix: tell the model that book authors are not staff, and refuse when the passage does not state the fact.
2. Computer Networks textbooks: both methods gave deep learning books. Fix: split the PDF by course so a book list stays with its course title.
3. First module of the AI course: one run said Calculus, the other cosmology. Fix: tag every passage with its course code and filter by course.

## What I learned
Embeddings did not raise overall accuracy. They found the course code and the credit split, but lost other answers. Table and course-wise splitting is the next step.

## One-page note
Tools: Claude (starter code, drafting questions, help with marking and report, university scoring, pitch script), Ollama, qwen2.5:1.5b, nomic-embed-text, pypdf, rank-bm25, Firecrawl and web search.
Time spent: ___ hours.
Week one: course-wise and table-aware splitting; combine BM25 with embeddings; log time per question; a simple screen for non-technical staff.
