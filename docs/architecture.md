# System Architecture

## Project
Agentic Financial Risk Analyst

## Architecture Pattern
Supervisor-based multi-agent architecture using LangGraph.

## Agents

1. Document Research Agent
   - Retrieves relevant financial documents.
   - Uses RAG and ChromaDB.

2. SQL Analytics Agent
   - Queries structured portfolio data.
   - Uses PostgreSQL.

3. Risk Analysis Agent
   - Calculates portfolio risk metrics.
   - Performs scenario analysis.

4. Web Research Agent
   - Retrieves external financial information.

5. Report Generation Agent
   - Combines agent outputs.
   - Produces evidence-backed analytical reports.

## Orchestration

LangGraph Supervisor:
- Understands user intent.
- Routes tasks to appropriate agents.
- Maintains workflow state.
- Handles agent results.
- Coordinates final report generation.

## Application Layer

- FastAPI: Backend API.
- Streamlit: User interface.
- Gemini: Language model.
- Docker: Application containerization.