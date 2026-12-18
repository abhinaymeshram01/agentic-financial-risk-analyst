# Agentic Financial Risk Analyst

An AI-powered financial risk analysis platform built using **LangGraph, Google Gemini, FastAPI, Streamlit, and PostgreSQL**. It combines specialized AI agents to analyze loan portfolios, calculate financial risk metrics, research regulatory information, and generate structured risk reports.

## Overview

The Agentic Financial Risk Analyst uses a multi-agent architecture to assist with financial risk analysis.

Users can submit analytical questions through an interactive Streamlit dashboard. A LangGraph workflow coordinates specialized agents, processes the request, and returns structured analytical results.

The project uses synthetic customer and loan data for portfolio analysis.

## Key Features

- **Multi-agent orchestration:** Coordinates specialized agents using LangGraph.
- **SQL analytics:** Analyzes customer and loan portfolio data.
- **Risk analysis:** Evaluates financial risk indicators and Expected Credit Loss (ECL).
- **Web research:** Retrieves relevant financial and regulatory information.
- **Report generation:** Produces structured reports with appropriate regulatory and synthetic-data disclaimers.
- **REST API:** Exposes analytical functionality through FastAPI.
- **Interactive dashboard:** Provides a Streamlit interface for portfolio analysis.
- **Containerization:** Uses Docker and Docker Compose for application packaging.
- **CI pipeline:** Uses GitHub Actions to build and publish Docker images to Docker Hub.

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Dashboard]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Workflow]
    D --> E[Supervisor Agent]
    E --> F[SQL Analytics Agent]
    E --> G[Risk Analysis Agent]
    E --> H[Web Research Agent]
    E --> I[Report Generation Agent]
    F --> J[(PostgreSQL)]
    G --> J
    F --> K[Analysis Results]
    G --> K
    H --> K
    I --> L[Final Risk Report]
    K --> L
    L --> C
    C --> B
```

## AI Agents

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Routes requests to the appropriate specialized agents. |
| SQL Analytics Agent | Retrieves and analyzes portfolio data. |
| Risk Analysis Agent | Performs financial risk calculations and analysis. |
| Web Research Agent | Researches relevant financial and regulatory information. |
| Report Generation Agent | Produces structured analytical reports. |

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.13 |
| Agent Orchestration | LangGraph |
| LLM | Google Gemini |
| LLM Integration | LangChain |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| Data Validation | Pydantic |
| Web Research | Tavily |
| Package Management | uv |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Container Registry | Docker Hub |
| Testing | Pytest |

## Project Structure

```text
agentic-financial-risk-analyst/
│
├── agents/
│   ├── sql_analytics_agent.py
│   ├── risk_analysis_agent.py
│   ├── web_research_agent.py
│   └── report_generation_agent.py
│
├── api/
│   └── main.py
│
├── config/
│   ├── settings.py
│   └── llm.py
│
├── dashboard/
│   └── app.py
│
├── database/
│
├── workflows/
│   ├── graph.py
│   ├── state.py
│   └── supervisor.py
│
├── tests/
│
├── data/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Dataset and Portfolio

The project uses synthetic financial data stored in PostgreSQL.

| Metric | Value |
|---|---:|
| Customers | 5,000 |
| Loans | 8,000 |
| Portfolio default rate | 9.64% |
| Outstanding loan amount | ₹11.20 billion |
| Unique customers with loans | 3,994 |

**Note:** These are synthetic portfolio figures and should not be interpreted as real-world banking statistics.

## Financial Risk Analysis

The system supports Expected Credit Loss (ECL) analysis.

The calculation follows:

\[
ECL = PD \times LGD \times EAD
\]

Where:

- **PD:** Probability of Default
- **LGD:** Loss Given Default
- **EAD:** Exposure at Default

The platform can evaluate different risk scenarios and compare their impact on expected credit losses.

## API Endpoints

The FastAPI backend exposes the following endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/health/live` | GET | Checks whether the API process is alive. |
| `/health/ready` | GET | Checks application readiness. |
| `/analyze` | POST | Executes the financial risk analysis workflow. |
| `/portfolio/summary` | GET | Retrieves portfolio summary metrics. |
| `/portfolio/loan-types` | GET | Retrieves loan-type analysis. |
| `/portfolio/dpd` | GET | Retrieves days-past-due analysis. |

Interactive API documentation is available at:

```text
http://localhost:8000/docs
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/abhinaymeshram01/agentic-financial-risk-analyst.git

cd agentic-financial-risk-analyst
```

### 2. Install uv

```bash
pip install uv
```

### 3. Install project dependencies

```bash
uv sync
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure the required credentials and settings for:

- Google Gemini API
- Tavily API
- PostgreSQL database connection

Use `.env.example` as a reference if available.

**Security:** Never commit `.env` or expose API keys, database passwords, or access tokens.

### 5. Start the FastAPI backend

```bash
uv run uvicorn api.main:app --reload
```

### 6. Start the Streamlit dashboard

Open another terminal:

```bash
uv run streamlit run dashboard/app.py
```

Access the application:

- Dashboard: `http://localhost:8501`
- API: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

## Docker

The project contains a multi-stage Dockerfile with separate targets for the API and dashboard.

The Docker Compose configuration defines both application services.

Start the containers on a machine with Docker and Docker Compose installed:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Stop containers:

```bash
docker compose down
```

**Database requirement:** Configure a reachable PostgreSQL database and the required environment variables before starting the containers.

## GitHub Actions – Docker Image Publishing

The project includes a GitHub Actions workflow:

```text
.github/workflows/docker-publish.yml
```

The workflow automatically:

1. Checks out the repository.
2. Configures Docker Buildx.
3. Authenticates with Docker Hub using GitHub repository secrets.
4. Builds the FastAPI Docker image.
5. Builds the Streamlit Docker image.
6. Pushes both images to Docker Hub.

Docker Hub repositories:

- API: `abhinay9987/agentic-financial-risk-analyst-api`
- Dashboard: `abhinay9987/agentic-financial-risk-analyst-dashboard`

Required GitHub repository secrets:

```text
DOCKERHUB_USERNAME
DOCKERHUB_TOKEN
```

The workflow publishes Docker images. It does not independently deploy or run the application on a hosting server.

## Testing

Run the test suite using:

```bash
uv run pytest -v
```

Run an individual test file:

```bash
uv run pytest tests/test_risk_analysis_agent.py -v
```

The project has previously passed its test suite with 46 passing tests.

## Current Development Status

- [x] Multi-agent workflow
- [x] SQL analytics agent
- [x] Risk analysis agent
- [x] Web research agent
- [x] Report generation agent
- [x] FastAPI backend
- [x] Streamlit dashboard
- [x] PostgreSQL integration
- [x] Health and readiness endpoints
- [x] Automated tests
- [x] Dockerfile and Docker Compose configuration
- [x] GitHub Actions Docker image publishing workflow
- [ ] Production cloud deployment
- [ ] Production database hosting
- [ ] Domain and HTTPS configuration

## Future Improvements

- Deploy the application to a cloud hosting platform.
- Configure a managed PostgreSQL database.
- Add authentication and role-based access control.
- Implement monitoring and structured logging.
- Improve agent evaluation and observability.
- Add production-grade security and deployment automation.

## Disclaimer

This project is developed for educational and portfolio purposes. It uses synthetic financial data and AI-generated research. Its outputs should not be treated as verified financial, regulatory, investment, or lending advice.

## Author

**Abhinay Meshram**

GitHub: https://github.com/abhinaymeshram01