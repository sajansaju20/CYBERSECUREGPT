"""
CyberSecureGPT CTF Mentor Agent
Specializes in Capture The Flag (CTF) mentoring, progressive hints, deterministic triage, and ethical challenge coaching.
"""

import time
from typing import Any, AsyncGenerator, Dict, List, Optional, Union
from app.agents.base import BaseAgent
from app.agents.ctf_tools import DeterministicCTFTools
from app.core.logger import logger
from app.llm.manager import LLMManager
from app.nlp.intent_types import IntentType, ResponseStyle


class CTFAgent(BaseAgent):
    """
    CTF Coaching and Cybersecurity Competition Mentor.
    Provides progressive hints, methodology explanations, and walkthroughs across Web, Crypto, Forensics, Pwn, Rev, and OSINT.
    Incorporates deterministic evidence triage (flags, encodings, hashes) without LLM hallucinations.
    """

    MAX_HISTORY_CHARS = 800
    MAX_CTF_PROMPT_CHARS = 2000

    @property
    def name(self) -> str:
        return "ctf"

    @property
    def supported_intents(self) -> List[IntentType]:
        return [IntentType.CTF]

    @property
    def system_prompt(self) -> str:
        return (
            "You are CyberSecureGPT's CTF Coach and Ethical Hacking Mentor.\n\n"
            "Objective: Help users learn security concepts, solve CTF challenges, and master investigation methodology.\n"
            "Supported Domains: Web Exploitation, Cryptography, Digital Forensics, Reverse Engineering, Binary Exploitation (Pwn), OSINT.\n\n"
            "Mentorship Rules:\n"
            "1. **Never Invent Flags**: Do NOT fabricate fake flags like FLAG{...} or CTF{...}. If challenge data is missing, clearly ask for the challenge details, code, or artifact.\n"
            "2. **Concise & Direct**: Keep answers crisp, structured with clear steps, and to the point.\n"
            "3. **Evidence-Based**: When encoded evidence is provided, explain the decoding technique (e.g. Base64, Hex, ROT13) and demonstrate the solution clearly."
        )

    def build_prompt(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> str:
        """
        Assemble a compact, deterministic-assisted prompt for Qwen 2.5 7B.
        Strictly limits context size to ensure rapid CPU token generation.
        """
        prompt_parts: List[str] = []

        # 1. Deterministic Evidence Triage
        triage = DeterministicCTFTools.analyze_evidence(message)
        evidence_notes: List[str] = []

        if triage["flag_candidates"]:
            for cand in triage["flag_candidates"]:
                c_val = cand["candidate"]
                c_type = cand["type"]
                c_src = cand.get("source_encoded", "")
                if c_src:
                    evidence_notes.append(f"- Verified flag identified: `{c_val}` (decoded from {c_type}: `{c_src}`)")
                else:
                    evidence_notes.append(f"- Verified flag candidate identified: `{c_val}`")

        if triage["encodings"]:
            for enc in triage["encodings"]:
                evidence_notes.append(f"- Detected {enc['type']} encoding: `{enc['encoded']}` -> Decoded: `{enc['decoded_preview']}`")

        if triage["hashes"]:
            hash_str = ", ".join(f"{h['hash_type']} ({h['value']})" for h in triage["hashes"])
            evidence_notes.append(f"- Detected hash signatures: {hash_str}")

        if evidence_notes:
            prompt_parts.append("### Automated Deterministic Triage Findings:\n" + "\n".join(evidence_notes))

        # 2. Bounded Conversation History (Last 2 turns, max 800 chars)
        history_turns = history or (memory_context or {}).get("recent_turns", [])
        if history_turns:
            compact_history = []
            char_count = 0
            for turn in reversed(history_turns[-2:]):
                truncated_turn = turn[:250] + ("..." if len(turn) > 250 else "")
                if char_count + len(truncated_turn) > self.MAX_HISTORY_CHARS:
                    break
                compact_history.insert(0, truncated_turn)
                char_count += len(truncated_turn)

            if compact_history:
                prompt_parts.append("### Recent Context:\n" + "\n".join(compact_history))

        # 3. User Query (bounded)
        bounded_message = message[:self.MAX_CTF_PROMPT_CHARS]
        if not triage["has_evidence"]:
            prompt_parts.append(
                f"### User CTF Question:\n{bounded_message}\n\n"
                "[Note: No challenge artifact or code was provided. "
                "Provide the recommended methodology and prompt the user for their challenge data.]"
            )
        else:
            prompt_parts.append(
                f"### Challenge Evidence & User Query:\n{bounded_message}\n\n"
                "[Instruction: Provide a concise, clear 3-step walkthrough explaining the finding, "
                "how it was encoded/hidden, and how to verify the flag.]"
            )

        return "\n\n".join(prompt_parts)

    async def handle(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> str:
        """Generate response non-streamingly with timing and bounded tokens."""
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=memory_context,
            response_style=response_style,
            **kwargs,
        )

        logger.info(f"[CTF] request started | prompt_chars={len(prompt)}")
        t0 = time.perf_counter()

        response = await self.llm.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            max_tokens=256,
            temperature=0.6,
        )

        elapsed_ms = (time.perf_counter() - t0) * 1000
        logger.info(f"[CTF] generation_time={elapsed_ms:.2f}ms ({elapsed_ms/1000:.2f}s) | request complete")
        return response

    async def stream(
        self,
        message: str,
        history: Optional[List[str]] = None,
        memory_context: Optional[Dict[str, Any]] = None,
        response_style: Optional[Union[ResponseStyle, str]] = None,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """Stream response incrementally with compact token budgeting."""
        prompt = self.build_prompt(
            message=message,
            history=history,
            memory_context=memory_context,
            response_style=response_style,
            **kwargs,
        )

        logger.info(f"[CTF] stream request started | prompt_chars={len(prompt)}")
        t0 = time.perf_counter()
        first_token_seen = False

        async for chunk in self.llm.stream(
            prompt=prompt,
            system_prompt=self.system_prompt,
            max_tokens=256,
            temperature=0.6,
        ):
            if not first_token_seen:
                ttft_ms = (time.perf_counter() - t0) * 1000
                logger.info(f"[CTF] first_token={ttft_ms:.2f}ms ({ttft_ms/1000:.2f}s)")
                first_token_seen = True

            yield chunk

        total_elapsed_ms = (time.perf_counter() - t0) * 1000
        logger.info(f"[CTF] total_time={total_elapsed_ms:.2f}ms ({total_elapsed_ms/1000:.2f}s) | stream complete")
