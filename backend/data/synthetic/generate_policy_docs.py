import os
import sys
import hashlib
from datetime import datetime

# Ensure backend root directory is in sys.path
backend_dir = os.path.realpath(os.path.join(os.path.dirname(__file__), '..', '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.db.session import SessionLocal
from app.models import PolicyDoc, PolicyChunk
from app.ai.prompts import SYNTHETIC_POLICY_DOC_PROMPT
from app.core.config import settings


def generate_mock_embedding(text: str, dim: int = 1024) -> list:
    """Generate a deterministic mock normalized vector of dimension 1024 for testing without API keys."""
    h = hashlib.sha256(text.encode('utf-8')).digest()
    vec = []
    for i in range(dim):
        byte_val = h[i % len(h)]
        vec.append((byte_val / 127.5) - 1.0)
    norm = sum(x**2 for x in vec)**0.5
    if norm > 0:
        vec = [x / norm for x in vec]
    return vec


def get_embedding(text: str) -> list:
    """Get vector embedding from NVIDIA NIM API or fallback to mock vector."""
    if settings.NVIDIA_API_KEY in ["", "mock_nvidia_key", "your_nvidia_api_key_here"]:
        return generate_mock_embedding(text)

    try:
        from openai import OpenAI
        client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=settings.NVIDIA_API_KEY)
        response = client.embeddings.create(
            input=[text],
            model="nvidia/nv-embedqa-e5-v5",
            encoding_format="float",
            extra_body={"input_type": "passage", "truncate": "END"}
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Notice: NVIDIA embedding API unavailable ({e}). Using deterministic mock embedding.")
        return generate_mock_embedding(text)


def generate_llm_doc(title: str) -> str:
    """Generate policy document content using Groq LLM and centralized prompts."""
    if settings.GROQ_API_KEY in ["", "mock_groq_key", "your_groq_api_key_here"]:
        return ""

    try:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        prompt = SYNTHETIC_POLICY_DOC_PROMPT.format(title=title)
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a policy document generator. Output raw markdown only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=800
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Notice: Groq doc generation unavailable ({e}). Using fallback SOP text.")
    return ""


def get_fallback_docs() -> list:
    """Return standard professional municipal policy documents."""
    return [
        {
            "title": "Municipal Service Level Agreement (SLA) Policy",
            "content": """# Municipal Service Level Agreement (SLA) Policy

## 1. Overview and Purpose
This document defines the standard Service Level Agreements (SLAs) for responding to and resolving citizen service requests across all city departments. The goal is to ensure prompt triage, accountability, and transparency in public service delivery.

## 2. Standard SLA Timelines by Department
- **Public Works (Potholes, Road Maintenance)**: 48 hours resolution window from the time of submission.
- **Sanitation (Garbage, Illegal Dumping)**: 24 hours resolution window. Commercial overflow requires same-day dispatch.
- **Water Utility (Water Leaks, Pipe Maintenance)**: 12 hours resolution window for minor leaks. Emergency main breaks require immediate dispatch within 1 hour.
- **Electrical (Streetlights, Traffic Signals)**: 24 hours resolution window. Dark intersections are prioritized as safety hazards.
- **Police / Code Enforcement (Noise, Safety Hazards)**: 6 hours response window for active noise disturbances; immediate emergency dispatch for severe safety hazards.
- **Parks and Recreation**: 72 hours resolution window for routine maintenance and facility upkeep.

## 3. SLA Escalation Protocol
If a service request remains unresolved past 80% of its designated SLA window, an automated escalation alert is triggered to the Department Supervisor. Requests exceeding 100% of the SLA window are flagged as 'SLA Breach' and reported directly to City Administration on the daily command center briefing."""
        },
        {
            "title": "Emergency Reporting and Triage Guidelines",
            "content": """# Emergency Reporting and Triage Guidelines

## 1. Definition of Emergency Complaints
An emergency citizen request is defined as any situation posing an immediate threat to life, public safety, or major municipal infrastructure. Examples include:
- Active water main ruptures causing street flooding.
- Gas leak odors reported in residential or commercial areas.
- Downed live electrical power lines.
- Sinkholes or structural road collapses.

## 2. Automated Triage Workflow
When the CivicPulse AI Triage Classifier flags an incoming request with `is_emergency: true` or assigns an `urgency_score >= 8`:
1. **Immediate High-Priority Ticket**: The system automatically generates an urgent ticket marked with Critical Severity.
2. **Real-Time Notification**: An automated webhook notification is broadcast immediately to the responsible department's dispatch channel (e.g., Discord/Slack/Email).
3. **Command Center Alert Feed**: An urgent red banner is displayed on the live Staff Dashboard with an audible or visual indicator requiring immediate staff acknowledgement.
4. **Human-in-the-Loop Supervision**: AI triage assigns urgency, but ticket closure requires explicit sign-off by a Department Officer after verifying on-site resolution."""
        },
        {
            "title": "Public Works Road and Infrastructure Maintenance Protocol",
            "content": """# Public Works Road and Infrastructure Maintenance Protocol

## 1. Pothole Repair Procedures
Public Works is responsible for maintaining all municipal roadways, bridges, and public rights-of-way. Upon receipt of a pothole service request:
- **Triage & Inspection**: Staff must inspect attached citizen photos to evaluate severity. Potholes exceeding 3 inches in depth or located in high-speed traffic lanes receive priority scheduling.
- **Temporary vs Permanent Patching**: During winter months or heavy rain, cold-mix asphalt is applied as a temporary stabilization measure within 24 hours. Permanent hot-mix paving is scheduled within 14 business days.

## 2. Pavement Anomaly Management
When the CivicPulse AI Anomaly Detector detects a sudden surge in road complaint volume within a specific zone (z-score > 2.5), Public Works engineering staff must initiate a comprehensive zone audit to check for underlying subsurface failures or water erosion."""
        },
        {
            "title": "Water Utility Pipeline and Flood Management SOP",
            "content": """# Water Utility Pipeline and Flood Management SOP

## 1. Water Leak Response Protocol
The Water Utility department manages water distribution mains, fire hydrants, and stormwater drainage systems.
- **Minor Leaks**: Seepage from fire hydrants or sidewalk meters is assigned a standard SLA of 12 hours.
- **Water Main Ruptures**: Any report indicating gushing water, street flooding, or significant building water pressure drop must be treated as a Critical Emergency. Dispatch crews must be en route within 30 minutes.

## 2. Coordination with Public Works
In the event of a water main rupture that undermines roadway integrity, Water Utility field supervisors must immediately notify Public Works to erect traffic barricades and assess asphalt restoration requirements once pipe repairs are completed."""
        },
        {
            "title": "Sanitation and Waste Management Protocol",
            "content": """# Sanitation and Waste Management Protocol

## 1. Curbside Collection and Dumpster Regulations
Sanitation oversees residential trash collection, public litter receptacles, and commercial waste compliance.
- **Missed Pickups**: Citizens reporting a missed residential collection must submit their complaint within 24 hours of their scheduled pickup day. Sanitation dispatch will route a collection truck within 24 hours.
- **Illegal Dumping**: Reports of discarded furniture, appliances, or hazardous waste in public alleys or vacant lots trigger an inspection within 24 hours. If hazardous materials (chemicals, paint, asbestos) are present, a specialized hazmat cleanup crew is dispatched.

## 2. Litter Receptacle Overflow
Public trash cans in high-foot-traffic commercial zones are monitored. Persistent overflow reports in a specific zone trigger an adjustment in weekly collection frequency for that district."""
        },
        {
            "title": "Municipal Department Contact and Routing Directory",
            "content": """# Municipal Department Contact and Routing Directory

## 1. Departmental Routing Reference
CivicPulse AI uses this reference to route classified citizen complaints:
- **Public Works**: Roadways, sidewalks, potholes, bridges, traffic signage. Contact: `publicworks@civicpulse.gov` | Dispatch Ext: 101
- **Sanitation**: Garbage collection, street sweeping, illegal dumping, litter cans. Contact: `sanitation@civicpulse.gov` | Dispatch Ext: 102
- **Water Utility**: Water mains, sewer backups, fire hydrants, stormwater drainage. Contact: `water@civicpulse.gov` | Dispatch Ext: 103
- **Electrical**: Streetlights, traffic signals, municipal building lighting. Contact: `electrical@civicpulse.gov` | Dispatch Ext: 104
- **Police / Code Enforcement**: Noise violations, non-emergency safety hazards, property code violations. Contact: `police@civicpulse.gov` | Dispatch Ext: 105
- **Parks and Recreation**: Park maintenance, public playgrounds, municipal trees and landscaping. Contact: `parks@civicpulse.gov` | Dispatch Ext: 106"""
        }
    ]


def chunk_text(text: str, chunk_size: int = 300) -> list:
    """Split markdown text into paragraphs/chunks of roughly ~300 words."""
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        if len(current_chunk.split()) + len(para.split()) <= chunk_size:
            current_chunk = f"{current_chunk}\n\n{para}".strip()
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = para.strip()
            
    if current_chunk:
        chunks.append(current_chunk)
        
    return chunks if chunks else [text]


def generate_policy_docs():
    """Generate or load policy docs, chunk them, embed them, and save to Postgres."""
    db = SessionLocal()
    try:
        print("Generating and embedding municipal policy documents...")
        fallback_docs = get_fallback_docs()
        
        total_docs = 0
        total_chunks = 0
        
        for item in fallback_docs:
            title = item["title"]
            # Check if doc already exists
            existing = db.query(PolicyDoc).filter(PolicyDoc.title == title).first()
            if existing:
                continue

            content = generate_llm_doc(title)
            if not content or len(content) < 100:
                content = item["content"]

            doc = PolicyDoc(title=title, content=content, source="synthetic")
            db.add(doc)
            db.flush() # get doc_id
            total_docs += 1

            # Chunk document
            chunks = chunk_text(content, chunk_size=300)
            for chunk_str in chunks:
                if not chunk_str.strip():
                    continue
                embedding_vec = get_embedding(chunk_str)
                chunk_obj = PolicyChunk(
                    doc_id=doc.doc_id,
                    content=chunk_str,
                    embedding=embedding_vec
                )
                db.add(chunk_obj)
                total_chunks += 1

        db.commit()
        print(f"Successfully added {total_docs} policy documents and {total_chunks} embedded chunks.")

    except Exception as e:
        db.rollback()
        print(f"Error generating policy docs: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    generate_policy_docs()
