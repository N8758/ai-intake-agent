# 🤖 AI Intake Agent Pipeline for Healthcare CRM Automation

An AI-powered healthcare intake pipeline that automates patient and healthcare lead processing using Large Language Models (LLMs). The system ingests records from CSV files, enriches and validates data, classifies patients, generates personalized follow-up messages, creates CRM-ready payloads, and visualizes the complete processing pipeline through an interactive dashboard.

---

# 🚀 Features

- CSV Record Upload
- AI-Powered Data Validation
- Data Enrichment
- Healthcare Lead & Patient Classification
- Priority Assignment
- AI Decision Making
- Confidence Scoring
- AI Reasoning Generation
- Personalized Follow-up Message Generation
- CRM Payload Generation
- PostgreSQL Database Integration
- FastAPI REST API
- Interactive Streamlit Dashboard
- Processing Logs & Audit Trail
- Multi-LLM Support (Gemini + Groq)

---

# 🏗️ System Architecture

```text
                CSV Upload
                     │
                     ▼
              FastAPI Backend
                     │
                     ▼
           Record Ingestion Service
                     │
                     ▼
            Data Validation Agent
                     │
                     ▼
          AI Classification Agent
                     │
                     ▼
        AI Decision & Priority Engine
                     │
                     ▼
     AI Reasoning & Summary Generation
                     │
                     ▼
      Personalized Message Generation
                     │
                     ▼
          PostgreSQL Database
                     │
                     ▼
         CRM Payload Generation
                     │
                     ▼
          Streamlit Dashboard
```

---

# 🧠 AI Pipeline

The AI pipeline processes every uploaded healthcare record through multiple stages:

1. Data Validation
2. Data Enrichment
3. Classification
4. Priority Assignment
5. Decision Generation
6. Confidence Score Calculation
7. AI Reasoning Generation
8. Personalized Follow-up Message Generation
9. CRM Payload Creation
10. Database Storage
11. Dashboard Visualization

---

# 🛠 Technology Stack

## Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic

## Database

- PostgreSQL

## AI Models

- Google Gemini
- Groq LLM

## Dashboard

- Streamlit
- Pandas

## Deployment

- Render
- Streamlit Cloud

---

# 📂 Project Structure

```text
AI-Intake-Agent/
│
├── app/
│   ├── agents/
│   ├── api/
│   ├── crm/
│   ├── database/
│   ├── ingestion/
│   ├── llm/
│   ├── output/
│   ├── schemas/
│   ├── services/
│   ├── templates/
│   ├── utils/
│   └── main.py
│
├── frontend/
│
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

---

# 🤖 AI Components

## Validation Agent

- Validates incoming healthcare records
- Detects missing or invalid fields
- Ensures data consistency

---

## Classification Agent

Classifies records into categories such as:

- New Patient
- Existing Patient
- Follow-up Patient
- Healthcare Lead

---

## Priority Engine

Assigns:

- LOW
- MEDIUM
- HIGH

priority using AI analysis.

---

## Decision Engine

Determines the next recommended action.

Examples:

- Schedule Appointment
- Immediate Follow-up
- Manual Review
- Contact Care Team

---

## Reasoning Generator

Explains why the AI made its decision.

Example:

> Patient reported severe chest pain requiring immediate medical attention. High priority assigned for urgent follow-up.

---

## Message Generator

Creates personalized patient communication.

Example:

> Dear John, thank you for contacting our healthcare center. Our medical team will contact you shortly.

---

## Summary Generator

Generates a concise summary for CRM and dashboard display.

---

# 🗄 Database Tables

- records
- reasoning_logs
- generated_messages
- crm_payloads
- processing_logs

---

# 🌐 REST API

## Upload CSV

```http
POST /pipeline/upload
```

## Get Records

```http
GET /records
```

## Get CRM Payloads

```http
GET /crm
```

## Get Messages

```http
GET /messages
```

## Get Reasoning Logs

```http
GET /reasoning
```

## Get Processing Logs

```http
GET /logs
```

---

# 📊 Dashboard

The Streamlit dashboard provides:

- Upload Records
- Dashboard Analytics
- Patient Records
- AI Reasoning
- Generated Messages
- CRM Payloads
- Processing Logs

---

# 🔄 Processing Flow

```text
CSV Upload
      │
      ▼
Validation
      │
      ▼
Enrichment
      │
      ▼
Classification
      │
      ▼
Priority Assignment
      │
      ▼
Decision Generation
      │
      ▼
Reasoning Generation
      │
      ▼
Message Generation
      │
      ▼
Summary Generation
      │
      ▼
Database Storage
      │
      ▼
CRM Payload Generation
      │
      ▼
Dashboard Visualization
```

---

# ⚙ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/ai-intake-agent.git
```

Install dependencies

```bash
pip install -r requirements.txt
```

Configure environment variables

```env
DATABASE_URL=postgresql://username:password@localhost:5432/ai_intake_agent

LLM_PROVIDER=groq

GROQ_API_KEY=your_groq_api_key

GROQ_MODEL=llama-3.3-70b-versatile

GEMINI_API_KEY=your_gemini_api_key

GEMINI_MODEL=gemini-2.5-flash
```

Run Backend

```bash
uvicorn app.main:app --reload
```

Run Dashboard

```bash
streamlit run Home.py
```

---

# 🚀 Deployment

## Backend

- Render

## Dashboard

- Streamlit Cloud

## Database

- PostgreSQL

---

# 🔒 Security

- Environment Variables
- Input Validation
- Error Handling
- Processing Logs
- Database Persistence
- Secure API Configuration

---

# 🔮 Future Improvements

- JWT Authentication
- Role-Based Access Control (RBAC)
- Docker Support
- Kubernetes Deployment
- Background Task Queue
- Email & SMS Notifications
- FHIR API Integration
- Multi-Tenant Architecture

---

# 👨‍💻 Author

**Nilesh Pulate**

**Full Stack AI Developer**

### Skills

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Streamlit
- React
- AI Agents
- Google Gemini
- Groq LLM

---

# 📄 License

This project is developed for educational purposes and AI-powered healthcare automation demonstrations.
