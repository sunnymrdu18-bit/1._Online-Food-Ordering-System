# Campus AI Chatbot — Full‑Stack Reference

This document is a complete, copy‑pasteable reference you can use to deliver a web application that answers campus information queries (schedules, facilities, dining, library services, administrative procedures) using conversational AI plus a campus database.

It contains:

* Architecture and tech stack
* Data model / SQL schema
* Backend (FastAPI) minimal server with embeddings & vector search (OpenAI embeddings + Pinecone example)
* Frontend (single‑file React) conversational UI
* API contract / endpoints
* Deployment notes (Docker Compose)
* Next steps & customization tips

---

## 1) Architecture (high level)

1. **Data sources**

   * Static campus DB (Postgres): classes, rooms, facilities, menus, library catalog, admin forms/procedures
   * Operational APIs (optional): SIS, dining system, library catalog API
   * Knowledge documents: FAQs, PDF guides, policies (ingested into vector DB)
2. **Backend**

   * REST API (FastAPI) that: authenticates, queries Postgres for factual answers, calls vector DB + LLM for conversational responses, formats results.
   * Vector store for semantic search of documents (Pinecone/Weaviate/Milvus). Also store embeddings for short-reference entries (e.g., admin procedures).
3. **LLM / embeddings**

   * Use an LLM (OpenAI / Anthropic / other) for generative replies and OpenAI embeddings (or local) to vectorize docs.
4. **Frontend**

   * React single-page app with a chat UI, quick‑suggest buttons (Schedules, Dining, Facilities...), and a results pane showing citations or DB rows when relevant.
5. **Authentication & Privacy**

   * OAuth / SSO integrated with campus accounts (recommended for admin data access)

---

## 2) Suggested Tech Stack

* Frontend: React (Vite), Tailwind CSS (optional), fetch or Axios
* Backend: FastAPI (Python) + Uvicorn
* Database: PostgreSQL (production) / SQLite (dev)
* Vector DB: Pinecone (managed) or Weaviate/Milvus (self‑hosted)
* LLM & embeddings: OpenAI API (gpt‑x / text‑embedding‑3) or compatible
* Containerization: Docker & Docker Compose

---

## 3) Data model (simplified SQL schema)

```sql
-- postgres schema (simplified)
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  campus_id VARCHAR(64) UNIQUE,
  name TEXT,
  email TEXT
);

CREATE TABLE courses (
  id SERIAL PRIMARY KEY,
  code VARCHAR(16),
  title TEXT,
  instructor TEXT,
  schedule JSONB -- e.g., [{"day":"Mon","start":"09:00","end":"10:00","room":"B101"}, ...]
);

CREATE TABLE facilities (
  id SERIAL PRIMARY KEY,
  name TEXT,
  type TEXT,
  location TEXT,
  hours JSONB,
  contact TEXT
);

CREATE TABLE dining_menus (
  id SERIAL PRIMARY KEY,
  location TEXT,
  date DATE,
  menu JSONB
);

CREATE TABLE library_items (
  id SERIAL PRIMARY KEY,
  title TEXT,
  authors TEXT,
  call_number TEXT,
  status TEXT
);

CREATE TABLE documents (
  id SERIAL PRIMARY KEY,
  title TEXT,
  content TEXT,
  source TEXT,
  doc_type TEXT
);
```

Store short, canonical answers in DB fields; ingest longer guides into `documents` for vector indexing.

---

## 4) Backend: FastAPI (core features)

**Goals**: provide endpoints for (1) chat messages → conversational reply (2) search factual DB data (3) admin endpoints to reindex docs.

Place this file as `app/main.py`.

```python
# app/main.py
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import asyncpg
import os
import json

# LLM + embeddings libraries
import httpx

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@db:5432/campusdb")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")

# Simplified sync connection helper for example (use connection pooling in prod)
import asyncio

class ChatRequest(BaseModel):
    user_id: int | None = None
    message: str

# Minimal helper to call embeddings (OpenAI)
async def get_embedding(text: str):
    url = "https://api.openai.com/v1/embeddings"
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"}
    data = {"input": text, "model": "text-embedding-3-small"}
    async with httpx.AsyncClient() as client:
        r = await client.post(url, headers=headers, json=data)
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]

# Simplified function: semantic search via Pinecone (pseudo-code)
async def semantic_search(query: str, top_k=4):
    emb = await get_embedding(query)
    # call Pinecone query endpoint (omitted full details). In production use pinecone-client.
    # Return list of hits: [{"id":..., "score":..., "metadata":{...}, "text":...}, ...]
    return []

@app.post('/api/chat')
async def chat(req: ChatRequest):
    user_msg = req.message
    # 1) Try exact DB lookup heuristics (e.g., schedule queries)
    # Example: quick intent heuristics: if message contains 'today' and 'menu' -> query dining_menus
    # For brevity, we call semantic search and then LLM to synthesize.

    hits = await semantic_search(user_msg)

    # craft prompt with top hits as context
    context_text = "\n\n".join([h.get('text','') for h in hits])
    prompt = f"You are a helpful campus assistant. Use only the facts in the context below to answer the question.\n\nContext:\n{context_text}\n\nQuestion: {user_msg}\nAnswer concisely and cite sources by id."

    # call OpenAI completion
    async with httpx.AsyncClient() as client:
        r = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role":"system","content":"You are a campus assistant."},
                             {"role":"user","content":prompt}],
                "max_tokens": 400
            }
        )
        r.raise_for_status()
        resp = r.json()
        answer = resp['choices'][0]['message']['content']

    return {"answer": answer, "sources": hits}

# Example endpoint to query structured schedule data
@app.get('/api/schedule/{course_code}')
async def get_schedule(course_code: str):
    conn = await asyncpg.connect(DATABASE_URL)
    rec = await conn.fetchrow('SELECT code,title,schedule FROM courses WHERE code=$1', course_code)
    await conn.close()
    if not rec:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"code": rec['code'], "title": rec['title'], "schedule": rec['schedule']}

# Admin: reindex documents into vector DB (simplified placeholder)
@app.post('/api/admin/reindex')
async def reindex():
    # fetch documents from DB, compute embeddings, upsert to Pinecone
    return {"status":"reindex started"}
```

