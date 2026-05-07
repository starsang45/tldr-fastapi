# TL;DR — URL Summarizer with RAG Q&A

TL;DR is a web app that lets you summarize any webpage and ask questions about it. Paste a URL, get a concise summary, and then query across all your saved pages using a RAG (Retrieval-Augmented Generation) pipeline backed by Pinecone.

## How It Works

When you submit a URL, the app scrapes the page using Playwright, summarizes the content with OpenAI, converts the summary into a vector embedding, and stores it in Pinecone. When you ask a question, the app embeds your query, retrieves the most relevant summaries from Pinecone, and generates an answer using OpenAI.

## Tech Stack

**Backend**

- Python 3.12+
- FastAPI
- Playwright (web scraping)
- OpenAI API (summarization + embeddings)
- Pinecone (vector database)

**Frontend**

- React + TypeScript
- Vite

**Evaluation**
- RAGAS (RAG evaluation framework)
- HuggingFace Datasets

## Project Structure

```
tldr-fastapi/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Environment variables
│   ├── routers/
│   │   ├── ingest.py        # POST /api/ingest
│   │   └── query.py         # POST /api/query
│   └── services/
│       ├── scraper.py       # Playwright scraper
│       ├── summarizer.py    # OpenAI summarization
│       ├── embedder.py      # OpenAI embeddings
│       └── vector_store.py  # Pinecone CRUD
├── client/                  # React frontend
├── run.py                   # Server entry point
├── requirements.txt
└── .env
```

## Prerequisites

- Python 3.12+
- Node.js 18+
- OpenAI API key
- Pinecone API key (free Starter plan works fine)

## Setup

**1. Clone the repository**

```bash
git clone https://github.com/your-username/tldr-fastapi.git
cd tldr-fastapi
```

**2. Create a Pinecone index**

Log in to [app.pinecone.io](https://app.pinecone.io), create a new index with the following settings:

- Name: `tldr-rag`
- Dimensions: `1536`
- Metric: `cosine`

**3. Configure environment variables**

Create a `.env` file in the root directory:

```
OPENAI_API_KEY=your-openai-api-key
PINECONE_API_KEY=your-pinecone-api-key
PINECONE_INDEX=tldr-rag
```

**4. Install Python dependencies**

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

**5. Install frontend dependencies**

```bash
cd client
npm install
```

## Running the App

Start the backend server from the root directory:

```bash
python run.py
```

Start the frontend in a separate terminal:

```bash
cd client
npm run dev
```

Open your browser and go to `http://localhost:5173`.

## API Endpoints

| Method | Endpoint      | Description                        |
| ------ | ------------- | ---------------------------------- |
| POST   | `/api/ingest` | Scrape, summarize, and store a URL |
| POST   | `/api/query`  | Ask a question across saved pages  |
| GET    | `/health`     | Health check                       |

**POST /api/ingest**

```json
{ "url": "https://example.com" }
```

**POST /api/query**

```json
{ "question": "What are the main topics covered?" }
```
## Evaluation

RAG pipeline quality was measured using [RAGAS](https://docs.ragas.io/), 
an automated evaluation framework for RAG systems.

### Dataset
- 20 MLB team Wikipedia pages
- 60 questions with ground truth answers (3 per team)
- 240 total evaluation data points

### Results

| Metric | Score |
|---|---|
| Faithfulness | 0.8352 |
| Answer Relevancy | 0.9898 |
| Context Precision | 0.8640 |
| Context Recall | 0.5500 |
| **Average** | **0.8098** |

### How to Run Evaluation
```bash
# Create and activate virtual environment
python -m venv venv_ragas
source venv_ragas/Scripts/activate  # Windows
source venv_ragas/bin/activate       # Mac/Linux

# Install evaluation dependencies
pip install ragas==0.1.21 datasets

# Run evaluation (server must be running)
python eval.py
```
## Notes

- The free Pinecone Starter plan supports up to 2GB of storage, which is enough for hundreds of thousands of summaries.
- The app uses `text-embedding-3-small` for embeddings (1536 dimensions) and `gpt-3.5-turbo` for summarization and Q&A.
- Submitting the same URL twice will overwrite the existing record rather than create a duplicate.
