# Kernoglyph Company Agent

Kernoglyph is a multi-agent software company simulator orchestrated by LangGraph-compatible state graph routing.

## Org Chart
- Executives: CEO, CPO, CTO, COO
- Teams (1 lead + 3 members each): Marketing, Product Management, Design, Frontend, Backend, QA, DevOps, Security, Release Engineering, Observability, Documentation, Customer Success

## Communication Model
- Shared message bus in state (`messages`) with severity, mentions, tags, action items, and related files.
- Structured cross-team `FixRequest` routing (`fix_requests`) from requesting lead to target team/member, then back to requesting lead for confirmation.
- XFN Sync checkpoints:
  - `XFN_PreEngineering_Sync`
  - `XFN_Engineering_Sync`
  - `XFN_PreDeploy_Sync`

## Testing / Build Evidence Transparency
Each build persists evidence under `artifacts/<build_id>/`:
- `event_log.jsonl`
- `command_log.json`
- `test_report.json`
- `fix_log.json`
- `meeting_log.json`
- `chat.json`, `change_orders.json`, `ceo_summary.json`, `ceo_summary.md` (post-build)

Generated projects also include `docs/kernoglyph/` with:
- `BUILD_EVIDENCE.md`
- `COMMAND_LOG.md`
- `TEST_REPORT.md`
- `FIX_LOG.md`
- `MEETINGS_LOG.md`
- `CEO_SUMMARY.md`

## API / UI Routes
- `/api/builds/{build_id}/testing`
- `/api/builds/{build_id}/chat` (locked until terminal build status)
- `/api/builds/{build_id}/ceo-summary` (terminal-only)
- `/builds/{build_id}/testing`
- `/builds/{build_id}/chat`


## LLM for Team Members
All team member nodes use an LLM-backed summary generator.
- Default for basic users: local open model via Ollama (`http://localhost:11434`) with model `llama3.2:3b`
- Override model with CLI: `--llm-model <model_name>`
- External API usage is **disabled by default**
- External API is used **only** when user explicitly passes `--user-api-key <key>`
- If local/external model is unavailable, deterministic local summaries are used.

## Transition Table
1. `intake -> cpo -> XFN_PreEngineering_Sync -> FixRequest routing -> cto`
2. `cto -> (enterprise: coo, fast: XFN_Engineering_Sync) -> XFN_Engineering_Sync -> FixRequest routing -> qa`
3. `qa -> (fail: fix routing loop, pass/max_iter: XFN_PreDeploy_Sync) -> deploy -> ceo -> end`


## Web App (Run Everything in Browser)
Start the website that runs builds, testing evidence, and CEO chat:
```bash
python -m kernoglyph.webapp
```
Open:
- `http://localhost:8000/` (create builds)
- `http://localhost:8000/builds/{build_id}/testing`
- `http://localhost:8000/builds/{build_id}/chat`

API:
- `POST /api/builds`
- `GET /api/builds/{build_id}`
- `GET /api/builds/{build_id}/testing`
- `GET/POST /api/builds/{build_id}/chat`
- `GET /api/builds/{build_id}/ceo-summary`

## CLI
```bash
python -m kernoglyph "Build a Next.js dashboard. No deploy." --mode fast
python -m kernoglyph "Build a FastAPI tasks API. Deploy to Render." --mode enterprise
```

Generated projects are placed in `./workspace/<project_name>/`.
