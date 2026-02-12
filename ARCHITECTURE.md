# System Architecture & Flow Diagrams

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE (Browser)                      │
│                         http://localhost:8000                        │
│  ┌────────────┐  ┌────────────────┐  ┌──────────────────────────┐ │
│  │   Login    │  │  Ask Questions │  │  Document Management     │ │
│  │   Panel    │  │  Chat Interface│  │  (Admin Only)            │ │
│  └────────────┘  └────────────────┘  └──────────────────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                │ HTTP/REST API
                                │
┌───────────────────────────────▼─────────────────────────────────────┐
│                         FASTAPI BACKEND                              │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                     API ENDPOINTS                               │ │
│  │  • /token (Login)        • /documents/upload                   │ │
│  │  • /register             • /documents/list                     │ │
│  │  • /ask (Questions)      • /documents/delete                   │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────────────────┐│
│  │     AUTH     │  │    DOCUMENT     │  │    GEMINI AGENT        ││
│  │   MODULE     │  │   PROCESSOR     │  │    (AI Engine)         ││
│  │              │  │                 │  │                        ││
│  │ • JWT Tokens │  │ • PDF Extract   │  │ • Answer Generation    ││
│  │ • Bcrypt     │  │ • Text Chunking │  │ • Context Analysis     ││
│  │ • RBAC       │  │ • Embeddings    │  │ • Source Attribution   ││
│  └──────────────┘  │ • Vector Search │  └────────────────────────┘│
│                    └─────────────────┘                              │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼────────┐ ┌──────▼────────┐ ┌──────▼────────┐
│  LOCAL STORAGE │ │  VECTOR DB    │ │  GOOGLE API   │
│                │ │               │ │               │
│ • users.json   │ │ • FAISS Index │ │ • Gemini Pro  │
│ • uploads/     │ │ • Embeddings  │ │ • LLM Service │
│   (PDFs)       │ │ • Metadata    │ │               │
└────────────────┘ └───────────────┘ └───────────────┘
```

---

## 🔄 Data Flow - Upload Document

```
┌─────────┐
│  ADMIN  │
│  USER   │
└────┬────┘
     │
     │ 1. Upload PDF
     ▼
┌─────────────────┐
│   FastAPI       │
│   /documents/   │
│   upload        │
└────┬────────────┘
     │
     │ 2. Validate & Save
     ▼
┌─────────────────┐         ┌──────────────────┐
│  uploads/       │         │  Document        │
│  filename.pdf   │────────▶│  Processor       │
└─────────────────┘         └────┬─────────────┘
                                 │
                                 │ 3. Extract Text
                                 ▼
                            ┌─────────────────┐
                            │  PDF Reader     │
                            │  (PyPDF2)       │
                            └────┬────────────┘
                                 │
                                 │ 4. Chunk Text
                                 ▼
                            ┌─────────────────┐
                            │  Text Chunks    │
                            │  [500 words]    │
                            └────┬────────────┘
                                 │
                                 │ 5. Generate Embeddings
                                 ▼
                            ┌─────────────────┐
                            │  Sentence       │
                            │  Transformer    │
                            └────┬────────────┘
                                 │
                                 │ 6. Store in Index
                                 ▼
                            ┌─────────────────┐
                            │  FAISS Vector   │
                            │  Database       │
                            │  + Metadata     │
                            └─────────────────┘
                                 │
                                 │ 7. Confirm Success
                                 ▼
                            ┌─────────────────┐
                            │  Response:      │
                            │  "Document      │
                            │  processed"     │
                            └─────────────────┘
```

---

## 💬 Data Flow - Ask Question

```
┌─────────┐
│  USER   │
└────┬────┘
     │
     │ 1. Ask Question
     │    "What is the vacation policy?"
     ▼
┌─────────────────┐
│   FastAPI       │
│   /ask          │
└────┬────────────┘
     │
     │ 2. Process Query
     ▼
┌─────────────────┐
│  Document       │
│  Processor      │
└────┬────────────┘
     │
     │ 3. Generate Query Embedding
     ▼
┌─────────────────┐
│  Sentence       │
│  Transformer    │
│  (Embedding)    │
└────┬────────────┘
     │
     │ 4. Search Similar Chunks
     ▼
┌─────────────────┐
│  FAISS Vector   │
│  Search         │
│  (Top 5 Results)│
└────┬────────────┘
     │
     │ 5. Retrieve Context
     │    [Chunk 1, Chunk 2, Chunk 3...]
     ▼
┌─────────────────┐
│  Gemini Agent   │
└────┬────────────┘
     │
     │ 6. Build Prompt
     │    Context + Question
     ▼
┌─────────────────┐
│  Google Gemini  │
│  API            │
│  (LLM)          │
└────┬────────────┘
     │
     │ 7. Generate Answer
     ▼
┌─────────────────┐
│  Response:      │
│  • Answer Text  │
│  • Sources      │
│  • Confidence   │
└────┬────────────┘
     │
     │ 8. Return to User
     ▼
