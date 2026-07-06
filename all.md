Project name: CivicPulse AI — AI-powered Citizen Engagement & Public Services Command Center

Key architecture decision I'm making for you (so we don't burn hours on setup):
Instead of BigQuery/AlloyDB (auth overhead, quota setup, not worth it solo in 24–48h), I'm using Postgres + pgvector as a single unified store (relational + vector) — runs in one Docker container, zero cloud setup, and the text-to-SQL layer works identically if you later swap to BigQuery. Looker is swapped for a custom Recharts/Mapbox dashboard (faster to build, more demo-controllable). I'll note the "GCP upgrade path" in the doc so it still honors the tech theme.

LLM routing: Groq (llama-3.3-70b-versatile, whisper-large-v3) for fast text/chat/text-to-SQL/tool-calling + speech-to-text; NVIDIA NIM (llama-3.2-90b-vision-instruct, nv-embedqa-e5-v5) for image/video understanding + embeddings.

Below are the two deliverables you asked for. Copy each into its own file for Antigravity.

FILE 1: PRD_ARCHITECTURE.md
Markdown

# CivicPulse AI — PRD & System Architecture
## AI-Powered Citizen Engagement & Public Services Command Center

---

## 1. PROBLEM STATEMENT

City departments receive thousands of citizen complaints/requests (potholes, garbage,
water leaks, streetlights, noise, safety hazards) across text, phone, image, and video
channels. Staff manually triage, categorize, and route these — causing delays, missed
urgent cases (gas leaks, flooding, fire hazards), and no predictive visibility into
recurring problem zones. Citizens get no transparency into status or timelines.

## 2. SOLUTION

A unified AI command center that:
1. Lets citizens submit complaints via text/image/audio/video
2. Auto-classifies, prioritizes, and routes complaints to the right department using
   multimodal AI
