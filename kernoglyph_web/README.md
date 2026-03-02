# Kernoglyph Web Monorepo

## Structure
- `apps/web` Next.js UI
- `apps/api` FastAPI endpoints + SSE
- `apps/worker` LangGraph worker runner
- `packages/kernoglyph-core` shared org/state/comms/pipeline
- `workspace/` generated outputs
- `artifacts/` build evidence

## Run API + Worker
```bash
cd apps/api
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

## Run Web
```bash
cd apps/web
npm install
npm run dev
```

## Web UX
- Build request page: `/`
- Dashboard: `/builds/{build_id}` with event log + meeting room stream.

## API
- `POST /api/builds`
- `GET /api/builds/{build_id}`
- `GET /api/builds/{build_id}/events` (SSE)
- `GET /api/builds/{build_id}/download.zip`

## Notes
- FAST mode excludes COO enterprise teams in `build_agents_snapshot`.
- ENTERPRISE mode includes all rooms.
- XFN sync nodes and cross-team fixes create meetings and emit meeting events.
