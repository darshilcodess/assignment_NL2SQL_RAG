# 📊 GST RAG & Invoice NL2SQL System

A production-ready Enterprise AI solution that combines **Retrieval-Augmented Generation (RAG)** for unstructured GST knowledge and **Natural Language to SQL (NL2SQL)** for structured invoice analytics.

---

## 🌟 Key Features

- **🧠 Intelligent Orchestration**: Automatically classifies user intent to route queries to the RAG engine, NL2SQL engine, or a hybrid of both.
- **📄 RAG (Retrieval-Augmented Generation)**:
  - Automated PDF ingestion from `gst_docs/` using a watchdog service.
  - High-performance vector search using **Qdrant**.
  - Context-aware answering using OpenAI's latest models.
- **📈 NL2SQL (Natural Language to SQL)**:
  - Convert natural language queries into complex PostgreSQL queries.
  - Securely handles structured invoice data with built-in guardrails.
  - Supports dynamic XML-to-SQL pipeline for invoice processing.
- **🛡️ Enterprise-Grade Guardrails**:
  - Semantic and regex-based prompt injection protection.
  - Read-only SQL generation to prevent data modification.
  - "I don't know" fallback for out-of-context queries.
- **🎨 Modern UI**: Slick, glassmorphism-inspired React dashboard with real-time chat and document management.

---

## 🛠️ Technology Stack

| Layer               | Technologies                                                  |
| :------------------ | :------------------------------------------------------------ |
| **Frontend**  | React, Vite, Vanilla CSS (Glassmorphism), Lucide Icons        |
| **Backend**   | FastAPI (Python), Uvicorn, SQLAlchemy                         |
| **AI/ML**     | OpenAI (GPT-4o, text-embedding-3-small), LangChain principles |
| **Databases** | PostgreSQL (Relational), Qdrant (Vector)                      |
| **DevOps**    | Docker, Docker Compose, Python Watchdog                       |

---

## 📂 Project Structure

```text
.
├── client/              # React Frontend (Vite + Glassmorphism UI)
├── server/              # FastAPI Backend
│   ├── app/
│   │   ├── api/         # FastAPI Routes (Chat, Invoices, GST Docs)
│   │   ├── services/    # Core Services (RAG, NL2SQL, Orchestration)
│   │   ├── ingestion/   # File Parsers & Watchdog Services
│   │   ├── db/          # Database Models & Sessions
│   │   └── prompts/     # System Prompt Management
├── gst_docs/            # Directory for GST PDF Documents (Auto-ingested)
├── docker-compose.yml   # Multi-container Orchestration
└── .env.example         # Environment Variable Template
```

---

## 🚀 Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) & [Docker Compose](https://docs.docker.com/compose/)
- [OpenAI API Key](https://platform.openai.com/)

### 1. Environment Configuration

Create a `.env` file in the root directory:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Database Configuration (Defaults for Docker)
POSTGRES_USER=admin
POSTGRES_PASSWORD=password123
POSTGRES_DB=gst_invoice_db

# Connection URLs
DATABASE_URL=postgresql://admin:password123@db:5432/gst_invoice_db
QDRANT_URL=http://qdrant:6333
```

### 2. Launch with Docker (Recommended)

Run the entire stack with a single command:

```bash
docker-compose up --build
```

- **Frontend**: [http://localhost:5173](http://localhost:5173)
- **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Qdrant Dashboard**: [http://localhost:6333/dashboard](http://localhost:6333/dashboard)

### 3. Local Development Setup

If you prefer running components individually:

**Backend:**

```bash
cd server
python -m venv venv
source venv/bin/activate  # Or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd client
npm install
npm run dev
```

---

## 🔍 System Workflows

### Ingestion Pipeline

1. **GST PDFs**: Dropped into `gst_docs/` -> Watchdog detects -> Chunking -> OpenAI Embeddings -> Qdrant.
2. **Invoices**: Uploaded via UI -> GPT-4o extracts structured data (XML) -> Parsed into PostgreSQL.

### Query Flow

1. User enters: *"What is the GST rate for textiles and how many invoices exceed ₹50,000?"*
2. **Orchestrator** classifies as `HYBRID`.
3. **RAG Service** fetches textile rates from GST PDFs.
4. **NL2SQL Service** queries PostgreSQL for invoice counts.
5. **Orchestrator** merges and cleans the response for the user.

---

## 📝 Example Queries

- **RAG**: "Which services are exempt from GST under the 2017 Act?"
- **NL2SQL**: "Show me the total tax collected in December 2023."
- **Hybrid**: "According to GST law, is electronic manufacturing eligible for input credit, and what is the total value of electronic invoices recorded?"
