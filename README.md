# RepoRAG

RepoRAG is a web application for exploring public GitHub repositories with retrieval-augmented generation (RAG). It indexes repository files, stores Gemini embeddings in Pinecone, and uses a Groq-hosted language model to answer questions with source references.

## Features

- Index a public GitHub repository and monitor indexing progress.
- Ask questions about indexed code and documentation.
- Return relevant source files, line ranges, and relevance scores with answers.
- Render Mermaid diagrams included in generated answers.
- Sign in with email/password or Google using Firebase Authentication.

## Technology

| Area | Technologies |
| --- | --- |
| Web client | React 19, Vite, Tailwind CSS 4 |
| Authentication | Firebase Authentication |
| API | FastAPI, Pydantic, Uvicorn |
| Repository ingestion | GitPython, LlamaIndex |
| Embeddings | Google Gemini REST API (`gemini-embedding-001`, 3,072 dimensions) |
| Vector storage | Pinecone |
| Answer generation | Groq |

## Architecture

```text
Browser (React/Firebase Auth)
  ├─ POST /index_repo → FastAPI background task
  │                       ├─ clone public GitHub repository
  │                       ├─ read and chunk supported source/documentation files
  │                       ├─ generate Gemini embeddings
  │                       └─ store vectors and metadata in Pinecone
  ├─ GET /progress → indexing status
  └─ POST /chat → Pinecone retrieval and metadata filtering
                       └─ Groq response with source references
```

The deployed chat/indexing flow uses the server-side Pinecone index. The client also contains an IndexedDB/Transformers.js prototype (`HybridDemo` and related services), but it is not connected to the primary application routes. The current backend retrieval path performs vector retrieval, metadata filtering, and heuristic reranking; its BM25/RRF helper methods are not currently part of that path.

## Requirements

- Python 3.10.12 (see `.python-version`)
- Node.js 20.19+ or 22.12+
- npm
- API credentials for Groq, Google Gemini, and Pinecone
- Firebase project configuration for authentication

## Local setup

### 1. Configure the backend

```powershell
cd server
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set the following values in `server/.env` (do not commit this file):

```dotenv
GROQ_API_KEY=replace_with_your_groq_key
GROQ_MODEL=openai/gpt-oss-120b
GOOGLE_API_KEY=replace_with_your_google_key
PINECONE_API_KEY=replace_with_your_pinecone_key
PINECONE_INDEX_NAME=reporag-gemini
PORT=8000
```

`GEMINI_API_KEY` is also accepted by the embedding implementation as an alternative to `GOOGLE_API_KEY`. The Pinecone index must use 3,072 dimensions and a compatible metric; the backend creates the configured index if it does not exist.

Start the API from the `server` directory:

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

The API's interactive documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Configure and run the client

In another terminal:

```powershell
cd client
npm ci
Copy-Item .env.example .env.local
```

Set `VITE_API_URL=http://127.0.0.1:8000` in `client/.env.local`, then start Vite:

```powershell
npm run dev
```

Open the URL printed by Vite (normally `http://localhost:5173`). Firebase web configuration is currently defined in `client/src/firebase.js`; those values are client-visible by design. Restrict the Firebase API key to the intended web origins and configure Firebase Authentication and security rules in the Firebase console.

## API overview

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Basic service status |
| `GET` | `/health` | Service and required environment configuration status |
| `POST` | `/index_repo` | Start repository indexing in a background task |
| `GET` | `/progress` | Read current/most recent indexing status |
| `POST` | `/chat` | Ask a question about the current Pinecone index |
| `POST` | `/api/clone-and-chunk` | Prototype endpoint returning chunks for browser-side indexing |
| `POST` | `/api/generate` | Prototype LLM gateway for supplied context |

Request schemas and interactive examples are available through FastAPI's `/docs` endpoint. The hybrid prototype's `/api/clone-and-chunk` and `/api/generate` routes do not provide the primary user interface's end-to-end local-vector workflow.

## Data and deployment notes

- There is no relational database or local persistent database schema. Indexed vectors are stored in Pinecone; the client prototype uses IndexedDB.
- The backend currently targets one configured Pinecone index. Indexing clears that index before writing new repository data, so indexing another repository replaces the current contents. This is not a multi-user or per-repository-isolated design.
- Firebase protects client routes only; the API does not currently verify Firebase ID tokens. Do not treat the frontend login screen as backend authorization.
- The backend clones public GitHub repositories and performs embedding/LLM calls using your configured provider credentials. Review API authentication, quotas, and repository-size limits before making a deployment public.
- Use a long-running Python host such as Railway or Render for repository indexing. Vercel serverless limits may interrupt indexing tasks.

See [DEPLOYMENT.md](./DEPLOYMENT.md) for deployment guidance and [TESTING_GUIDE.md](./TESTING_GUIDE.md) for verification steps.

## Screenshots

Screenshots are not included yet. Add screenshots of the login screen, indexing progress, and a sourced answer here when available.

## Future improvements

- Verify Firebase ID tokens on the backend and enforce per-user authorization.
- Isolate vectors by repository/user and avoid destructive replacement of a shared index.
- Add repository size/time limits, rate limiting, and background-job persistence.
- Add automated API and frontend tests, including integration tests with provider mocks.
- Integrate the client-side vector-search prototype or remove it after confirming it is no longer needed.
- Measure retrieval quality and latency with a reproducible benchmark before publishing performance claims.

## Maintainer

Maintained by **Peddinti Venkata Naveen**  
GitHub: [@venkat260104](https://github.com/venkat260104)

## License and attribution

No project license file is present. Reuse permissions are therefore not specified; choose and add an appropriate license before inviting reuse. Third-party dependencies retain their respective licenses as recorded in `client/package-lock.json`. The provenance/license for the bundled logo, favicon, and loading images should be confirmed before public distribution.

## Repository metadata suggestions

- **Description:** RAG-powered GitHub repository explorer with FastAPI, Gemini embeddings, Pinecone, and Groq.
- **Topics:** `retrieval-augmented-generation`, `rag`, `github`, `fastapi`, `react`, `pinecone`, `gemini`, `groq`, `code-search`
