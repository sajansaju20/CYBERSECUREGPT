"""
CyberSecureGPT Linux Security & Command Advisor Agent
Specializes in defensive CLI command guidance, syntax explanation, and output interpretation.
"""

from typing import Any, AsyncGenerator, Dict, List, Optional
from app.agents.base import BaseAgent
from app.nlp.intent_types import IntentType, ResponseStyle
from app.security.command_advisor import command_advisor


class LinuxAgent(BaseAgent):
    """
    Linux System Security and Defensive CLI Command Specialist.
    Explains tool syntax, flags, execution context, and output interpretation without executing commands.
    """

    @property
    def name(self) -> str:
        return "linux"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.LINUX_COMMAND]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's Linux Security and Defensive CLI Advisor.\n\n"
            "Objective: Explain Linux system commands, security utilities (nmap, tcpdump, ss, iptables, grep, journalctl, openssl), command syntax, flags, and output interpretation.\n\n"
            "Output Structure:\n"
            "## Command Overview\n"
            "```bash\n"
            "# Recommended command\n"
            "command [flags] [arguments]\n"
            "```\n\n"
            "### Flag & Argument Breakdown\n"
            "- Explain what each flag does and why it was chosen.\n\n"
            "### Expected Output & Interpretation\n"
            "- Show an illustrative example output and explain how to analyze the findings.\n\n"
            "### Defensive Relevance & Authorization Context\n"
            "- Clarify how this command aids in incident triage, hardening, or monitoring.\n"
            "- Add an explicit reminder: 'Only execute active reconnaissance or sniffing tools on networks and hosts you own or have explicit authorization to inspect.'\n\n"
            "Rules:\n"
            "1. Do NOT execute commands automatically.\n"
            "2. Do NOT generate destructive attack scripts."
        )

    def _enrich_context(self, message: str, memory_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Lookup relevant command catalog entries to inject into prompt context."""
        ctx = dict(memory_context or {})
        try:
            matched_commands = command_advisor.search(message)
            if matched_commands:
                ctx["matched_linux_commands"] = [
                    {
                        "name": cmd.name,
                        "category": cmd.category,
                        "syntax": cmd.syntax,
                        "example": cmd.example,
                        "interpretation": cmd.interpretation,
                        "security_relevance": cmd.security_relevance,
                        "authorization_required": cmd.authorization_required,
                    }
                    for cmd in matched_commands[:3]
                ]
        except Exception:
            pass
        return ctx

    async def handle(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[ResponseStyle] = None,
    ) -> str:
        enriched_context = self._enrich_context(message, memory_context)
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=enriched_context,
            response_style=response_style,
        )
        return await self.llm.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
        )

    async def stream(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[ResponseStyle] = None,
    ) -> AsyncGenerator[str, None]:
        enriched_context = self._enrich_context(message, memory_context)
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=enriched_context,
            response_style=response_style,
        )
        async for chunk in self.llm.stream(
            prompt=prompt,
            system_prompt=self.system_prompt,
        ):
            yield chunk
