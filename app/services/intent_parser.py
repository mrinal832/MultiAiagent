"""
Intent Parser — Rule-based NLP engine for the Multi-Agent system.
Splits a compound natural-language request into discrete WorkflowSteps,
each routed to the correct sub-agent.  Replaceable with an LLM later.
"""

import re
from datetime import date, datetime, timedelta
from typing import List, Optional

from app.schemas import WorkflowStep

TODAY = date.today()


class IntentParser:

    # ------------------------------------------------------------------ #
    #  Public API                                                         #
    # ------------------------------------------------------------------ #

    def parse(self, message: str) -> List[WorkflowStep]:
        """
        Accept a raw user message, split it into individual action chunks,
        classify each chunk, and return an ordered list of WorkflowSteps.
        """
        normalized = " ".join(message.strip().split())
        parts = self._split_into_actions(normalized)
        steps: List[WorkflowStep] = []
        seen_signatures: set = set()  # duplicate guard

        for part in parts:
            lower = part.lower().strip()
            if not lower:
                continue

            # Skip destructive intents (handled via REST DELETE endpoints)
            if self._is_destructive(lower):
                continue

            step: Optional[WorkflowStep] = None

            # Priority order: note > event > task
            # Notes are checked first because "save note" is very explicit.
            if self._is_note_action(lower):
                step = self._parse_note(part)
            elif self._is_event_action(lower):
                step = self._parse_event(part)
            elif self._is_task_action(lower):
                step = self._parse_task(part)

            if step is not None:
                # Duplicate guard: prevent identical agent+payload combos
                sig = f"{step.agent}:{step.action}:{step.payload.get('title', step.payload.get('content', ''))}"
                if sig not in seen_signatures:
                    seen_signatures.add(sig)
                    steps.append(step)

        return steps

    # ------------------------------------------------------------------ #
    #  Splitting                                                          #
    # ------------------------------------------------------------------ #

    def _split_into_actions(self, message: str) -> List[str]:
        """
        Split on conjunctions / commas that typically separate distinct commands.
        The key fix: commas in English have NO preceding space, so the pattern
        must allow the comma to appear right after a word character.
        """
        # Pattern explanation:
        #   ,\s*and\s+   →  ", and "
        #   ,\s+         →  ", "       (comma followed by space — no preceding \s+ needed!)
        #   \s+and\s+    →  " and "
        #   \s+also\s+   →  " also "
        #   \s+then\s+   →  " then "
        parts = re.split(
            r"(?:,\s*and\s+|,\s+|\s+and\s+also\s+|\s+and\s+then\s+|\s+and\s+|\s+also\s+|\s+then\s+)",
            message,
            flags=re.IGNORECASE,
        )
        return [p.strip(" ,.") for p in parts if p.strip()]

    # ------------------------------------------------------------------ #
    #  Intent classification                                              #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _is_destructive(text: str) -> bool:
        return any(w in text for w in ["delete", "remove", "drop", "cancel"])

    @staticmethod
    def _is_task_action(text: str) -> bool:
        keywords = [
            "create a task", "create task", "add a task", "add task",
            "task to", "todo", "to-do", "to do",
            "remind me", "submit", "finish", "complete",
        ]
        return any(kw in text for kw in keywords)

    @staticmethod
    def _is_event_action(text: str) -> bool:
        keywords = [
            "meeting", "schedule", "event", "appointment",
            "call at", "add meeting", "set up a meeting",
        ]
        return any(kw in text for kw in keywords)

    @staticmethod
    def _is_note_action(text: str) -> bool:
        keywords = ["save note", "save a note", "note:", "note to", "take note",
                     "write down", "remember", "jot down", "make a note"]
        return any(kw in text for kw in keywords)

    # ------------------------------------------------------------------ #
    #  Payload extraction                                                 #
    # ------------------------------------------------------------------ #

    def _parse_task(self, part: str) -> WorkflowStep:
        due_date = self._extract_date(part)

        # Strip common preamble phrases to isolate the real title
        cleaned = re.sub(
            r"(?i)^(create\s+a\s+task\s+to|create\s+task\s+to|add\s+a\s+task\s+to"
            r"|add\s+task\s+to|task\s+to|remind\s+me\s+to|todo|to[- ]do)\s*",
            "", part,
        ).strip()

        # Remove trailing date references so they don't pollute the title
        cleaned = re.sub(
            r"(?i)\s+(by|before|on|due|until)\s+(today|tomorrow|day after tomorrow"
            r"|monday|tuesday|wednesday|thursday|friday|saturday|sunday"
            r"|\d{4}-\d{2}-\d{2}).*$",
            "", cleaned,
        ).strip()

        title = cleaned if cleaned else "Untitled task"

        return WorkflowStep(
            agent="task_agent",
            action="create_task",
            payload={
                "title": title,
                "status": "pending",
                "priority": "medium",
                "due_date": due_date,
            },
        )

    def _parse_event(self, part: str) -> WorkflowStep:
        event_date = self._extract_date(part) or TODAY
        event_time = self._extract_time(part) or "09:00"

        # Strip common preamble phrases
        title = re.sub(
            r"(?i)^(add\s+a\s+meeting\s+for|add\s+a\s+meeting|add\s+meeting"
            r"|schedule\s+a\s+meeting\s+for|schedule\s+a\s+meeting|schedule\s+meeting"
            r"|create\s+an?\s+event\s+for|create\s+event|add\s+event"
            r"|set\s+up\s+a\s+meeting\s+for|set\s+up\s+a\s+meeting"
            r"|meeting\s+for|meeting\s+with)\s*",
            "", part,
        ).strip()

        # Remove trailing date/time references
        title = re.sub(
            r"(?i)\s+(at|on|for|tomorrow|today|day after tomorrow"
            r"|monday|tuesday|wednesday|thursday|friday|saturday|sunday"
            r"|\d{1,2}:\d{2}\s*(am|pm)?|\d{1,2}\s*(am|pm)).*$",
            "", title,
        ).strip()

        title = title if title else "Meeting"

        return WorkflowStep(
            agent="schedule_agent",
            action="create_event",
            payload={
                "title": title,
                "event_date": event_date,
                "event_time": event_time,
                "description": part,
            },
        )

    def _parse_note(self, part: str) -> WorkflowStep:
        content = re.sub(
            r"(?i)^(save\s+a?\s*note\s*:?\s*|take\s+a?\s*note\s*:?\s*"
            r"|make\s+a\s+note\s*:?\s*|note\s*:\s*|write\s+down\s*:?\s*"
            r"|remember\s*:?\s*|jot\s+down\s*:?\s*)",
            "", part,
        ).strip(" :")
        content = content if content else part
        return WorkflowStep(
            agent="notes_agent",
            action="create_note",
            payload={"content": content},
        )

    # ------------------------------------------------------------------ #
    #  Date / time helpers                                                #
    # ------------------------------------------------------------------ #

    def _extract_date(self, text: str) -> Optional[date]:
        lower = text.lower()

        if "day after tomorrow" in lower:
            return TODAY + timedelta(days=2)
        if "tomorrow" in lower:
            return TODAY + timedelta(days=1)
        if "today" in lower:
            return TODAY

        weekdays = {
            "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
            "friday": 4, "saturday": 5, "sunday": 6,
        }
        for name, index in weekdays.items():
            if name in lower:
                days_ahead = (index - TODAY.weekday()) % 7
                days_ahead = 7 if days_ahead == 0 else days_ahead
                return TODAY + timedelta(days=days_ahead)

        numeric = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
        if numeric:
            return datetime.strptime(numeric.group(1), "%Y-%m-%d").date()

        return None

    def _extract_time(self, text: str) -> Optional[str]:
        lower = text.lower()

        # 12-hour format (e.g. "4 PM", "10:30 am")
        match = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b", lower)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2) or 0)
            period = match.group(3)
            if period == "pm" and hour != 12:
                hour += 12
            if period == "am" and hour == 12:
                hour = 0
            return f"{hour:02d}:{minute:02d}"

        # 24-hour format (e.g. "16:00")
        match_24 = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", lower)
        if match_24:
            return f"{int(match_24.group(1)):02d}:{int(match_24.group(2)):02d}"

        return None