3. Gives city staff a live dashboard (map + charts) of complaint patterns
4. Lets staff ask questions in plain English ("How many water complaints in Zone 3
   last week?") — answered via text-to-SQL + RAG
5. Detects anomalies (sudden spikes = possible infrastructure failure)
6. Forecasts complaint volume per zone/category for proactive resource planning
7. Automatically triggers alerts/tickets/notifications for urgent issues

## 3. USERS / PERSONAS

- **Citizen** — submits complaints, tracks status (public-facing lightweight portal)
- **City Staff / Department Officer** — views dashboard, resolves tickets, receives alerts
- **City Administrator / Decision Maker** — asks NL questions, views forecasts/trends,
  makes resourcing decisions

## 4. FEATURE SCOPE (Prioritized for 24–48h solo build)

### P0 — Must Have (Core Demo Path)
| # | Feature | Description |
|---|---------|-------------|
| 1 | Complaint Intake | Web form: text + image upload, geolocation, category auto-suggested |
| 2 | Multimodal AI Classification | Groq (text) + NVIDIA NIM (image) → category, urgency, department, sentiment |
| 3 | Staff Dashboard | Map (pins by category/urgency) + charts (volume trend, category split, SLA) |
| 4 | NL Chat (Text-to-SQL) | "Ask CivicPulse" — natural language → SQL → answer + auto chart |
| 5 | Anomaly Detection | Rolling z-score on daily complaint counts per category/zone → alert banner |
| 6 | Automated Alert Workflow | Urgent complaint → auto high-priority ticket + simulated notification (email/webhook log) |

### P1 — Should Have (if time allows)
| # | Feature | Description |
|---|---------|-------------|
| 7 | Forecasting | 7-day complaint volume prediction per zone/category (Prophet/ARIMA) |
| 8 | RAG over Policy Docs | FAQ/SOP knowledge base answers via embeddings + Groq |
| 9 | Duplicate Detection | Cluster near-identical complaints in same area/time window |
| 10 | Audio Complaints | Voice complaint → Whisper (Groq) → text pipeline |

### P2 — Nice to Have (stretch/demo polish)
| # | Feature |
|---|---------|
| 11 | Public transparency tracker for citizens |
| 12 | Multi-language support |
| 13 | Video complaint analysis (frame sampling → NVIDIA vision) |
| 14 | Auto-generated incident PDF report |

---

## 5. SYSTEM ARCHITECTURE
┌──────────────────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER │
│ ┌────────────────────┐ ┌────────────────────────────────┐ │
│ │ Citizen Portal │ │ Staff Command Center Dashboard │ │
│ │ (Next.js) │ │ (Next.js) │ │
│ │ - Submit complaint │ │ - Live map (React-Leaflet) │ │
│ │ - Track status │ │ - Charts (Recharts) │ │
│ │ │ │ - Chat panel (Ask CivicPulse) │ │
│ │ │ │ - Alerts feed (WebSocket) │ │
│ └──────────┬──────────┘ └───────────────┬──────────────────┘ │
└─────────────┼───────────────────────────────────┼───────────────────┘
│ REST / WebSocket API │
┌─────────────▼───────────────────────────────────▼───────────────────┐
│ APPLICATION LAYER (FastAPI) │
│ ┌────────────┐ ┌───────────────┐ ┌───────────┐ ┌─────────────────┐ │
│ │ Complaints │ │ Chat/Agent │ │ Analytics │ │ Alerts/Workflow │ │
│ │ API │ │ Orchestrator │ │ API │ │ Engine │ │
│ └─────┬───────┘ └───────┬───────┘ └─────┬─────┘ └────────┬────────┘ │
└────────┼─────────────────┼───────────────┼────────────────┼──────────┘
│ │ │ │
┌────────▼─────────────────▼───────────────▼────────────────▼──────────┐
│ AI / ML LAYER │
│ ┌───────────────┐ ┌──────────────┐ ┌────────────┐ ┌─────────────────┐│
│ │ Multimodal │ │ Text-to-SQL │ │ Anomaly │ │ Forecasting ││
│ │ Classifier │ │ + RAG Engine │ │ Detector │ │ Engine ││
│ │ Groq(text) + │ │ Groq + │ │ (z-score / │ │ (Prophet/ ││
│ │ NVIDIA(vision) │ │ pgvector │ │ IForest) │ │ ARIMA) ││
│ └───────────────┘ └──────────────┘ └────────────┘ └─────────────────┘│
│ Agent Orchestrator (tool-calling via Groq) │
└────────────────────────────────────────────────────────────────────┘
│
┌────────▼───────────────────────────────────────────────────────────┐
│ DATA LAYER │
│ ┌─────────────────────────────┐ ┌────────────────────────────┐ │
│ │ Postgres + pgvector │ │ Object Storage (local/S3/ │ │
│ │ - complaints, zones, depts │ │ GCS bucket) │ │
│ │ - categories, alerts │ │ - uploaded images/audio/ │ │
│ │ - forecasts, policy_chunks │ │ video │ │
│ └─────────────────────────────┘ └────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
▲
┌────────┴───────────────────────────────────────────────────────────┐
│ DATA INGESTION LAYER │
│ - Real data: City 311 open dataset (CSV) loader → normalized schema │
│ - Synthetic generator: Faker + Groq-generated complaint text/images │
│ - Injected anomaly events (for demo-able spike detection) │
│ - Policy/FAQ doc generator (for RAG demo) │
└──────────────────────────────────────────────────────────────────────┘

text


## 6. AI/ML COMPONENT DESIGN

### 6.1 Multimodal Complaint Classifier
**Input:** complaint text, optional image/audio
**Pipeline:**
1. If audio present → Groq Whisper-large-v3 → transcript → merge into text
2. If image present → NVIDIA NIM `llama-3.2-90b-vision-instruct` → structured JSON:
   `{detected_issue, severity_visual, description}`
3. Combine text + image description → Groq `llama-3.3-70b-versatile` with structured
   output prompt →
```json
{
  "category": "Pothole|Garbage|Water Leak|Streetlight|Noise|Safety Hazard|Other",
  "subcategory": "string",
  "urgency_score": 0-10,
  "sentiment": "negative|neutral|positive",
  "department": "Public Works|Sanitation|Water Utility|Electrical|Police|Parks",
  "summary": "one-line AI summary",
  "is_emergency": true/false
}
If is_emergency==true OR urgency_score>=8 → trigger Alert Workflow
6.2 Text-to-SQL + RAG Conversational Engine (Agent Orchestrator)
Router logic (Groq function-calling):

Tool: query_database(question) → generates SQL against known schema (schema +
few-shot examples in system prompt) → executes on Postgres → returns rows
Tool: search_policy_docs(question) → embeds query (NVIDIA nv-embedqa-e5-v5) →
pgvector cosine similarity search → top-k chunks → Groq generates grounded answer
Tool: get_forecast(category, zone) → reads forecasts table
Tool: get_anomalies() → reads active alerts
Orchestrator decides which tool(s) to call, may chain multiple, then composes final
natural language answer + suggests chart type (bar/line/map) for frontend to render
Safety: SQL generation is read-only (SELECT-only), schema-constrained, executed
via parameterized query with a wrapper that rejects non-SELECT statements.

6.3 Anomaly Detection
Nightly/on-demand job: compute daily complaint counts per (category, zone)
Rolling 14-day mean + std → z-score = (today_count - mean) / std
If |z| > 2.5 → create alert record {type: 'anomaly', category, zone, message, severity}
Stretch: Isolation Forest across multivariate features (category mix, time-of-day) for
more nuanced anomalies
6.4 Forecasting Engine
Per (category, zone) time series → Facebook Prophet (or simple exponential smoothing
if time-constrained) → predict next 7 days
Store in forecasts table, surfaced in dashboard as line chart (actual vs predicted)
Use case: "Predicted 40 pothole complaints in Zone 4 next week — pre-allocate crew"
6.5 Automated Alert/Workflow Engine
Triggers:

Urgent complaint (emergency flag / high urgency score)
Anomaly detected
SLA breach (complaint open > department's SLA hours)
Actions (simulate real integrations for demo):

Insert into alerts table (shown live in dashboard via WebSocket push)
Send email (SendGrid/SMTP) or Slack/Discord webhook — pick whichever is fastest to
wire up; log as "notification sent to {department}"
Auto-generate LLM incident summary (Groq) attached to alert
7. DATA MODEL (Postgres schema)
SQL

zones(zone_id PK, name, lat, lon, population)
departments(dept_id PK, name, contact_email, sla_hours)
categories(category_id PK, name, default_department_id FK)
complaints(
  complaint_id PK, citizen_name, citizen_contact, raw_text,
  image_url, audio_url, video_url,
  category, subcategory, urgency_score, sentiment, is_emergency,
  ai_summary, status, zone_id FK, department_id FK,
  lat, lon, source ENUM('real','synthetic','live'),
  duplicate_of_id NULLABLE,
  created_at, resolved_at
)
complaint_status_log(log_id PK, complaint_id FK, status, note, changed_at)
alerts(alert_id PK, type, category, zone_id FK, related_complaint_id FK NULLABLE,
        message, severity, acknowledged, created_at)
forecasts(forecast_id PK, category, zone_id FK, forecast_date,
           predicted_count, actual_count, model_version, created_at)
policy_docs(doc_id PK, title, content, source)
policy_chunks(chunk_id PK, doc_id FK, content, embedding VECTOR(1024))
8. DATA SOURCES (Real + Synthetic Mix)
Source	Type	Use
City 311 Open Data (NYC/Chicago/SF — pick one, ~5–10k row sample, last 90 days)	Real	Base complaints: category, timestamp, lat/lon, zone
Faker + Groq-generated complaint narratives	Synthetic	Augment volume, add realistic free-text descriptions
Injected anomaly event (e.g., simulate water-main-break: 50 complaints/2hrs in one zone)	Synthetic	Guarantees anomaly detection demo works
Public pothole/garbage/flooding sample images (Kaggle/open license)	Real (small set)	Multimodal classification demo
LLM-generated policy/FAQ docs (SLA policy, emergency reporting guide, dept directory)	Synthetic	RAG knowledge base
9. TECH STACK
Layer	Technology	Reason
Frontend	Next.js 14 (TS) + Tailwind + shadcn/ui	Fast to build, clean UI
Charts	Recharts	Lightweight, quick integration
Map	React-Leaflet + OpenStreetMap	Free, no API key needed
Backend	FastAPI (Python)	Async, fast, great for AI orchestration
DB	Postgres + pgvector (Docker)	One DB for relational + vector, zero cloud setup
LLM (text/chat/tool-calling/SQL-gen)	Groq — llama-3.3-70b-versatile	Extremely fast inference, free tier
Speech-to-text	Groq — whisper-large-v3	Fast, accurate
Vision/Multimodal	NVIDIA NIM — llama-3.2-90b-vision-instruct	Image understanding for complaints
Embeddings	NVIDIA NIM — nv-embedqa-e5-v5	RAG retrieval
Forecasting	Prophet (Python)	Simple, reliable for time series
Anomaly Detection	scikit-learn (z-score/IsolationForest)	Fast to implement
Realtime	WebSockets (FastAPI native)	Live alert push to dashboard
Deployment	Docker Compose (local) → Cloud Run/Render (public demo link)	Reliable + shareable
Notifications	SMTP (or Discord/Slack webhook for demo speed)	Simulates real dept alerting
10. API SPEC (Key Endpoints)
text

POST   /api/complaints                → submit new complaint (multipart: text+file)
GET    /api/complaints?zone=&category=&status= → list/filter
GET    /api/complaints/{id}           → detail with AI analysis
PATCH  /api/complaints/{id}/status    → update status

POST   /api/chat                      → { question } → agent orchestrator response
                                          { answer, chart_type, data, sql_used? }

GET    /api/analytics/summary         → totals, category breakdown, trend
GET    /api/analytics/forecast?category=&zone=
GET    /api/analytics/anomalies       → active anomaly alerts

GET    /api/alerts                    → list alerts
POST   /api/alerts/{id}/acknowledge

WS     /ws/alerts                     → real-time alert push to dashboard
11. FOLDER STRUCTURE
text

civicpulse-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/ (complaints.py, chat.py, analytics.py, alerts.py)
│   │   ├── ai/
│   │   │   ├── groq_client.py
│   │   │   ├── nvidia_client.py
│   │   │   ├── classifier.py          # multimodal classification
│   │   │   ├── agent_orchestrator.py  # tool-calling router
│   │   │   ├── text_to_sql.py
│   │   │   ├── rag_engine.py
│   │   │   ├── anomaly_detector.py
│   │   │   └── forecasting.py
│   │   ├── models/ (SQLAlchemy models)
│   │   ├── db/ (session, migrations)
│   │   ├── workflows/ (alert_engine.py, notifications.py)
│   │   └── core/ (config.py, websocket_manager.py)
│   ├── data/
│   │   ├── loaders/ (load_311_data.py)
│   │   ├── synthetic/ (generate_synthetic_complaints.py, generate_policy_docs.py,
│   │   │               inject_anomaly.py)
│   │   └── raw/ (downloaded 311 CSV, sample images)
│   ├── scripts/ (init_db.py, seed_all.py, run_forecast_job.py, run_anomaly_job.py)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/ (citizen/, dashboard/, chat components)
│   ├── components/ (Map.tsx, Charts.tsx, ChatPanel.tsx, AlertFeed.tsx, ComplaintForm.tsx)
│   ├── lib/ (api.ts)
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
12. NON-FUNCTIONAL / RESPONSIBLE AI NOTES
SQL generation restricted to SELECT-only, schema-whitelisted
All AI classification outputs include confidence/urgency score shown to staff (no
fully-automatic closure of complaints — human-in-the-loop for resolution)
PII minimization: citizen contact optional, not exposed on public dashboard
Explainability: chat answers show "based on N records" / SQL used (toggle for staff)
Fallback: if LLM API fails, system degrades to rule-based keyword classification
13. DEMO SCRIPT (Pitch Flow — ~4 min)
Show Citizen Portal → submit a complaint with a pothole photo → show instant AI
classification (category, urgency, department) appear
Switch to Staff Dashboard → new complaint pin appears live on map + alert feed
Submit a "gas leak" text complaint → show emergency auto-alert triggered + simulated
notification sent
Show anomaly banner: "Unusual spike in Water Leak complaints — Zone 4 (+230%)"
→ explain injected synthetic event
Ask chat: "How many pothole complaints were filed in Zone 4 in the last 30 days?"
→ SQL generated live → answer + chart
Ask chat: "What's the SLA for water leak complaints?" → RAG answer from policy doc
Show forecast chart: predicted complaint volume next 7 days per zone
Close with impact statement: faster response times, proactive resourcing, transparency
14. 36-HOUR BUILD TIMELINE
Hours	Milestone
0–3	Repo setup, Docker Compose (Postgres+pgvector), schema migration, .env, API keys tested
3–8	Data pipeline: load real 311 sample + synthetic generator + anomaly injection + policy docs
8–14	Backend: complaints API, multimodal classifier (Groq+NVIDIA) working end-to-end
14–20	Agent orchestrator: text-to-SQL + RAG engine + chat endpoint working
20–24	Anomaly detection + forecasting jobs, alert engine + notifications
24–30	Frontend: dashboard (map+charts), chat panel, complaint form, alert feed
30–34	Integration testing, WebSocket real-time wiring, polish
34–36	Deploy, seed demo data, rehearse demo script, README/pitch deck
text


---

# FILE 2: `AGENT_TASK_LIST.md` (for Antigravity execution)

```markdown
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