"""
CoordinatorAgent — The primary orchestrator of the multi-agent system.

Responsibilities:
  1. Receive the raw user message
  2. Use IntentParser to break it into discrete WorkflowSteps
  3. Delegate each step to the correct sub-agent
  4. Collect results and build a structured, natural-language response
  5. Record an execution trace for transparency / demo value
"""

from sqlalchemy.orm import Session

from app.agents.notes_agent import NotesAgent
from app.agents.schedule_agent import ScheduleAgent
from app.agents.task_agent import TaskAgent
from app.schemas import ChatResponse
from app.services.intent_parser import IntentParser


class CoordinatorAgent:
    """Primary agent that coordinates TaskAgent, ScheduleAgent, and NotesAgent."""

    def __init__(self):
        self.parser = IntentParser()
        self.task_agent = TaskAgent()
        self.schedule_agent = ScheduleAgent()
        self.notes_agent = NotesAgent()

    # ------------------------------------------------------------------ #
    #  Main execution loop                                                #
    # ------------------------------------------------------------------ #

    def execute(self, db: Session, user_message: str) -> ChatResponse:
        # Step 1 — Parse intents
        plan = self.parser.parse(user_message)

        # If no actionable intent was found, handle conversationally
        if not plan:
            return self._handle_conversation(user_message)

        # Step 2 — Execute each workflow step via sub-agents
        results = []
        action_summaries = []
        execution_trace = [
            "CoordinatorAgent received request",
            f"IntentParser detected {len(plan)} action(s)",
        ]

        for step in plan:
            if step.agent == "task_agent":
                result = self.task_agent.execute(db, step.action, step.payload)
                action_summaries.append(
                    f"📋 Task created: \"{step.payload.get('title')}\"" +
                    (f" (due {step.payload.get('due_date')})" if step.payload.get('due_date') else "")
                )
                execution_trace.append(f"TaskAgent executed {step.action}")

            elif step.agent == "schedule_agent":
                result = self.schedule_agent.execute(db, step.action, step.payload)
                action_summaries.append(
                    f"📅 Event scheduled: \"{step.payload.get('title')}\" "
                    f"on {step.payload.get('event_date')} at {step.payload.get('event_time')}"
                )
                execution_trace.append(f"ScheduleAgent executed {step.action}")

            elif step.agent == "notes_agent":
                result = self.notes_agent.execute(db, step.action, step.payload)
                action_summaries.append(
                    f"📝 Note saved: \"{step.payload.get('content')}\""
                )
                execution_trace.append(f"NotesAgent executed {step.action}")

            else:
                result = {"status": "error", "message": f"Unknown agent: {step.agent}"}
                execution_trace.append(f"Coordinator could not find agent: {step.agent}")

            results.append({"agent": step.agent, "result": result})

        execution_trace.append("All actions completed successfully")

        # Step 3 — Build structured human-readable response
        response_msg = "Done! Here's what I did:\\n" + "\\n".join(action_summaries)

        return ChatResponse(
            status="success",
            message=response_msg,
            plan=plan,
            results=results,
            execution_trace=execution_trace,
        )

    # ------------------------------------------------------------------ #
    #  Conversational fallback (no actionable intent)                     #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _handle_conversation(user_message: str) -> ChatResponse:
        lower = user_message.lower().strip()

        if any(g in lower for g in ["hello", "hey", "good morning", "good afternoon"]) or lower.startswith("hi"):
            reply = (
                "Hello! 👋 I'm your personal multi-agent assistant. "
                "I can help you manage **tasks**, **calendar events**, and **notes**. "
                "Try something like:\n"
                "• \"Create a task to submit the report by Friday\"\n"
                "• \"Schedule a meeting tomorrow at 4 PM\"\n"
                "• \"Save a note: call HR about follow-up\""
            )
        elif "who are you" in lower or "what can you do" in lower:
            reply = (
                "I'm a multi-agent AI assistant with three specialized sub-agents:\n"
                "• **TaskAgent** — creates and tracks your to-do items\n"
                "• **ScheduleAgent** — manages calendar events\n"
                "• **NotesAgent** — saves quick notes\n\n"
                "Just tell me what you need in plain English!"
            )
        elif "help" in lower:
            reply = (
                "Here are some things you can ask me:\n"
                "• \"Remind me to buy groceries tomorrow\"\n"
                "• \"Add a meeting for Project Review at 3 PM on Friday\"\n"
                "• \"Save a note: discuss budget with team\"\n"
                "• You can even combine them in one sentence!"
            )
        else:
            reply = (
                "I'm not sure how to help with that yet. "
                "I can manage **tasks**, **events**, and **notes**. "
                "Try asking me to create a task or schedule a meeting!"
            )

        return ChatResponse(
            status="success",
            message=reply,
            plan=[],
            results=[],
            execution_trace=[],
        )
