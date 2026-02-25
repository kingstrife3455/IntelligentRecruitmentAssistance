# TalentScout AI

TalentScout AI is an advanced, asynchronous, multi-agent recruitment platform designed to enforce HR compliance, eliminate unconscious bias, and intelligently evaluate candidates using a "Human-in-the-Loop" (HITL) architecture.

## Architecture

- **Frontend**: React (Vite) + TailwindCSS
- **Backend**: Python (FastAPI)
- **Orchestration**: LangGraph
- **Database**: SQLite (LangGraph Checkpoints)
- **Vector Store**: ChromaDB
- **LLM**: Google Gemini 2.5 Flash
- **Search**: Tavily API

## Prerequisites

- Python 3.10+
- Node.js 18+
- Google Cloud API Key (Gemini)
- Tavily API Key

## Setup Instructions

### 1. Backend Setup

1.  Navigate to the `backend` directory:
    ```bash
    cd backend
    ```
2.  Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4.  Download the Spacy model for PII stripping:
    ```bash
    python -m spacy download en_core_web_lg
    ```
5.  Configure Environment Variables:
    - Copy `.env.template` to `.env`:
        ```bash
        cp .env.template .env
        ```
    - Open `.env` and fill in your `GOOGLE_API_KEY` and `TAVILY_API_KEY`.

### 2. RAG Data Ingestion

1.  Place your Company HR Guidelines (PDF/TXT) in `backend/data/hr_guidelines/`.
2.  Place your Technical Documentation (PDF/TXT) in `backend/data/tech_knowledge/`.
3.  Run the ingestion script:
    ```bash
    # From the backend directory
    python -m app.rag.ingest
    ```
    *Note: If you have no documents yet, the system applies default rules.*

### 3. Frontend Setup

1.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```

## Running the Application

### Start the Backend
From the `backend` directory:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API Documentation will be available at: http://localhost:8000/docs

### Start the Frontend
From the `frontend` directory:
```bash
npm run dev
```
Access the UI at: http://localhost:5173

## Usage Flow
1.  Open the React UI.
2.  Paste a Job Description and a Candidate CV.
3.  Click "Start Analysis".
4.  The system will:
    - Analyze JD for compliance rules.
    - Anonymize the CV (stripping PII).
    - Score the candidate.
    - Verify company existence (if shortlisted).
    - Generate interview questions (if verified).
    - Compile a report.
5.  If the candidate is flagged or requires review, the status will change to "Manager Review".
6.  The Manager can Approve or Request Revision via the dashboard.
