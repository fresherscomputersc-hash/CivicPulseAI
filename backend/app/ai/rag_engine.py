from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.ai.nvidia_client import nvidia_client
from app.ai.groq_client import groq_client
from app.ai.prompts import RAG_SYSTEM_PROMPT, get_rag_prompt
from app.models import PolicyChunk, PolicyDoc


async def retrieve_policy_chunks(db: Session, question: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Retrieve top-k relevant policy chunks using pgvector cosine distance or keyword fallback."""
    try:
        vec = (await nvidia_client.get_embeddings([question]))[0]
        # Format vector as string for Postgres pgvector
        vec_str = f"[{','.join(map(str, vec))}]"

        sql = """
            SELECT c.chunk_id, c.content, d.title, (c.embedding <=> :vec) as distance
            FROM policy_chunks c
            JOIN policy_docs d ON c.doc_id = d.doc_id
            ORDER BY c.embedding <=> :vec ASC
            LIMIT :limit;
        """
        result = db.execute(text(sql), {"vec": vec_str, "limit": top_k})
        rows = result.fetchall()
        if rows:
            return [
                {
                    "chunk_id": r[0],
                    "content": r[1],
                    "title": r[2],
                    "distance": float(r[3]) if r[3] is not None else 0.0
                } for r in rows
            ]
    except Exception as e:
        print(f"Notice: pgvector similarity search error ({e}). Using keyword fallback search.")
        db.rollback()

    # Keyword fallback search over policy_chunks and policy_docs
    words = [w for w in question.lower().split() if len(w) > 3]
    if not words:
        words = ["sla", "emergency", "public"]

    chunks = db.query(PolicyChunk).join(PolicyDoc).all()
    scored = []
    for c in chunks:
        score = sum(1 for w in words if w in c.content.lower() or w in c.doc.title.lower())
        scored.append((score, c))
    
    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:top_k] if scored else []
    
    return [
        {
            "chunk_id": c.chunk_id,
            "content": c.content,
            "title": c.doc.title,
            "distance": 0.1
        } for score, c in top
    ]


async def answer_policy_question(db: Session, question: str, top_k: int = 3) -> Dict[str, Any]:
    """Retrieve relevant policy SOPs and synthesize a grounded answer using LLM or fallback."""
    retrieved = await retrieve_policy_chunks(db, question, top_k=top_k)
    chunk_texts = [r["content"] for r in retrieved]

    if not chunk_texts:
        return {
            "answer": "No relevant standard operating procedure (SOP) or policy document excerpts were found for this inquiry.",
            "citations": [],
            "source": "empty_retrieval"
        }

    user_prompt = get_rag_prompt(question, chunk_texts)
    messages = [
        {"role": "system", "content": RAG_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt}
    ]

    llm_answer = await groq_client.chat_completion(
        messages=messages,
        temperature=0.2,
        max_tokens=400
    )

    if llm_answer and not llm_answer.startswith("Error"):
        return {
            "answer": llm_answer.strip(),
            "citations": [{"title": r["title"], "snippet": r["content"][:100] + "..."} for r in retrieved],
            "source": "llama-3.3-70b-rag"
        }

    # Deterministic fallback synthesis
    top_title = retrieved[0]["title"] if retrieved else "SOP Guidelines"
    summary_snip = retrieved[0]["content"][:300] if retrieved else "Standard city protocol applies."
    fallback_answer = f"According to the municipal policy document '{top_title}':\n\n{summary_snip}\n\n(Note: Grounded RAG synthesis via localized SOP retrieval.)"

    return {
        "answer": fallback_answer,
        "citations": [{"title": r["title"], "snippet": r["content"][:100] + "..."} for r in retrieved],
        "source": "fallback_rag_synthesis"
    }
