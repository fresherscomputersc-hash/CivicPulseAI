# 🚨 CivicPulse AI — Municipal Intelligence & Citizen Command Center

**CivicPulse AI** is an advanced AI-powered municipal intelligence platform and public services command center. Built by the Google DeepMind Advanced Agentic Coding team, it unifies multimodal citizen reporting, automated AI triage, statistical anomaly detection, predictive volume forecasting, and conversational database querying into a sleek, real-time command dashboard.

---

## 🌟 Key Features

### 1. 👥 Citizen Portal (`/citizen`)
- **Multimodal Issue Submission:** Citizens can submit reports using text descriptions, attached photos (analyzed via NVIDIA NIM Vision), or voice recordings (transcribed via Groq Whisper-large-v3).
- **GPS Geolocation & Mapping:** One-click GPS coordinate pinning with automatic municipal zone resolution.
- **Real-Time AI Triage & Feedback:** Instantaneous classification of category, assigned department, sentiment, and urgency score (0-10) with automatic emergency dispatch flags.
- **Ticket Timeline Tracker:** Searchable resolution audit timeline by ticket number.

### 2. 🛡️ Staff Command Center (`/dashboard`)
- **Live Municipal GIS Triage Map:** React-Leaflet dark-mode map plotting active service requests with color-coded urgency markers and popup inspection.
- **Analytics & Predictive Forecasting:** Recharts visualizations showing category breakdown, zone distributions, and **14-day Prophet volume predictions** (`prophet-v1`).
- **Anomaly Surge Detection:** Statistical rolling z-score analysis (`|z| > 2.5`) flagging sudden volume spikes across city zones.
- **Live Command Alert Feed:** Real-time stream of AI triage alerts and anomaly surges with staff officer acknowledgment buttons and Discord webhook integration.
- **Ask CivicPulse AI Assistant (`ChatPanel`):** Conversational interface powered by Llama-3.3-70B featuring:
  - **Text-to-SQL:** Safe read-only SQL generation with injection blocking to query database records.
  - **pgvector RAG:** Vector similarity search (`<=>` cosine distance) across embedded city SOPs and FAQ policy documents.
  - **Dynamic Visualizations:** On-the-fly rendering of bar, line, and pie charts directly inside the chat stream.

---

## 🏗️ Architecture & Tech Stack

```
                       +-----------------------------------+
                       |    Next.js 14 Frontend Portal     |
                       |  (Tailwind, Recharts, Leaflet)    |
                       +-----------------+-----------------+
                                         |
                                         | REST API & JSON
                                         v
+----------------------------------------+----------------------------------------+
|                            FastAPI Backend Router                               |
|                                                                                 |
|  +--------------------+  +--------------------+  +---------------------------+  |
|  |  Multimodal Triage |  | Text-to-SQL Engine |  |      RAG Vector Search    |  |
|  | (Groq / NVIDIA NIM)|  | (ReadOnly SQL/SQLAlchemy)|  | (pgvector <=> distance)   |  |
|  +--------------------+  +--------------------+  +---------------------------+  |
|  +--------------------+  +--------------------+  +---------------------------+  |
|  | Prophet Forecaster |  | Anomaly Z-Score    |  | Discord Webhook Alerts    |  |
|  +--------------------+  +--------------------+  +---------------------------+  |
+----------------------------------------+----------------------------------------+
                                         |
                                         | SQLAlchemy ORM
                                         v
                       +-----------------------------------+
                       |    PostgreSQL 16 + pgvector       |
                       |   (complaints, policy_chunks,     |
                       |     alerts, forecasts, zones)     |
                       +-----------------------------------+
```

