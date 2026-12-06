# 🤖 AI Intake Agent Pipeline for Healthcare CRM Automation

\<p align="center">   \<strong>An AI-powered healthcare intake pipeline for intelligent patient processing, data enrichment, and CRM automation.\</strong> \</p>

\<p align="center">   \<a href="[https://github.com/N8758/ai-intake-agent](https://github.com/N8758/ai-intake-agent)">     \<img src="[https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge\&logo=github)" alt="GitHub">   \</a>   \<img src="[https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python">   \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge\&logo=fastapi\&logoColor=white)" alt="FastAPI">   \<img src="[https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge\&logo=postgresql\&logoColor=white)" alt="PostgreSQL">   \<img src="[https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge\&logo=streamlit\&logoColor=white)" alt="Streamlit">   \<img src="[https://img.shields.io/badge/AI-Gemini%20%7C%20Groq-8E75B2?style=for-the-badge](https://img.shields.io/badge/AI-Gemini%20%7C%20Groq-8E75B2?style=for-the-badge)" alt="AI Providers"> \</p>

---

## 📌 Overview

**AI Intake Agent** is an AI-powered healthcare intake and CRM automation platform designed to simplify patient and healthcare lead processing.

The system uses Large Language Models (LLMs) and modular AI agents to transform incoming healthcare records into structured, validated, and actionable information.

It automates the complete intake workflow, including CSV ingestion, data validation, enrichment, classification, priority assignment, AI decision-making, reasoning generation, personalized communication, and CRM payload creation.

The platform combines a **FastAPI backend, PostgreSQL database, Groq and Google Gemini AI providers, and an interactive Streamlit dashboard**.

## ✨ Key Features

- 📂 **CSV Record Upload** – Import healthcare patient and lead records.
- ✅ **AI-Powered Data Validation** – Detect missing, invalid, and inconsistent fields.
- 🔍 **Data Enrichment** – Improve incoming records using available information.
- 🧠 **Intelligent Classification** – Categorize patients and healthcare leads.
- 🚦 **Priority Assignment** – Assign LOW, MEDIUM, and HIGH priority.
- 🤖 **AI Decision Engine** – Recommend appropriate next actions.
- 📊 **Confidence Scoring** – Generate confidence scores for AI outputs.
- 💡 **AI Reasoning** – Explain generated classifications and decisions.
- ✉️ **Personalized Messages** – Generate follow-up communication drafts.
- 🔗 **CRM Integration** – Create structured CRM-ready payloads.
- 🗄️ **Database Persistence** – Store processed records and generated results.
- ⚡ **REST API** – Expose processing functionality through FastAPI.
- 📈 **Interactive Dashboard** – Visualize records, analytics, and pipeline results.
- 📝 **Audit Trail** – Track processing activity and AI reasoning.
- 🔄 **Multi-LLM Support** – Integrate Google Gemini and Groq.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[CSV Upload] --> B[FastAPI Backend]
    B --> C[Record Ingestion Service]
    C --> D[Data Validation Agent]
    D --> E[Data Enrichment]
    E --> F[AI Classification Agent]
    F --> G[Priority Engine]
    G --> H[AI Decision Engine]
    H --> I[Reasoning and Summary]
    I --> J[Message Generator]
    J --> K[CRM Payload Generator]
    K --> L[(PostgreSQL Database)]
    L --> M[Streamlit Dashboard]

    N[Groq LLM] <--> F
    O[Google Gemini] <--> F
    N <--> H
    O <--> H
    N <--> I
    O <--> I
    N <--> J
    O <--> J
```

## 🔄 AI Processing Pipeline

Every uploaded healthcare record passes through a sequence of processing stages:

| Step | Component            | Responsibility                                |
| ---- | -------------------- | --------------------------------------------- |
| 01   | Record Ingestion     | Read and normalize uploaded CSV records       |
| 02   | Data Validation      | Identify missing and invalid information      |
| 03   | Data Enrichment      | Enrich available record information           |
| 04   | Classification Agent | Identify patient or lead categories           |
| 05   | Priority Engine      | Assign LOW, MEDIUM, or HIGH priority          |
| 06   | Decision Engine      | Recommend the next action                     |
| 07   | Confidence Scoring   | Calculate confidence for AI-generated results |
| 08   | Reasoning Generator  | Explain AI decisions                          |
| 09   | Message Generator    | Create personalized follow-up messages        |
| 10   | Summary Generator    | Generate concise record summaries             |
| 11   | CRM Generator        | Create structured CRM payloads                |
| 12   | Database Storage     | Persist records and processing history        |
| 13   | Dashboard            | Display analytics and processing results      |

## 🧠 AI Components

### 1. Validation Agent

- Validates incoming healthcare records.
- Detects missing or invalid fields.
- Checks data consistency.
- Identifies records requiring manual review.

### 2. Classification Agent

Classifies incoming records into categories such as:

- New Patient
- Existing Patient
- Follow-up Patient
- Healthcare Lead

### 3. Priority Engine

Assigns priority levels:

- **LOW** – Normal processing.
- **MEDIUM** – Follow-up may be required.
- **HIGH** – Requires prompt attention.

Priority assignment is intended for intake workflow management, not clinical diagnosis or emergency triage.

### 4. Decision Engine

Determines the recommended next action based on available record information.

Examples:

- Schedule Appointment
- Immediate Follow-up
- Manual Review
- Contact Care Team

### 5. Reasoning Generator

Generates explanations describing why the AI produced a particular classification or recommendation.

Example:

> The submitted record contains information requiring prompt review. The system assigned a high workflow priority for follow-up.

### 6. Message Generator

Creates personalized communication drafts.

Example:

> Dear John, thank you for contacting our healthcare center. Our team will review your request and contact you shortly.

### 7. Summary Generator

Produces concise summaries for CRM records and dashboard visualization.

## 🛠️ Technology Stack

### Backend

- [Python](https://www.python.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Pydantic](https://docs.pydantic.dev/)

### Database

- [PostgreSQL](https://www.postgresql.org/)

### AI Providers

- [Google Gemini](https://ai.google.dev/)
- [Groq](https://groq.com/)

### Dashboard and Data Processing

- [Streamlit](https://streamlit.io/)
- [Pandas](https://pandas.pydata.org/)

### Development Tools

- [Git](https://git-scm.com/)
- [GitHub](https://github.com/)
- [Visual Studio Code](https://code.visualstudio.com/)

## 📂 Project Structure

```text
AI-Intake-Agent/
│
├── app/
│   ├── agents/
│   │   ├── classifier.py
│   │   ├── decision.py
│   │   ├── message.py
│   │   ├── priority.py
│   │   ├── reasoning.py
│   │   ├── summary.py
│   │   ├── validation.py
│   │   └── workflow.py
│   │
│   ├── api/
│   │   ├── crm.py
│   │   ├── health.py
│   │   ├── jobs.py
│   │   ├── logs.py
│   │   ├── messages.py
│   │   ├── pipeline.py
│   │   └── reasoning.py
│   │
│   ├── crm/
│   ├── database/
│   ├── fhir/
│   ├── ingestion/
│   ├── llm/
│   ├── middleware/
│   ├── schemas/
│   ├── services/
│   ├── templates/
│   └── utils/
│
├── database/
│   └── schema.sql
│
├── demo/
├── docs/
│
├── frontend/
│   ├── components/
│   └── pages/
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## 🗄️ Database Design

The application uses a relational database to manage healthcare records and AI processing results.

Core data entities include:

| Table                | Purpose                                    |
| -------------------- | ------------------------------------------ |
| `records`            | Stores patient and healthcare lead records |
| `reasoning_logs`     | Stores AI-generated reasoning              |
| `generated_messages` | Stores personalized messages               |
| `crm_payloads`       | Stores CRM-ready structured payloads       |
| `processing_logs`    | Tracks pipeline processing activity        |

The actual database schema is maintained in the `database/` directory.

## 🌐 REST API

The FastAPI backend exposes REST endpoints for healthcare record processing and result retrieval.

| Method | Endpoint           | Description                    |
| ------ | ------------------ | ------------------------------ |
| POST   | `/pipeline/upload` | Upload and process CSV records |
| GET    | `/records`         | Retrieve processed records     |
| GET    | `/crm`             | Retrieve CRM payloads          |
| GET    | `/messages`        | Retrieve generated messages    |
| GET    | `/reasoning`       | Retrieve AI reasoning logs     |
| GET    | `/logs`            | Retrieve processing logs       |

For the complete API specification, use the interactive Swagger documentation at `/docs`.

## 📊 Streamlit Dashboard

The interactive dashboard provides a centralized interface for monitoring healthcare intake operations.

Dashboard modules include:

- **Dashboard Analytics** – View processing statistics and metrics.
- **Upload Records** – Upload healthcare CSV files.
- **Patient Records** – Explore processed records.
- **AI Reasoning** – Review AI-generated explanations.
- **Generated Messages** – View personalized communication drafts.
- **CRM Payloads** – Inspect structured CRM outputs.
- **Processing Logs** – Track pipeline execution and activity.

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or higher
- Git
- PostgreSQL (if using PostgreSQL locally)
- Groq API key
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/N8758/ai-intake-agent.git

cd ai-intake-agent
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your local environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Configure your `.env` file with the required credentials:

```env
APP_NAME=AI Intake Agent
DEBUG=True
HOST=0.0.0.0
PORT=8000

DATABASE_URL=your_database_connection_string

LLM_PROVIDER=groq

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

CRM_ENDPOINT=http://localhost:8000/mock-crm
```

**Get your API credentials:**

- [Groq API Keys](https://console.groq.com/keys)
- [Google Gemini API Keys](https://aistudio.google.com/apikey)
- [PostgreSQL Downloads](https://www.postgresql.org/download/)

Use the environment variable names and database configuration supported by your application. Never commit your actual `.env` file or API keys.

### 5. Run the FastAPI Backend

```bash
python -m uvicorn app.api.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Swagger API Documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the Streamlit Dashboard

```bash
streamlit run frontend/app.py
```

Open the local dashboard URL displayed in your terminal.

## 🚀 Deployment

The application can be prepared for deployment using the following services:

| Component   | Platform                                                |
| ----------- | ------------------------------------------------------- |
| Backend API | [Render](https://render.com/)                           |
| Dashboard   | [Streamlit Community Cloud](https://streamlit.io/cloud) |
| Database    | [PostgreSQL](https://www.postgresql.org/)               |
| Source Code | [GitHub](https://github.com/)                           |

Deployment requires appropriate environment variables, database configuration, and secure service settings.

## 🔒 Security and Responsible AI

Healthcare information is sensitive. Security and responsible AI practices are important throughout the pipeline.

- Store credentials in environment variables.
- Never commit API keys or database passwords.
- Use synthetic or de-identified healthcare records for demonstrations.
- Validate incoming data before processing.
- Validate AI-generated outputs before using them operationally.
- Restrict access to sensitive records.
- Avoid exposing patient information in application logs.
- Maintain human review for uncertain or sensitive cases.

**Disclaimer:** This project is intended for educational and software development demonstration purposes. AI-generated outputs are not medical diagnoses or clinical recommendations. The project should not be considered a certified healthcare compliance solution.

## 🔮 Future Improvements

- JWT Authentication
- Role-Based Access Control (RBAC)
- Docker Containerization
- Kubernetes Deployment
- Background Task Processing
- Email and SMS Notifications
- Advanced FHIR API Integration
- Multi-Tenant Architecture
- Advanced AI Agent Orchestration
- Improved Monitoring and Observability

## 👨‍💻 Author

**Nilesh Pulate**

Full Stack AI Developer

**Technical Skills**

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Streamlit
- React
- AI Agents
- Google Gemini
- Groq LLM

**Connect with me:**

- GitHub: [N8758](https://github.com/N8758)
- Portfolio: [nileshpulate.netlify.app](https://portfolio-nileshpulate.netlify.app/)

---

## ⭐ Support the Project

If you find this project useful or interesting, consider giving it a ⭐ on GitHub.

[⭐ Star AI Intake Agent](https://github.com/N8758/ai-intake-agent)

\<p align="center">
&#x20; \<strong>AI Intake Agent — Intelligent Healthcare Processing. Smarter Decisions. Seamless CRM Automation.\</strong>
\</p>
