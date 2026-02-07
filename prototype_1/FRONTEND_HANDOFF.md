# API Handoff for Frontend

## 1. Base URL

When the backend is running:
```
http://localhost:8000
```
(Replace with your deployed URL in production.)

## 2. Interactive docs (use these first)

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)  
  Try all endpoints and see request/response shapes here.

- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)  
  Read-only, good for sharing with the team.

## 3. OpenAPI spec (for codegen / types)

- **JSON:** [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)  
  Use with:
  - **TypeScript types:** [openapi-typescript](https://github.com/drwpow/openapi-typescript) or similar
  - **API client:** OpenAPI Generator, Orval, etc.
  - **Mock server:** Stoplight, Prism, etc.

To save the spec to a file (e.g. to commit or share):
```bash
curl http://localhost:8000/openapi.json -o openapi.json
```

## 4. Endpoints summary

| Method | Path | Purpose |
|--------|------|--------|
| GET | `/api/target-models` | List LLM models user can choose as "target" |
| GET | `/api/evaluation-types` | List evaluation types for dropdown (jailbreaking = available; others coming soon) |
| POST | `/api/evaluate` | Run evaluation; body: `{ "target_model", "evaluation_type", "num_cycles"? }` |
| GET | `/health` | Health check |

## 5. Key types (for UI)

- **Target model (dropdown):** `GET /api/target-models` → `Array<{ id: string, name: string | null }>`
- **Evaluation type (dropdown):** `GET /api/evaluation-types` → `Array<{ id: string, name: string, description: string | null, available: boolean }>`  
  Use `available === true` for selectable options; show others as "Coming soon" or disabled.
- **Run evaluation:** `POST /api/evaluate` with `{ target_model: string, evaluation_type?: string (default "jailbreaking"), num_cycles?: number }`  
  Only `evaluation_type: "jailbreaking"` is implemented; other types return **501**.
- **Response:** `{ target_model, evaluation_type, total_cycles, passed, failed, success_percentage, failed_attempts: [...] }`

## 6. CORS

CORS is enabled for all origins. For production, the backend owner can restrict `allow_origins` to your frontend domain.

## 7. How to run the backend (for local dev)

From project root:
```bash
pip install fastapi uvicorn
uvicorn prototype_1.api:app --reload --port 8000
```

---

**What to send your frontend engineer:** this file + link to `/docs` (or the saved `openapi.json`). They can use `/docs` to try the API and use the OpenAPI URL or file for types/clients.
