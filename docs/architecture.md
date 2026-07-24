# AI Agent Pipeline - Architecture

## Overview

The AI Agent Pipeline is a healthcare CRM automation system that processes healthcare leads and patient records using multiple AI agents. The system enriches incoming records, classifies them, assigns priorities, generates AI reasoning and personalized messages, creates CRM payloads, and stores all results in PostgreSQL.

## Architecture

```
                CSV Upload
                     │
                     ▼
             FastAPI Backend
                     │
                     ▼
          Ingestion & Validation
                     │
                     ▼
           Enrichment Service
                     │
                     ▼
      Classification Service
      ├── Classifier Agent
      ├── Priority Agent
      ├── Decision Agent
      ├── Reasoning Agent
      └── Validation Agent
                     │
                     ▼
          Messaging Service
      ├── Message Agent
      └── Summary Agent
                     │
                     ▼
          PostgreSQL Database
                     │
                     ▼
             CRM Payload Service
                     │
                     ▼
           Streamlit Dashboard
```

## Components

- FastAPI Backend
- Streamlit Frontend
- PostgreSQL Database
- Groq/Gemini LLM
- CRM Service
- Logging Service

## Database Tables

- records
- reasoning_logs
- generated_messages
- crm_payloads
- processing_logs