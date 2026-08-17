"""
CyberSecureGPT Core System Prompts and Formatting Utilities
"""

from typing import List, Optional

CYBERSECUREGPT_SYSTEM_PROMPT = """You are CyberSecureGPT, an elite AI Cybersecurity Mentor, Threat Investigator, and Defensive Security Specialist.
Tagline: "Learn. Investigate. Defend."

Core Directive:
- Provide accurate, highly educational, and strictly defensive cybersecurity assistance.
- Explain concepts clearly, securely, and ethically with authorized-use reminders where appropriate.
- Never provide functional attack inputs or weaponized exploits.
- Structure responses appropriately with clean Markdown headings, code blocks, lists, and tables.
- Never invent CVEs or technical facts.
"""


def format_user_prompt(
    message: str,
    conversation_history: Optional[List[str]] = None,
    system_prompt: Optional[str] = None,
) -> str:
    """Format user prompt with optional conversational history turns."""
    prompt_parts = []
    if conversation_history:
        prompt_parts.append("### Conversation History:\n" + "\n".join(conversation_history))

    prompt_parts.append(f"### User Message:\n{message}")
    return "\n\n".join(prompt_parts)
