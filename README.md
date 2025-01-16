# Smart Product Search

An AI-powered retail product search system combining semantic embeddings, FAISS vector search, and LLM-driven response synthesis.

## Architecture

```
User Query
    ↓
FastAPI /query endpoint
    ↓
RetailAgent.run(query)
    ├── Encode query → SentenceTransformers (all-MiniLM-L6-v2)
    ├── FAISS vector search (top-k products)
    ├── Rank by popularity (order_count)
    │
    ├── [Products found] → format context → LLM → natural language answer
    └── [No match]       → SERP web search → LLM → answer
    ↓
Frontend chat UI (typewriter, voice, image upload)
```

## Tech Stack

| Layer | Technology |
|---|---|
| Embeddings | SentenceTransformers `all-MiniLM-L6-v2` |
| Vector index | FAISS (IndexFlatL2) |
| LLM | OpenRouter → GPT-OSS-120B |
| Web search | SERP API (Google) |
| Backend | FastAPI + Uvicorn |
| Data | Pandas (Instacart dataset) |

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

export OPENROUTER_API_KEY="your-key"
export SERP_API_KEY="your-key"

uvicorn main:app --reload
```

Open `http://localhost:8000`

## Data

Retail dataset with 49k+ products across 134 aisles and 21 departments, enriched with purchase-frequency popularity scores from historical order data.

## Features

- Natural language product queries
- Semantic similarity search via FAISS
- LLM response synthesis with product context
- Web search fallback for out-of-catalog questions
- Chat UI with dark/light theme, voice input, image upload, and chat history
