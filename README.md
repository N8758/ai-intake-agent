# 🤖 AI Intake Agent Pipeline for Healthcare CRM Automation

An AI-powered healthcare CRM automation system that processes patient and healthcare lead records, classifies them using multiple AI agents, generates personalized follow-up messages, creates CRM payloads, and visualizes results through an interactive Streamlit dashboard.

---

# 📌 Features

- CSV Upload & Processing
- AI-Powered Data Enrichment
- Multi-Agent AI Pipeline
- Lead & Patient Classification
- Priority Assignment
- AI Decision Making
- AI Reasoning Generation
- Personalized Message Generation
- CRM Payload Generation
- PostgreSQL Database Integration
- FastAPI REST APIs
- Streamlit Dashboard
- Processing Logs
- Error Handling

---

# 🏗️ System Architecture

```
                CSV Upload
                     │
                     ▼
             FastAPI Backend
                     │
                     ▼
            Ingestion Service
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

---

# 🚀 Technology Stack

## Backend

- FastAPI
- Python
- SQLAlchemy
- Pydantic

## Frontend

- Streamlit
- Pandas

## Database

- PostgreSQL

## AI

- Google Gemini
- Groq LLM

## Deployment

- Render
- Streamlit Cloud

---

# 📂 Project Structure

```
AI-Agent-Pipeline
│
├── app/
│   ├── agents/
│   ├── api/
│   ├── crm/
│   ├── database/
│   ├── ingestion/
│   ├── llm/
│   ├── middleware/
│   ├── output/
│   ├── schemas/
│   ├── services/
│   ├── templates/
│   └── utils/
│
├── frontend/
│
├── docs/
│
├── demo/
│
├── requirements.txt
├── README.md
└── .env
```

---

# 🤖 AI Agents

## 1. Classifier Agent

Determines whether the incoming record is:

- New Lead
- Existing Patient
- Follow-up Patient

---

## 2. Priority Agent

Assigns:

- LOW
- MEDIUM
- HIGH

priority based on AI analysis.

---

## 3. Decision Agent

Determines the next action.

Example:

- Schedule Appointment
- Immediate Follow-up
- Contact Sales
- Manual Review

---

## 4. Reasoning Agent

Explains why the AI selected a particular decision.

Example:

> Patient requested urgent consultation. High priority assigned due to immediate medical requirement.

---

## 5. Message Agent

Generates personalized follow-up communication.

Example:

> Dear John, thank you for contacting our healthcare center. Our team will contact you shortly.

---

## 6. Summary Agent

Creates a short summary of the processed record.

---

# 📊 Database Tables

- records
- reasoning_logs
- generated_messages
- crm_payloads
- processing_logs

---

# 📤 API Endpoints

## Upload CSV

```
POST /pipeline/upload
```

---

## Records

```
GET /records
```

---

## CRM Payloads

```
GET /crm
```

---

## Generated Messages

```
GET /messages
```

---

## Reasoning Logs

```
GET /reasoning
```

---

## Processing Logs

```
GET /logs
```

---

# 📈 Processing Flow

```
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
Decision Making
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

# 💻 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/ai-agent-pipeline.git
```

Install dependencies

```bash
pip install -r requirements.txt
```

Configure environment variables

```
DATABASE_URL=postgresql://username:password@localhost:5432/ai_pipeline
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
LLM_PROVIDER=groq
```

Run Backend

```bash
uvicorn app.main:app --reload
```

Run Frontend

```bash
streamlit run Home.py
```

---

# 📊 Dashboard Modules

- Dashboard
- Records
- AI Agent Reasoning
- Generated Messages
- CRM Output
- Processing Logs

---

# 🔐 Security

- Environment Variables
- Database Persistence
- Input Validation
- Error Logging
- API Exception Handling

---

# 🚀 Future Improvements

- Authentication & Authorization
- Role-Based Access Control
- Docker Support
- Kubernetes Deployment
- Background Queue Processing
- Multi-Tenant Support
- Email & SMS Integration
- FHIR API Integration

---

# 👨‍💻 Author

**Nilesh Pulate**

Full Stack AI Developer

Tech Stack:
- Python
- FastAPI
- Streamlit
- PostgreSQL
- SQLAlchemy
- React
- AI Agents
- Gemini
- Groq

---

# 📄 License

This project is developed for educational purposes and AI agent pipeline demonstrations.
