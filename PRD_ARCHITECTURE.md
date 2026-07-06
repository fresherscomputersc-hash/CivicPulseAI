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
```
If is_emergency==true OR urgency_score>=8 → trigger Alert Workflow

### 6.2 Text-to-SQL + RAG Conversational Engine (Agent Orchestrator)
Router logic (Groq function-calling):
- Tool: query_database(question) → generates SQL against known schema (schema + few-shot examples in system prompt) → executes on Postgres → returns rows
- Tool: search_policy_docs(question) → embeds query (NVIDIA nv-embedqa-e5-v5) → pgvector cosine similarity search → top-k chunks → Groq generates grounded answer
- Tool: get_forecast(category, zone) → reads forecasts table
- Tool: get_anomalies() → reads active alerts

Orchestrator decides which tool(s) to call, may chain multiple, then composes final natural language answer + suggests chart type (bar/line/map) for frontend to render.
Safety: SQL generation is read-only (SELECT-only), schema-constrained, executed via parameterized query with a wrapper that rejects non-SELECT statements.

### 6.3 Anomaly Detection
Nightly/on-demand job: compute daily complaint counts per (category, zone).
Rolling 14-day mean + std → z-score = (today_count - mean) / std.
If |z| > 2.5 → create alert record {type: 'anomaly', category, zone, message, severity}.
Stretch: Isolation Forest across multivariate features (category mix, time-of-day) for more nuanced anomalies.

### 6.4 Forecasting Engine
Per (category, zone) time series → Facebook Prophet (or simple exponential smoothing if time-constrained) → predict next 7 days.
Store in forecasts table, surfaced in dashboard as line chart (actual vs predicted).
Use case: "Predicted 40 pothole complaints in Zone 4 next week — pre-allocate crew".

### 6.5 Automated Alert/Workflow Engine
Triggers:
- Urgent complaint (emergency flag / high urgency score)
- Anomaly detected
- SLA breach (complaint open > department's SLA hours)

Actions (simulate real integrations for demo):
- Insert into alerts table (shown live in dashboard via WebSocket push)
- Send email (SendGrid/SMTP) or Slack/Discord webhook — pick whichever is fastest to wire up; log as "notification sent to {department}"
- Auto-generate LLM incident summary (Groq) attached to alert

## 7. DATA MODEL (Postgres schema)
```sql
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
```

## 8. DATA SOURCES (Real + Synthetic Mix)
| Source | Type | Use |
|---|---|---|
| City 311 Open Data (NYC/Chicago/SF — pick one, ~5–10k row sample, last 90 days) | Real | Base complaints: category, timestamp, lat/lon, zone |
| Faker + Groq-generated complaint narratives | Synthetic | Augment volume, add realistic free-text descriptions |
| Injected anomaly event (e.g., simulate water-main-break: 50 complaints/2hrs in one zone) | Synthetic | Guarantees anomaly detection demo works |
| Public pothole/garbage/flooding sample images (Kaggle/open license) | Real (small set) | Multimodal classification demo |
| LLM-generated policy/FAQ docs (SLA policy, emergency reporting guide, dept directory) | Synthetic | RAG knowledge base |

## 9. TECH STACK
| Layer | Technology | Reason |
|---|---|---|
| Frontend | Next.js 14 (TS) + Tailwind + shadcn/ui | Fast to build, clean UI |
| Charts | Recharts | Lightweight, quick integration |
| Map | React-Leaflet + OpenStreetMap | Free, no API key needed |
| Backend | FastAPI (Python) | Async, fast, great for AI orchestration |
| DB | Postgres + pgvector (Docker) | One DB for relational + vector, zero cloud setup |
| LLM (text/chat/tool-calling/SQL-gen) | Groq — llama-3.3-70b-versatile | Extremely fast inference, free tier |
| Speech-to-text | Groq — whisper-large-v3 | Fast, accurate |
| Vision/Multimodal | NVIDIA NIM — llama-3.2-90b-vision-instruct | Image understanding for complaints |
| Embeddings | NVIDIA NIM — nv-embedqa-e5-v5 | RAG retrieval |
| Forecasting | Prophet (Python) | Simple, reliable for time series |
| Anomaly Detection | scikit-learn (z-score/IsolationForest) | Fast to implement |
| Realtime | WebSockets (FastAPI native) | Live alert push to dashboard |
| Deployment | Docker Compose (local) → Cloud Run/Render (public demo link) | Reliable + shareable |
| Notifications | SMTP (or Discord/Slack webhook for demo speed) | Simulates real dept alerting |

## 10. API SPEC (Key Endpoints)
```text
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
```

## 11. FOLDER STRUCTURE
```text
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
```

## 12. NON-FUNCTIONAL / RESPONSIBLE AI NOTES
- SQL generation restricted to SELECT-only, schema-whitelisted
- All AI classification outputs include confidence/urgency score shown to staff (no fully-automatic closure of complaints — human-in-the-loop for resolution)
- PII minimization: citizen contact optional, not exposed on public dashboard
- Explainability: chat answers show "based on N records" / SQL used (toggle for staff)
- Fallback: if LLM API fails, system degrades to rule-based keyword classification

## 13. DEMO SCRIPT (Pitch Flow — ~4 min)
1. Show Citizen Portal → submit a complaint with a pothole photo → show instant AI classification (category, urgency, department) appear
2. Switch to Staff Dashboard → new complaint pin appears live on map + alert feed
3. Submit a "gas leak" text complaint → show emergency auto-alert triggered + simulated notification sent
4. Show anomaly banner: "Unusual spike in Water Leak complaints — Zone 4 (+230%)" → explain injected synthetic event
5. Ask chat: "How many pothole complaints were filed in Zone 4 in the last 30 days?" → SQL generated live → answer + chart
6. Ask chat: "What's the SLA for water leak complaints?" → RAG answer from policy doc
7. Show forecast chart: predicted complaint volume next 7 days per zone
8. Close with impact statement: faster response times, proactive resourcing, transparency

## 14. 36-HOUR BUILD TIMELINE
| Hours | Milestone |
|---|---|
| 0–3 | Repo setup, Docker Compose (Postgres+pgvector), schema migration, .env, API keys tested |
| 3–8 | Data pipeline: load real 311 sample + synthetic generator + anomaly injection + policy docs |
| 8–14 | Backend: complaints API, multimodal classifier (Groq+NVIDIA) working end-to-end |
| 14–20 | Agent orchestrator: text-to-SQL + RAG engine + chat endpoint working |
| 20–24 | Anomaly detection + forecasting jobs, alert engine + notifications |
| 24–30 | Frontend: dashboard (map+charts), chat panel, complaint form, alert feed |
| 30–34 | Integration testing, WebSocket real-time wiring, polish |
| 34–36 | Deploy, seed demo data, rehearse demo script, README/pitch deck |
