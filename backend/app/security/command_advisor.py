"""
CyberSecureGPT Defensive Linux Command Advisor
Matches user queries to command catalog entries and generates structured defensive guidance.
DOES NOT EXECUTE COMMANDS.
"""

import re
from typing import List, Optional
from app.security.command_catalog import COMMAND_CATALOG, CommandEntry


class CommandAdvisor:
    """
    Defensive CLI command search and educational guidance advisor.
    Purely explanatory — never executes user input or shell commands.
    """

    @classmethod
    def search(cls, query: str) -> List[CommandEntry]:
        """Search catalog for matching command entries based on query tokens and aliases."""
        cleaned = query.lower().strip()
        tokens = set(re.findall(r"\b[a-z0-9_-]+\b", cleaned))
        matches: List[CommandEntry] = []

        # 1. Exact command name match
        for cmd_name, entry in COMMAND_CATALOG.items():
            if cmd_name in tokens or cleaned == cmd_name:
                if entry not in matches:
                    matches.append(entry)

        # 2. Keyword & Concept matching
        concept_maps = {
            "port": ["ss", "netstat", "lsof"],
            "ports": ["ss", "netstat", "lsof"],
            "socket": ["ss", "netstat"],
            "sockets": ["ss", "netstat"],
            "process": ["ps", "top", "lsof"],
            "processes": ["ps", "top", "lsof"],
            "log": ["journalctl", "grep", "dmesg"],
            "logs": ["journalctl", "grep", "dmesg"],
            "packet": ["tcpdump"],
            "sniff": ["tcpdump"],
            "scan": ["nmap"],
            "hash": ["sha256sum"],
            "sha256": ["sha256sum"],
            "certificate": ["openssl"],
            "ssl": ["openssl"],
            "tls": ["openssl"],
            "firewall": ["iptables"],
            "block": ["iptables"],
        }

        for keyword, cmd_names in concept_maps.items():
            if keyword in tokens:
                for cname in cmd_names:
                    entry = COMMAND_CATALOG.get(cname)
                    if entry and entry not in matches:
                        matches.append(entry)

        # 3. Alias / description matching
        for entry in COMMAND_CATALOG.values():
            if any(alias in cleaned for alias in entry.aliases):
                if entry not in matches:
                    matches.append(entry)

        return matches or [COMMAND_CATALOG["ss"]]

    @classmethod
    def format_guidance(cls, entry: CommandEntry) -> str:
        """Format command entry into structured Markdown guidance."""
        lines = [
            f"## Recommended Command: `{entry.name}`",
            "",
            "```bash",
            f"# {entry.description}",
            entry.example,
            "```",
            "",
            "### Command Syntax & Options",
            f"- **Syntax**: `{entry.syntax}`",
            f"- **Category**: `{entry.category.replace('_', ' ').title()}`",
            "",
            "### Illustrative Output",
            "```text",
            entry.expected_output,
            "```",
            "",
            "### How to Interpret the Output",
            entry.interpretation,
            "",
            "### Security Relevance & Defensive Context",
            entry.security_relevance,
        ]

        if entry.authorization_required:
            lines.append("")
            lines.append("> [!IMPORTANT]")
            lines.append("> **Authorization Notice**: Active reconnaissance, port scanning, and packet sniffing tools must strictly be run on networks and infrastructure you own or have explicit, documented authorization to test.")

        return "\n".join(lines)


# Global instance
command_advisor = CommandAdvisor()
