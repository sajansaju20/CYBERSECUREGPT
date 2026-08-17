"""
Conversation Memory

Manages in-memory conversation history with compact summaries.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List
import re


@dataclass
class MemoryEntry:
    role: str
    content: str


@dataclass
class ConversationState:
    recent_turns: List[MemoryEntry] = field(default_factory=list)
    summary: str = ""
    user_goal: str = ""
    important_entities: List[str] = field(default_factory=list)


class ConversationMemory:
    """
    Stores conversation history in memory and keeps a compact summary for older turns.
    """

    def __init__(self, max_recent_turns: int = 8, max_entities: int = 8):
        self.max_recent_turns = max_recent_turns
        self.max_entities = max_entities
        self.conversations: Dict[str, ConversationState] = defaultdict(ConversationState)

    def add_user_message(self, conversation_id: str, message: str) -> None:
        """Store a user message and refresh the compact memory state."""

        state = self.conversations[conversation_id]
        state.recent_turns.append(MemoryEntry(role="user", content=message))
        self._update_state(conversation_id)

    def add_assistant_message(self, conversation_id: str, message: str) -> None:
        """Store an assistant message and refresh the compact memory state."""

        state = self.conversations[conversation_id]
        state.recent_turns.append(MemoryEntry(role="assistant", content=message))
        self._update_state(conversation_id)

    def get_history(self, conversation_id: str) -> List[str]:
        """Return recent turns only, never the full raw history."""

        state = self.conversations.get(conversation_id)
        if not state:
            return []

        return [f"{entry.role}: {entry.content}" for entry in state.recent_turns[-self.max_recent_turns:]]

    def get_context(self, conversation_id: str) -> dict:
        """Return a compact context payload for prompt construction."""

        state = self.conversations.get(conversation_id)
        if not state:
            return {
                "summary": "",
                "user_goal": "",
                "important_entities": [],
                "recent_turns": [],
            }

        return {
            "summary": state.summary,
            "user_goal": state.user_goal,
            "important_entities": state.important_entities,
            "recent_turns": self.get_history(conversation_id),
        }

    def clear(self, conversation_id: str) -> None:
        """Delete a conversation."""

        self.conversations.pop(conversation_id, None)

    def _update_state(self, conversation_id: str) -> None:
        """Compress older messages into a summary and retain only the last turns."""

        state = self.conversations[conversation_id]
        recent_turns = state.recent_turns

        if len(recent_turns) > self.max_recent_turns * 2:
            older = recent_turns[:-self.max_recent_turns]
            recent = recent_turns[-self.max_recent_turns:]
            state.summary = self._summarize(older, state.summary)
            state.recent_turns = recent

        self._extract_goal_and_entities(conversation_id)

    def _summarize(self, turns: List[MemoryEntry], previous_summary: str) -> str:
        """Create a compact summary from older turns."""

        texts = [f"{entry.role}: {entry.content}" for entry in turns]
        summary_parts = []
        if previous_summary:
            summary_parts.append(previous_summary)
        summary_parts.extend(texts[-4:])
        return " | ".join(summary_parts)

    def _extract_goal_and_entities(self, conversation_id: str) -> None:
        """Extract the user goal and important entities from the latest turns."""

        state = self.conversations[conversation_id]
        turns = state.recent_turns
        if not turns:
            return

        latest_text = " ".join(entry.content for entry in turns[-6:])
        text = re.sub(r"[^a-zA-Z0-9\s]", " ", latest_text).lower()

        if "explain" in text or "teach" in text or "guide" in text:
            state.user_goal = "learning"
        elif "investigate" in text or "analyze" in text or "threat" in text:
            state.user_goal = "investigation"
        elif "patch" in text or "fix" in text or "remediate" in text:
            state.user_goal = "remediation"
        elif "report" in text or "summary" in text:
            state.user_goal = "reporting"
        else:
            state.user_goal = "general"

        entities = []
        for token in re.findall(r"[a-zA-Z0-9._-]+", latest_text):
            if len(token) >= 4 and token.lower() not in {"that", "this", "what", "when", "with", "from", "your", "user", "assistant", "help", "about"}:
                entities.append(token)
        state.important_entities = list(dict.fromkeys(entities))[: self.max_entities]


conversation_memory = ConversationMemory()