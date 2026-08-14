# Ledger Banking AI Platform

## Project Overview
The Ledger Banking AI Platform is an intelligent banking interface designed to assist both Customers and Relationship Managers (RMs). It leverages Ollama LLMs to summarize spend analytics, triage customer tickets, dynamically generate collection scripts, and answer banking FAQs using Retrieval-Augmented Generation (RAG).

## Problem Statement
Banking professionals waste significant time manually synthesizing customer data, transaction histories, and loan statuses to prepare for client interactions. Furthermore, customers struggle to find accurate product information in dense FAQs, leading to unnecessary support tickets. When tickets are needed, there is often no intelligent triage to separate trivial questions from genuine account issues. This platform aims to solve this by introducing an AI-first approach where data is actively analyzed and synthesized into actionable insights for both Relationship Managers (RMs) and Customers.

## Modules & Live URLs
The project is split into two core modules deployed in the cloud:

- **Frontend (React / Vite)**
  - Client URL: `https://ledger-banking-ai-platform-bntx.vercel.app`
  - *(Note: Please update this URL if your Vercel domain is different)*
  
- **Backend (FastAPI / Python)**
  - Unified server URL: `http://localhost:5842`
  - Handles authentication, MongoDB operations, general AI generation (F1, F2, F4), and ChromaDB semantic search for the FAQ Chatbot (F3).

## Final Project Architecture
```mermaid
graph TD
    User([End User]) -->|Interacts with UI| Frontend(Frontend: Vercel React App)
    Frontend -->|REST API| FastapiBackend(FastAPI Backend)
    FastapiBackend -->|CRUD Operations| MongoDB[(MongoDB Atlas)]
    FastapiBackend -->|AI Generation| OllamaAPI[Ollama API]
    FastapiBackend -->|Vector Search| ChromaDB[(ChromaDB Vector Database)]
```

---

## 1. AI Collections Call-Script Generator (F1)

**What AI Concepts we use:**
- **Structured Prompt Engineering & Few-Shot Prompting:** We use Ollama to transform raw overdue loan data into a strictly formatted 5-part JSON structure (Greeting, Reason, Status, Action, Conclusion). This forces the LLM to balance empathy with financial urgency predictably.

**Workflow Diagram:**
```mermaid
sequenceDiagram
    User->>Frontend: Select Overdue Loan
    Frontend->>FastAPI Backend: POST /api/collections/generate
    FastAPI Backend->>MongoDB: Fetch Loan & Customer Data
    FastAPI Backend->>Ollama API: Send Prompt + Context
    Ollama API-->>FastAPI Backend: Return Structured JSON Script
    FastAPI Backend-->>Frontend: Send Script
    Frontend-->>User: Display Script UI
```

---

## 2. AI Monthly Spend Brief (F2)

**What AI Concepts we use:**
- **AI Anomaly Detection & Summarization:** We use Ollama to analyze an array of the customer's last 30 days of transactions. The AI acts as a financial analyst, identifying unusual spending spikes across categories and returning a strictly formatted markdown brief with actionable insights.

**Workflow Diagram:**
```mermaid
sequenceDiagram
    User->>Frontend: Open Spend Analytics
    Frontend->>FastAPI Backend: GET /api/analytics/transactions/:id
    FastAPI Backend->>MongoDB: Fetch Transactions
    FastAPI Backend->>Ollama API: Request Anomaly Analysis
    Ollama API-->>FastAPI Backend: Return Structured Brief
    FastAPI Backend-->>Frontend: Send Data
    Frontend-->>User: Display Formatted Brief
```

---

## 3. Product AI Assistant & RAG Chatbot (F3)

**What AI Concepts we use:**
- **Intent Classification:** LLM evaluates the user's message and strictly categorizes it (e.g., `GENERAL_CONVERSATION`, `FAQ_QUERY`, `UNKNOWN`) to intelligently route the software flow.
- **Text Embeddings:** We use Ollama Embeddings to convert textual bank policies into mathematical vectors.
- **Retrieval-Augmented Generation (RAG):** We search a Vector Database (ChromaDB) for context, and force the Ollama LLM to answer the customer based *exclusively* on that retrieved context, strictly preventing AI hallucinations.

**Workflow Diagram:**
```mermaid
graph TD
    A[User Message] --> B{Deterministic Filter}
    B -->|Match| C[General/Out-of-Scope Response]
    B -->|No Match| D[LLM Intent Classifier]
    D -->|FAQ_QUERY| E[Generate Embedding]
    E --> F[ChromaDB Search]
    F -->|High Confidence| G[LLM Grounded Answer]
    F -->|Low Confidence| H[Offer RM Ticket]
    D -->|UNKNOWN| I{Banking Issue?}
    I -->|Yes| H
    I -->|No| C
```

---

## 4. RM Morning Brief Dashboard (F4)

**What AI Concepts we use:**
- **Data Synthesis and Entity Deduplication:** We use Ollama to consolidate vast amounts of overlapping data. If a single customer has an overdue loan, a flagged transaction, and a pending support ticket, the AI synthesizes these 3 distinct database records into 1 holistic, prioritized morning action item for the Relationship Manager.

**Workflow Diagram:**
```mermaid
sequenceDiagram
    User->>Frontend: View Dashboard
    Frontend->>FastAPI Backend: Fetch Morning Brief
    FastAPI Backend->>MongoDB: Fetch Loans, Txns, Tickets
    FastAPI Backend->>FastAPI Backend: Group by Customer ID
    FastAPI Backend->>Ollama API: Request Synthesis
    Ollama API-->>FastAPI Backend: Return Prioritized Brief
    FastAPI Backend-->>Frontend: Display Dashboard
```
