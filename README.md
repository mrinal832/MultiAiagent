# Multi-Agent Task, Schedule, and Notes Assistant

A complete FastAPI project for the problem statement:

- primary coordinator agent
- sub-agents for tasks, schedules, and notes
- structured database storage with SQLite
- MCP-style tool wrappers
- multi-step workflow handling
- API-based deployment

## Features

- Create tasks from natural language
- Create calendar events from natural language
- Save notes from natural language
- Handle combined requests like:
  - "Create a task to submit report by Friday and add a meeting tomorrow at 4 PM and save note: call HR"
- View stored tasks, events, and notes

## Project Structure

```text
multi_agent_assistant/
├── app/
│   ├── agents/
│   │   ├── coordinator.py
│   │   ├── task_agent.py
│   │   ├── schedule_agent.py
│   │   └── notes_agent.py
│   ├── services/
│   │   └── intent_parser.py
│   ├── tools/
│   │   ├── task_tool.py
│   │   ├── calendar_tool.py
│   │   └── notes_tool.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv venv
```

### Windows
```bash
venv\Scripts\activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

## Run

```bash
python -m uvicorn app.main:app --reload
```

Server:
```text
http://127.0.0.1:8000
```

Swagger docs:
```text
http://127.0.0.1:8000/docs
```

## Example Request

### POST /chat

```json
{
  "message": "Create a task to submit project by Friday and add a meeting tomorrow at 4 PM and save note call HR"
}
```

## Sample Response

```json
{
  "status": "success",
  "message": "Workflow executed successfully",
  "plan": [
    {"agent": "task_agent", "action": "create_task", "payload": {"title": "submit project", "due_date": "2026-04-10"}},
    {"agent": "schedule_agent", "action": "create_event", "payload": {"title": "meeting", "event_date": "2026-04-09", "event_time": "16:00"}},
    {"agent": "notes_agent", "action": "create_note", "payload": {"content": "call HR"}}
  ],
  "results": [
    {"agent": "task_agent", "result": {...}},
    {"agent": "schedule_agent", "result": {...}},
    {"agent": "notes_agent", "result": {...}}
  ]
}
```

## Notes

- This version is fully working without any external LLM API.
- The coordinator behaves like an AI-style router using rule-based parsing.
- You can later replace the intent parser with Gemini/OpenAI.