**Notes**: This is simplified—handle errors, rate limits, and use official SDKs for Pinecone/OpenAI in production.

---

## 5) Frontend: Single‑file React (chat UI)

Place this as `frontend/src/App.jsx`. It's a minimal, functional chat UI using `fetch` to `/api/chat`.

```jsx
import React, {useState, useEffect, useRef} from 'react'

export default function App(){
  const [messages, setMessages] = useState([
    {role:'assistant', text:'Hi — ask me about schedules, facilities, dining, library or admin procedures.'}
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const endRef = useRef(null)

  useEffect(()=> endRef.current?.scrollIntoView({behavior:'smooth'}), [messages])

  async function send(){
    if(!input.trim()) return
    const userMsg = input.trim()
    setMessages(m=>[...m, {role:'user', text:userMsg}])
    setInput('')
    setLoading(true)
    try{
      const res = await fetch('/api/chat', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({message: userMsg})
      })
      const j = await res.json()
      setMessages(m=>[...m, {role:'assistant', text: j.answer, sources: j.sources || []}])
    }catch(err){
      setMessages(m=>[...m, {role:'assistant', text: 'Sorry — something went wrong.'}])
    }finally{ setLoading(false) }
  }

  return (
    <div style={{maxWidth:800, margin:'0 auto', padding:20}}>
      <h1>Campus Assistant</h1>
      <div style={{border:'1px solid #ddd', borderRadius:8, padding:12, minHeight:400}}>
        {messages.map((m,i)=>(
          <div key={i} style={{margin: '8px 0'}}>
            <b>{m.role === 'user' ? 'You' : 'Assistant'}:</b>
            <div style={{whiteSpace:'pre-wrap'}}>{m.text}</div>
            {m.sources?.length ? <small>Sources: {m.sources.map(s=>s.id||s.metadata?.source).join(', ')}</small> : null}
          </div>
        ))}
        <div ref={endRef} />
      </div>

      <div style={{display:'flex', marginTop:12}}>
        <input value={input} onChange={e=>setInput(e.target.value)} style={{flex:1, padding:8}} onKeyDown={e=>{if(e.key==='Enter') send()}}/>
        <button onClick={send} disabled={loading} style={{marginLeft:8, padding:'8px 12px'}}>{loading? '...' : 'Send'}</button>
      </div>

      <div style={{marginTop:12}}>
        Quick:
        <button onClick={()=>setInput('What is the dining menu today at North Cafeteria?')}>Dining</button>
        <button onClick={()=>setInput('Library opening hours and how to renew a book')}>Library</button>
        <button onClick={()=>setInput('How to apply for leave of absence?')}>Admin</button>
      </div>
    </div>
  )
}
```

---

## 6) API Contract (summary)

* `POST /api/chat` — body `{ message: string, user_id?: int }` → `{ answer: string, sources: [...] }`
* `GET /api/schedule/{course_code}` — returns schedule JSON
* `POST /api/admin/reindex` — reindex docs into vector DB

---

## 7) Deployment (Docker Compose example)

```yaml
# docker-compose.yml (simplified)
version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: campusdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - db_data:/var/lib/postgresql/data
  backend:
    build: ./app
    environment:
      DATABASE_URL: postgres://user:pass@db:5432/campusdb
      OPENAI_API_KEY: YOUR_KEY
    ports:
      - '8000:8000'
    depends_on:
      - db
  frontend:
    build: ./frontend
    ports:
      - '3000:3000'
    depends_on:
      - backend
volumes:
  db_data:
```

---

## 8) Practical integration patterns (how to make answers factual)

1. **Hybrid response flow**: try exact matches in the structured DB first (schedules, operating hours). Only if no exact answer, use semantic search + LLM to synthesize and cite sources.
2. **Cite sources**: Return DB rows or doc IDs as `sources`; show them in UI.
3. **Confidence & safety**: If the model is hallucinating (no supporting source), return a fallback like "I couldn't find an authoritative answer — please contact office X".
4. **Freshness**: Reindex dining menus daily; schedule jobs to refresh frequently changing tables.

---

## 9) Security & Privacy

* Use campus SSO for protected information. Public FAQs can be unauthenticated.
* Rate limit LLM calls and cache common Q/A.
* Sanitize user content before logging.

---

## 10) Next steps & customization

* Connect to real SIS and Library APIs (ILL, bib records). Map field names into the `documents` table for indexing.
* Add RAG: store retrieved doc snippets with `source` metadata and include them in the prompt.
* Add user profile & personalization (e.g., show student-specific schedule).
* Add analytics: track unanswered questions to create new FAQ content.

---

## 11) Example test queries to try

* "What's my class schedule for tomorrow?"
* "Is the main library open on Saturday?"
* "What's for lunch at Central Cafeteria today?"
* "How do I apply for a transcript?"

---

### End of reference

If you want, I can:

* produce a runnable repo with files and Dockerfiles, or
* customize the prompt templates and schema to fit your campus SIS (provide a sample CSV/ERD), or
* add SSO (Shibboleth / SAML / OAuth) examples.

Tell me which of the above you'd like me to generate next and I will create it.
