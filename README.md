# Employee Engagement Signal Extraction Pipeline

A modular "Active" and "Passive" signal extraction pipeline using LangGraph and LangChain.

## Structure
- `src/ingestion`: Mocks Teams data fetching (designed for modular API replacement).
- `src/processing`: Calculates passive statistics (Collaboration, Responsiveness, etc.).
- `src/agents`: Advanced LLM analysis (SSA) using Jinja2 prompts and LangChain.
- `src/graph`: LangGraph state machine definition.

## Setup

1. **Install Dependencies**
   This project uses `uv` (standard `pyproject.toml`).
   ```bash
   pip install .
   # OR
   pip install -e .
   ```

2. **Configuration**
   Copy `.env.example` to `.env` and set your OpenAI API Key.
   ```bash
   cp .env.example .env
   # Edit .env
   ```

3. **Run**
   ```bash
   python main.py
   ```

## Pipeline Logic
1. **Ingest**: Fetch raw Teams logs.
2. **SSP (Passive)**: Calculate collaboration intensity, responsiveness, initiative.
3. **SSA (Active)**: Analyze semantic context (sentiment, blockers, clarity) using GPT-4.
4. **Score**: weighted average of passive and active signals.
