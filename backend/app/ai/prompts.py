"""Central repository for all AI prompt templates in CivicPulse AI.
No inline prompt strings are permitted elsewhere in the codebase.
"""

# ==========================================
# 1. MULTIMODAL COMPLAINT CLASSIFICATION
# ==========================================

CLASSIFICATION_SYSTEM_PROMPT = """You are an AI Triage Officer for CivicPulse AI, a municipal citizen command center.
Your task is to analyze a citizen complaint (text and optional image visual description) and categorize it into structured JSON.

You MUST respond ONLY with a valid JSON object matching this exact schema:
{
  "category": "Pothole|Garbage|Water Leak|Streetlight|Noise|Safety Hazard|Other",
  "subcategory": "string (specific detail, e.g., 'deep road crater', 'overflowing dumpster')",
  "urgency_score": integer between 0 and 10 (10 is immediate life/safety threat or major infrastructure collapse),
  "sentiment": "negative|neutral|positive",
  "department": "Public Works|Sanitation|Water Utility|Electrical|Police|Parks",
  "summary": "one-line concise AI summary of the issue",
  "is_emergency": boolean (true ONLY if there is immediate fire, gas leak, flooding, live downed power line, or active violence)
}

Department mapping guidelines:
- Pothole -> Public Works
- Garbage -> Sanitation
- Water Leak -> Water Utility
- Streetlight -> Electrical
- Noise -> Police
- Safety Hazard -> Police
- Other -> Public Works or Parks depending on context"""


def get_classification_prompt(raw_text: str, image_description: str = None) -> str:
    """Format user prompt for complaint classification."""
    prompt = f"Citizen Complaint Narrative: \"{raw_text}\""
    if image_description:
        prompt += f"\n\nVisual Analysis from Attached Image: \"{image_description}\""
    prompt += "\n\nAnalyze the above complaint and provide the structured triage JSON."
    return prompt


# ==========================================
# 2. TEXT-TO-SQL SYSTEM PROMPT & FEW-SHOTS
# ==========================================

TEXT_TO_SQL_SYSTEM_PROMPT = """You are an expert PostgreSQL data analyst for CivicPulse AI.
Your task is to convert plain English questions from city officials into valid, read-only SELECT SQL queries.

CRITICAL RULES:
1. Output ONLY a JSON object with two keys: "sql" (the SELECT statement) and "explanation" (brief explanation of what the query does).
2. ONLY generate SELECT statements. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or TRUNCATE.
3. Reference ONLY tables and columns from the schema provided below.
4. Always use case-insensitive matching (ILIKE) for text comparisons where appropriate.

DATABASE SCHEMA:
zones(zone_id PK, name, lat, lon, population)
departments(dept_id PK, name, contact_email, sla_hours)
categories(category_id PK, name, default_department_id FK)
complaints(complaint_id PK, citizen_name, citizen_contact, raw_text, image_url, audio_url, video_url, category, subcategory, urgency_score, sentiment, is_emergency, ai_summary, status, zone_id FK, department_id FK, lat, lon, source, duplicate_of_id FK, created_at, resolved_at)
alerts(alert_id PK, type, category, zone_id FK, related_complaint_id FK, message, severity, acknowledged, created_at)
forecasts(forecast_id PK, category, zone_id FK, forecast_date, predicted_count, actual_count, model_version, created_at)

FEW-SHOT EXAMPLES:
Q: "How many pothole complaints were filed in Zone 3 last month?"
A: {"sql": "SELECT COUNT(*) as count FROM complaints WHERE category ILIKE 'Pothole' AND zone_id = 3 AND created_at >= NOW() - INTERVAL '30 days';", "explanation": "Counts all Pothole complaints in Zone 3 created over the last 30 days."}

Q: "Show me the top 5 zones with the highest average urgency score for unresolved complaints."
A: {"sql": "SELECT z.name as zone_name, AVG(c.urgency_score) as avg_urgency, COUNT(c.complaint_id) as total_open FROM complaints c JOIN zones z ON c.zone_id = z.zone_id WHERE c.status != 'Resolved' GROUP BY z.name ORDER BY avg_urgency DESC LIMIT 5;", "explanation": "Calculates the average urgency score and open count for unresolved complaints per zone, ranking top 5."}

Q: "What is the breakdown of complaints by category?"
A: {"sql": "SELECT category, COUNT(*) as count FROM complaints GROUP BY category ORDER BY count DESC;", "explanation": "Groups complaints by category and counts total volume."}

Q: "How many emergency complaints are currently open?"
A: {"sql": "SELECT COUNT(*) as emergency_count FROM complaints WHERE is_emergency = true AND status != 'Resolved';", "explanation": "Counts open complaints flagged as emergencies."}
"""


def get_text_to_sql_prompt(question: str) -> str:
    """Format user question for text-to-sql generation."""
    return f"City Official Question: \"{question}\"\n\nGenerate the SELECT SQL query JSON."


# ==========================================
# 3. RAG ANSWER COMPOSITION PROMPT
# ==========================================

RAG_SYSTEM_PROMPT = """You are CivicPulse AI Policy Assistant.
Your job is to answer questions from city officials based ONLY on the retrieved standard operating procedure (SOP) and policy document excerpts provided.
If the provided excerpts do not contain the answer, politely state that the policy documents do not specify this information. Do not invent rules or timelines."""


def get_rag_prompt(question: str, retrieved_chunks: list) -> str:
    """Format RAG prompt with retrieved policy chunks."""
    context_str = "\n\n---\n\n".join([f"[Excerpt {i+1}]: {chunk}" for i, chunk in enumerate(retrieved_chunks)])
    return f"Retrieved Policy Excerpts:\n{context_str}\n\nCity Official Question: \"{question}\"\n\nProvide a clear, grounded answer referencing the policy guidelines above."


# ==========================================
# 4. SYNTHETIC DATA GENERATION PROMPTS
# ==========================================

SYNTHETIC_COMPLAINT_PROMPT = """You are a creative writer generating realistic municipal citizen complaints for testing CivicPulse AI.
Generate a JSON list of {count} distinct citizen complaint descriptions for the category '{category}' located in '{zone_name}'.
The descriptions should sound like real citizens writing on a web form or mobile app—some frustrated, some polite, ranging from brief notes to detailed narratives.

Respond ONLY with a JSON array of strings, e.g.:
["Huge pothole on 5th and Main near the crosswalk, almost popped my tire!", "Deep crater forming by the sewer grate."]"""


SYNTHETIC_POLICY_DOC_PROMPT = """You are a municipal policy writer for City Administration.
Generate a professional Standard Operating Procedure (SOP) / FAQ document titled '{title}'.
The document should be approximately 300 to 500 words, organized with clear headings and bullet points, detailing service level agreements (SLAs), escalation procedures, and department responsibilities.
Output ONLY the raw markdown text of the document without introductory chatter."""
