# Testing and verification

The repository includes focused URL-validation unit tests. Provider-backed indexing and chat still require manual smoke tests because no provider-mocked integration suite is included.

## Static checks

From `client`:

```powershell
npm ci
npm run lint
npm run build
```

From the project root:

```powershell
python -m compileall -q server
python -m unittest discover -s server/tests -t .
```

These checks do not require provider credentials. `npm audit` checks the JavaScript dependency tree; review advisories and avoid `npm audit fix --force` unless breaking upgrades have been tested.

## Local API smoke test

1. Configure the required provider credentials in `server/.env`.
2. Start the API:

   ```powershell
   cd server
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

3. Check `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/docs`.
4. Start the client with `npm run dev`, authenticate, and index a small public GitHub repository.
5. Poll `GET /progress` until indexing finishes, then ask a question and verify the response includes useful source files/line references.

Example request (replace the owner/repository with a small public repository you are authorized to process):

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/index_repo `
  -ContentType 'application/json' `
  -Body '{"repo_url":"https://github.com/owner/repository"}'
```

Indexing uses external GitHub, Gemini, Groq, and Pinecone services and may incur provider usage. The current backend uses one shared Pinecone index and clears it when a new indexing operation starts; do not run this check against an index containing data you need to preserve.

## Manual scenarios

- Reject invalid repository URLs and report a useful error.
- Verify progress reaches success or a visible error; ensure a stalled request eventually stops on the client.
- Ask a query with known code references and inspect the returned file/line sources.
- Verify chat errors, authentication errors, and provider outages are shown without exposing provider credentials.
- Check the deployed frontend origin against the backend CORS allowlist.

## Known gaps

- No provider-mocked integration or browser automation tests are currently included.
- Performance and recall figures in earlier drafts were not backed by a reproducible test; do not cite them as measured results.
- Test coverage for auth enforcement, URL/clone abuse, concurrent indexing, and Pinecone failure recovery is still needed.
