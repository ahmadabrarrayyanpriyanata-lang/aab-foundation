# AAB Foundation

**Autonomous AI Business — Foundation**

AAB Foundation is an experimental, semi-automated AI business orchestration project built with Python.

Its long-term goal is to coordinate specialized AI agents for research, product development, marketing, quality assurance, and business operations while keeping important decisions under human control.

## Project Status

Early development / Foundation stage.

Existing components:
- Flask backend (`app.py`)
- FastAPI backend (`app/main.py`)
- SQLite database
- AI client integration
- Agent modules
- Product agent
- Background worker
- HTML, CSS, and JavaScript dashboard

The two backend implementations are currently separate and have not yet been consolidated.

## Architecture

```text
AAB Foundation
|
|-- Flask Backend
|-- FastAPI Backend
|-- SQLite Database
|-- AI Client
|-- Agent Modules
|-- Product Agent
|-- Worker
`-- Dashboard
