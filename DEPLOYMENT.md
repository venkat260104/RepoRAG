# Deployment

RepoRAG consists of a Vite frontend and a long-running FastAPI backend. Deploy them as separate services. A serverless Python deployment is not recommended because indexing is a background task and the API stores status in process memory.

## Backend (Railway or Render)

1. Connect the repository to your host and set the service root directory to `server`.
2. Use Python 3.10.12 or a compatible Python 3.10 runtime.
3. Install dependencies with `pip install -r requirements.txt`.
4. Start one worker with:

   ```sh
   uvicorn main:app --host 0.0.0.0 --port "$PORT" --workers 1
   ```

5. Configure `GROQ_API_KEY`, `GROQ_MODEL`, `GOOGLE_API_KEY`, `PINECONE_API_KEY`, and `PINECONE_INDEX_NAME` in the provider's secret/environment settings. `PORT` is normally supplied by the host.
6. Configure a health check at `/health`.

The current indexing status and service objects are process-local. Keep one worker and be aware that status is lost on restart. The current service also clears the configured Pinecone index when indexing a repository; do not use it as a shared multi-user index.

## Frontend (Vercel or another static host)

1. Set the project root to `client`.
2. Use the `npm` package manager and the standard Vite build command, `npm run build`.
3. Set `VITE_API_URL` to the public HTTPS URL of the backend (without a trailing slash).
4. Configure the production and preview frontend origins in the backend CORS allowlist in `server/main.py`.
5. Configure Firebase Authentication's authorized domains and restrict the Firebase web API key to the intended web application.

The Vite build embeds `VITE_*` values into browser assets. Never place provider secrets in frontend environment variables.

## Verification

After deployment, check `GET /health`, open the frontend, sign in, index a small public GitHub repository, and ask a question that should return source references. Inspect host logs for provider/API errors. The health endpoint only reports configuration presence; it does not verify provider credentials or Pinecone connectivity.

## Deployment limitations

- The backend currently has no Firebase ID-token verification, API rate limiting, or durable job queue. Protect it before exposing it to untrusted users.
- `BackgroundTasks` and in-memory progress are not durable and are unsuitable for multiple workers or serverless execution.
- Indexing replaces the contents of the configured Pinecone index; separate indexes/namespaces and an atomic cutover are needed for safe concurrent or multi-repository use.
- Repository cloning and provider requests have no configured per-request size/quota limits.
