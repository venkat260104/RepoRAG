# RepoRAG web client

The React/Vite client provides the sign-in flow, repository indexing UI, indexing progress, and chat interface. See the [project README](../README.md) for full setup and architecture documentation.

## Development

```powershell
npm ci
Copy-Item .env.example .env.local
npm run dev
```

Set `VITE_API_URL` in `.env.local` to the FastAPI server (normally `http://127.0.0.1:8000`). Vite exposes `VITE_*` values in browser assets; do not put provider secrets in this file.

## Checks

```powershell
npm run lint
npm run build
```
