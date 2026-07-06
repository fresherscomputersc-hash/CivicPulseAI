# CivicPulse AI — Antigravity Execution Task List

CONTEXT FOR AGENT:
Build "CivicPulse AI", a citizen engagement AI platform per PRD_ARCHITECTURE.md.
Stack: Next.js 14 (TS) frontend, FastAPI (Python) backend, Postgres+pgvector (Docker),
Groq API (LLM+Whisper), NVIDIA NIM API (vision+embeddings), Prophet for forecasting.
Work sequentially. After each task, verify it runs before proceeding. Ask for API
keys (GROQ_API_KEY, NVIDIA_API_KEY) via .env — do not hardcode.

---

## PHASE 0 — PROJECT SCAFFOLDING
- [ ] TASK 0.1: Create monorepo structure per "FOLDER STRUCTURE" section of
      PRD_ARCHITECTURE.md (backend/, frontend/, docker-compose.yml, .env.example)
- [ ] TASK 0.2: Create `docker-compose.yml` with services: `postgres` (pgvector/pgvector
      image), `backend` (FastAPI), `frontend` (Next.js). Expose ports 5432, 8000, 3000.
- [ ] TASK 0.3: Create `.env.example` with: GROQ_API_KEY, NVIDIA_API_KEY,
      DATABASE_URL, JWT_SECRET (if needed), SMTP/webhook config vars
- [ ] TASK 0.4: Initialize backend as FastAPI app (`app/main.py`) with health check
      endpoint `GET /health`. Verify `docker compose up` boots Postgres + backend.
- [ ] TASK 0.5: Initialize frontend as Next.js 14 (TS, App Router, Tailwind,
      shadcn/ui). Verify default page loads on port 3000.

## PHASE 1 — DATABASE & DATA MODEL
- [ ] TASK 1.1: Create SQLAlchemy models for all tables in "DATA MODEL" section
      (zones, departments, categories, complaints, complaint_status_log, alerts,
      forecasts, policy_docs, policy_chunks with pgvector Vector(1024) column)
- [ ] TASK 1.2: Set up Alembic migrations; generate + apply initial migration
- [ ] TASK 1.3: Create `scripts/init_db.py` to create pgvector extension and seed
      static reference data: zones (5–8 sample zones with lat/lon), departments
      (Public Works, Sanitation, Water Utility, Electrical, Police, Parks),
      categories mapped to departments with SLA hours

## PHASE 2 — DATA INGESTION (REAL + SYNTHETIC)
- [ ] TASK 2.1: Write `data/loaders/load_311_data.py` — downloads/reads a sample
      CSV (~5-10k rows) from a public 311 open dataset (NYC/Chicago/SF), normalizes
      columns to match `complaints` schema, maps to nearest defined zone, inserts
      with `source='real'`
- [ ] TASK 2.2: Write `data/synthetic/generate_synthetic_complaints.py` using
      Faker + Groq API to generate ~500 additional realistic complaint text
      records across categories/zones/timestamps spanning last 90 days,
      `source='synthetic'`
- [ ] TASK 2.3: Write `data/synthetic/inject_anomaly.py` — inserts a deliberate
      spike: 40-60 "Water Leak" complaints concentrated in one zone within a
      2-4 hour window on a specific recent date, to guarantee anomaly detection
      demo works
- [ ] TASK 2.4: Write `data/synthetic/generate_policy_docs.py` using Groq to
      generate 5-8 policy/FAQ documents (SLA policy, emergency reporting guide,
      department directory, complaint process). Chunk each doc (~300 tokens),
      embed via NVIDIA `nv-embedqa-e5-v5`, insert into `policy_chunks`
- [ ] TASK 2.5: Write `scripts/seed_all.py` orchestrating tasks 2.1–2.4 in order.
      Run it and verify complaints table has real+synthetic mix with the
      anomaly spike present.

## PHASE 3 — AI CLIENTS
- [ ] TASK 3.1: Create `app/ai/groq_client.py` — wrapper for Groq chat completions
      (model: llama-3.3-70b-versatile), supports function/tool calling, and Whisper
      transcription (whisper-large-v3)
- [ ] TASK 3.2: Create `app/ai/nvidia_client.py` — wrapper for NVIDIA NIM API:
      (a) vision endpoint (llama-3.2-90b-vision-instruct) for image description,
      (b) embedding endpoint (nv-embedqa-e5-v5)
- [ ] TASK 3.3: Add retry/timeout/error handling + a rule-based keyword fallback
      classifier (if both APIs fail) per "Responsible AI Notes" in PRD

## PHASE 4 — MULTIMODAL COMPLAINT CLASSIFICATION
- [ ] TASK 4.1: Create `app/ai/classifier.py` implementing the pipeline in
      PRD section 6.1 (audio→text if present, image→description if present,
      combined text→structured JSON classification via Groq). Return the exact
      JSON schema specified (category, subcategory, urgency_score, sentiment,
      department, summary, is_emergency)
- [ ] TASK 4.2: Create `app/api/complaints.py`:
      - `POST /api/complaints` (multipart form: text, optional image/audio file,
        lat/lon) → save file, run classifier, insert complaint row, return result
      - `GET /api/complaints` with query filters (zone, category, status, date range)
      - `GET /api/complaints/{id}`
      - `PATCH /api/complaints/{id}/status`
- [ ] TASK 4.3: Test end-to-end: submit a sample complaint with text only, then
      with text+image, verify classification JSON returned and stored correctly