- **Frontend:** Next.js 14 (App Router), React 18, Tailwind CSS, shadcn-inspired dark UI, Lucide Icons, Recharts, React-Leaflet.
- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, Pydantic v2, Prophet, Pandas.
- **Database:** PostgreSQL 16 with `pgvector` extension for vector embeddings.
- **AI / ML Services:**
  - **Groq API:** `llama-3.3-70b-versatile` (triage & SQL/RAG orchestration), `whisper-large-v3` (audio transcription).
  - **NVIDIA NIM API:** `meta/llama-3.2-90b-vision-instruct` (image inspection), `nvidia/nv-embedqa-e5-v5` (embeddings).
  - **Deterministic Fallbacks:** Built-in keyword and moving-average fallbacks ensuring 100% uptime without external keys.

---

## 🚀 Getting Started & Setup

### Option 1: Docker Compose (Recommended)
You can spin up the entire full-stack platform (Database, Backend API, and Next.js Frontend) with a single command.

1. **Clone & Configure:**
   ```bash
   cp .env.example .env
   # Edit .env and insert your GROQ_API_KEY, NVIDIA_API_KEY, and DISCORD_WEBHOOK_URL (optional)
   ```

2. **Launch Docker Containers:**
   ```bash
   docker-compose up --build -d
   ```

3. **Seed Database & Reference Data:**
   ```bash
   docker-compose exec backend python scripts/seed_all.py
   ```

4. **Access the Application:**
   - **Citizen Portal & Landing Page:** [http://localhost:3000](http://localhost:3000)
   - **Staff Command Center Dashboard:** [http://localhost:3000/dashboard](http://localhost:3000/dashboard)
   - **FastAPI Interactive Docs (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Option 2: Local Manual Setup

#### 1. Database Setup
Ensure PostgreSQL 16 is installed and running locally with the `pgvector` extension:
```sql
CREATE DATABASE civicpulse;
\c civicpulse;
CREATE EXTENSION IF NOT EXISTS vector;
```

#### 2. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows: venv\Scripts\activate | On macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

# Run migrations and seed data
alembic upgrade head
python scripts/seed_all.py

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Navigate your browser to [http://localhost:3000](http://localhost:3000).

---

## 🧪 Automated Testing

The backend includes a comprehensive pytest integration suite verifying classification pipelines, Read-Only SQL injection defense, pgvector similarity retrieval, and anomaly alert workflows.

To run the tests locally:
```bash
cd backend
pytest tests/ -v
```

---

## 🗺️ Demo Walkthrough Guide

1. **Explore the Landing Page (`/`):** View the sleek glassmorphism design and select either the Citizen Portal or Staff Command Center.
2. **Submit a Multimodal Request (`/citizen`):**
   - Click **Submit Service Request**.
   - Enter a sample description like: *"Severe water main break flooding the street near 5th Avenue and Main St. Immediate repair needed!"*
   - Click **Pin Location** to attach GPS coordinates.
   - Click **Preview AI Triage** to see real-time classification into the *Water & Sanitation* department with a high urgency score and critical emergency flag!
   - Click **Submit Request** to log the ticket into PostgreSQL and broadcast a live alert.
3. **Track Ticket Progress (`/citizen`):**
   - Switch to the **Track Status** tab.
   - Enter your Ticket Number (e.g., `1` or `42`) to inspect the chronological resolution audit timeline and AI triage command summary.
4. **Command Center Operations (`/dashboard`):**
   - **GIS Map:** Inspect the interactive Leaflet map; click on any colored circle marker to view citizen photo attachments and issue details.
   - **Anomaly Scan:** Click **Scan Anomaly Spikes** in the top navbar to trigger rolling z-score evaluations across all city zones.
   - **Live Alert Feed:** Review incoming alerts on the right pane and click **Acknowledge** to mark tickets as in-progress by command staff.
   - **Ask CivicPulse Assistant:** Try typing queries such as:
     - *"Show total complaints by category"* (Executes Read-Only Text-to-SQL and renders an inline bar chart).
     - *"What is our policy for pothole repairs?"* (Performs pgvector vector similarity search across municipal SOPs).
     - *"Show 14-day volume predictions"* (Queries Prophet forecast predictions).

---

## 📄 License & Credits
Developed for Municipal Innovation Prototypes. Built by Antigravity AI & Google DeepMind Advanced Agentic Coding.