┌─────────────────┐
│  Chat UI        │
│  Display Answer │
└─────────────────┘
```

---

## 🔐 Authentication Flow

```
┌─────────┐
│  USER   │
└────┬────┘
     │
     │ 1. Submit Credentials
     │    username + password
     ▼
┌─────────────────┐
│   /token        │
│   (Login)       │
└────┬────────────┘
     │
     │ 2. Load users.json
     ▼
┌─────────────────┐
│  User Database  │
│  (JSON)         │
└────┬────────────┘
     │
     │ 3. Verify Password
     ▼
┌─────────────────┐
│  Bcrypt Hash    │
│  Comparison     │
└────┬────────────┘
     │
     │ 4. Generate JWT Token
     ▼
┌─────────────────┐
│  JWT Token      │
│  {sub, role,    │
│   exp}          │
└────┬────────────┘
     │
     │ 5. Return Token
     ▼
┌─────────────────┐
│  Browser        │
│  Store Token    │
└────┬────────────┘
     │
     │ 6. Include in Headers
     │    Authorization: Bearer <token>
     ▼
┌─────────────────┐
│  Future API     │
│  Requests       │
└─────────────────┘
```

---

## 🔒 Role-Based Access Control

```
                    ┌─────────────────┐
                    │   USER LOGIN    │
                    └────────┬────────┘
                             │
                   ┌─────────▼─────────┐
                   │  Check JWT Token  │
                   └─────────┬─────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
        ┌───────▼────────┐       ┌───────▼────────┐
        │   ADMIN ROLE   │       │   USER ROLE    │
        └───────┬────────┘       └───────┬────────┘
                │                        │
    ┌───────────┼───────────┐           │
    │           │           │           │
┌───▼───┐  ┌───▼────┐  ┌──▼─────┐  ┌──▼──────┐
│Upload │  │Delete  │  │Create  │  │  Ask    │
│Docs   │  │Docs    │  │Users   │  │Questions│
└───────┘  └────────┘  └────────┘  └─────────┘
    │           │           │           │
    └───────────┴───────────┴───────────┘
                │
        ┌───────▼────────┐
        │  View Documents│
        │  List          │
        └────────────────┘
```

---

## 📊 Component Interaction Map

```
┌──────────────────────────────────────────────────────────┐
│                      config.py                           │
│              (Settings & Environment)                    │
└─────────┬────────────────────────────────────────────────┘
          │ provides settings to
          ▼
┌─────────────────────────────────────────────────────────┐
│                       main.py                            │
│                  (FastAPI Application)                   │
└──┬────────────────┬────────────────┬─────────────────┬──┘
   │                │                │                 │
   │ uses           │ uses           │ uses            │ uses
   ▼                ▼                ▼                 ▼
┌─────────┐  ┌──────────────┐  ┌──────────┐  ┌──────────────┐
│ auth.py │  │ document_    │  │ gemini_  │  │  models.py   │
│         │  │ processor.py │  │ agent.py │  │              │
│• Login  │  │              │  │          │  │• User        │
│• JWT    │  │• PDF Extract │  │• Gemini  │  │• Question    │
│• RBAC   │  │• Embeddings  │  │• Answers │  │• Document    │
└─────────┘  │• FAISS       │  └──────────┘  │• Token       │
             └──────────────┘                 └──────────────┘
                    │
                    │ reads/writes
                    ▼
        ┌───────────────────────┐
        │  PERSISTENT STORAGE   │
        │                       │
        │ • users.json          │
        │ • uploads/            │
        │ • vector_db/          │
        └───────────────────────┘
```

---

## 🎯 Request Lifecycle

```
1. Browser Request
   │
   ▼
2. FastAPI Receives
   │
   ▼
3. Check Authentication (JWT)
   │
   ├─── Invalid ──▶ 401 Unauthorized
   │
   ▼
4. Check Authorization (Role)
   │
   ├─── Forbidden ──▶ 403 Forbidden
   │
   ▼
5. Validate Request Data (Pydantic)
   │
   ├─── Invalid ──▶ 422 Validation Error
   │
   ▼
6. Execute Business Logic
   │
   ├─── Document Upload ──▶ Process PDF
   ├─── Ask Question ──▶ Search + AI
   └─── Other Operations
   │
   ▼
7. Format Response
   │
   ▼
8. Return to Browser
```

---

## 📈 Scalability Considerations

```
Current Architecture:
┌─────────┐
│ Single  │
│ Server  │
└────┬────┘
     │
┌────▼────┐
│ Local   │
│ Storage │
└─────────┘

Future Scaling:
┌─────────────────┐
│  Load Balancer  │
└────┬────────────┘
     │
┌────┼────────┬────────┐
│    │        │        │
▼    ▼        ▼        ▼
Server1  Server2  Server3
     │        │        │
     └────────┼────────┘
              │
        ┌─────▼──────┐
        │ PostgreSQL │
        │ S3 Storage │
        │ Redis Cache│
        └────────────┘
```

This comprehensive diagram set shows you exactly how the system works! Let me know if you need any clarification.
