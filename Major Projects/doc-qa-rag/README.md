# Document Q&A Assistant (RAG)

End-to-end Retrieval-Augmented Generation pipeline: upload documents, ask questions,
get answers grounded in the documents with source citations.

**Stack:** Python · FastAPI · LangChain (text splitters) · ChromaDB · sentence-transformers / OpenAI embeddings · Anthropic or OpenAI LLM

## Architecture

```
Upload ─► Loader (txt/md/pdf) ─► Chunker (800 chars, 150 overlap) ─► Embeddings ─► ChromaDB
                                                                                      │
Question ─► Embed query ─► Top-k similarity search ─► Similarity threshold ─► LLM ◄──┘
                                    (cosine)           (refuse if too low)   system prompt
                                                                             + few-shot
                                                       ─► Answer + [n] citations + sources
```

### How hallucination is reduced
1. **System prompt** restricts the model to the provided context and requires `[n]` citations.
2. **Few-shot examples** show a cited answer *and* a refusal when context is insufficient.
3. **Similarity threshold** (`MIN_SIMILARITY`): if nothing relevant is retrieved, the LLM is never called.
4. **temperature=0** for deterministic, conservative output.
5. The API returns `grounded` and per-source `cited` flags so clients can show or verify evidence.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # add your ANTHROPIC_API_KEY (or OpenAI)
uvicorn app.main:app --reload
```
Interactive docs: http://localhost:8000/docs

## Usage

```bash
# Upload
curl -F "file=@data/sample_docs/company_policy.md" http://localhost:8000/documents

# Ask
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "How many vacation days can I carry over?"}'

# Out-of-scope question -> refuses instead of hallucinating
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "What is the stock option policy?"}'
```

Example response:
```json
{
  "answer": "You can carry over up to 10 unused vacation days into the next year [1].",
  "grounded": true,
  "sources": [{"id": 1, "source": "company_policy.md", "page": null, "similarity": 0.71, "cited": true, "snippet": "..."}]
}
```

## Endpoints
| Method | Path | Description |
|---|---|---|
| POST | `/documents` | Upload & index a .txt/.md/.pdf |
| GET | `/documents` | List indexed documents |
| DELETE | `/documents/{doc_id}` | Remove a document |
| POST | `/ask` | Ask a question (optional `top_k`, `doc_ids` filter) |
| GET | `/health` | Health check |

## Tests
```bash
pytest -q     # runs offline with fake embedder/LLM
```

## Docker
```bash
docker build -t doc-qa . && docker run -p 8000:8000 --env-file .env doc-qa
```

## Ideas to extend
Streaming responses, hybrid BM25 + vector search, a reranker, conversation memory,
evaluation set (faithfulness / answer relevance with RAGAS), a simple web UI.