## PHASE 5 — AGENT ORCHESTRATOR (TEXT-TO-SQL + RAG)
- [ ] TASK 5.1: Create `app/ai/text_to_sql.py`:
      - System prompt containing full schema + 5-8 few-shot NL→SQL examples
      - Generates SELECT-only SQL via Groq, validates it's read-only
        (reject INSERT/UPDATE/DELETE/DROP), executes against Postgres, returns rows
- [ ] TASK 5.2: Create `app/ai/rag_engine.py`:
      - Embeds incoming question via NVIDIA embedding client
      - Cosine similarity search over `policy_chunks` (pgvector `<=>` operator)
      - Returns top-k chunks
- [ ] TASK 5.3: Create `app/ai/agent_orchestrator.py`:
      - Define tools: `query_database`, `search_policy_docs`, `get_forecast`,
        `get_anomalies` as callable functions
      - Use Groq tool-calling to route the user's question to the right tool(s)
      - Compose final natural-language answer + suggest `chart_type`
        (bar/line/map/none) based on data shape
- [ ] TASK 5.4: Create `app/api/chat.py`: `POST /api/chat` → { question } →
      orchestrator → { answer, chart_type, data, sql_used (optional) }
- [ ] TASK 5.5: Test with sample questions:
      "How many pothole complaints in Zone 3 last month?"
      "What is the SLA for water leak complaints?"
      "Show me complaint trend for the last 30 days"

## PHASE 6 — ANOMALY DETECTION & FORECASTING
- [ ] TASK 6.1: Create `app/ai/anomaly_detector.py`: compute daily counts per
      (category, zone), rolling 14-day mean/std, z-score, flag |z|>2.5, insert
      into `alerts` table. Verify it detects the injected anomaly from Task 2.3.
- [ ] TASK 6.2: Create `app/ai/forecasting.py`: Prophet model per (category, zone)
      with sufficient history, predict next 7 days, store in `forecasts` table
- [ ] TASK 6.3: Create `scripts/run_anomaly_job.py` and `scripts/run_forecast_job.py`
      (runnable on-demand; note as cron/scheduled in production)
- [ ] TASK 6.4: Create `app/api/analytics.py`:
      - `GET /api/analytics/summary`
      - `GET /api/analytics/forecast?category=&zone=`
      - `GET /api/analytics/anomalies`

## PHASE 7 — ALERT & WORKFLOW ENGINE
- [ ] TASK 7.1: Create `app/workflows/alert_engine.py`: triggered on complaint
      creation (is_emergency or urgency_score>=8) and on anomaly detection;
      inserts into `alerts`, generates LLM incident summary (Groq)
- [ ] TASK 7.2: Create `app/workflows/notifications.py`: sends simulated
      notification (Discord/Slack webhook or console/email log) — "Notified
      {department} about {alert}"
- [ ] TASK 7.3: Create `app/core/websocket_manager.py` + `WS /ws/alerts` endpoint
      to push new alerts to connected dashboard clients in real time
- [ ] TASK 7.4: Create `app/api/alerts.py`: `GET /api/alerts`,
      `POST /api/alerts/{id}/acknowledge`

## PHASE 8 — FRONTEND: CITIZEN PORTAL
- [ ] TASK 8.1: Build `ComplaintForm.tsx` — text area, image upload, geolocation
      (browser API or manual zone select), submit → POST /api/complaints, show
      AI classification result + confirmation
- [ ] TASK 8.2: Build citizen "track status" page — search by complaint ID,
      show status timeline

## PHASE 9 — FRONTEND: STAFF DASHBOARD
- [ ] TASK 9.1: Build `Map.tsx` (React-Leaflet) — plot complaints as pins,
      color-coded by urgency/category, popup with summary
- [ ] TASK 9.2: Build `Charts.tsx` (Recharts) — complaint volume trend line,
      category breakdown bar/pie, forecast vs actual line chart
- [ ] TASK 9.3: Build `AlertFeed.tsx` — live list connected to WS /ws/alerts,
      show anomaly/urgent alerts with acknowledge button
- [ ] TASK 9.4: Build `ChatPanel.tsx` — "Ask CivicPulse" input, calls
      POST /api/chat, renders answer text + dynamic chart based on chart_type
- [ ] TASK 9.5: Assemble `/dashboard` page combining Map + Charts + AlertFeed +
      ChatPanel in a responsive grid layout

## PHASE 10 — INTEGRATION, POLISH, DEPLOY
- [ ] TASK 10.1: End-to-end test of full demo script (PRD section 13) locally
- [ ] TASK 10.2: Add loading states, error boundaries, basic responsive styling
- [ ] TASK 10.3: Write root `README.md` — setup instructions, .env requirements,
      how to run `docker compose up`, how to seed data, architecture summary
- [ ] TASK 10.4: (Optional if time permits) Deploy backend+frontend to Cloud Run
      or Render for a public demo URL
- [ ] TASK 10.5: Final rehearsal pass of demo script; fix any rough edges

---

## EXECUTION NOTES FOR AGENT
- Always run/test each task before marking complete
- If Groq/NVIDIA API call fails, fall back gracefully (see Task 3.3), never crash
- Keep all AI prompts in dedicated prompt template files/constants (not inline
  magic strings) for easy tuning
- Prioritize PHASE 0–7 (backend) completeness before heavy frontend polish —
  a working API + basic UI beats a polished UI with broken AI pipeline
- If time runs short, cut P2 features first, then P1 (forecasting/RAG can be
  minimally stubbed), never cut P0
