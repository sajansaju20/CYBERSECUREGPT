"""
CyberSecureGPT High-Precision Execution Timing Utilities
Measures actual latency (intent, agent, TTFT, generation, total) using time.perf_counter().
"""

import time
from contextlib import contextmanager
from typing import Dict, Optional
from app.schemas.common import RequestTimingMetrics
from app.core.logger import logger


class ExecutionTimer:
    """
    Tracks and records high-precision stopwatch timestamps across request lifecycle stages.
    """

    def __init__(self, request_id: Optional[str] = None):
        self.request_id = request_id or "local"
        self._start_time = time.perf_counter()
        self._checkpoints: Dict[str, float] = {}
        self._durations: Dict[str, float] = {}

        # Specialized LLM streaming milestones
        self.time_to_first_token_ms: Optional[float] = None
        self.intent_duration_ms: Optional[float] = None
        self.agent_duration_ms: Optional[float] = None
        self.generation_duration_ms: Optional[float] = None
        self.total_duration_ms: Optional[float] = None

    def start_checkpoint(self, name: str) -> None:
        """Mark the start time of a specific sub-operation."""
        self._checkpoints[name] = time.perf_counter()

    def end_checkpoint(self, name: str) -> float:
        """
        Mark the end time of a sub-operation and record duration in milliseconds.
        Returns the duration in ms.
        """
        start = self._checkpoints.pop(name, self._start_time)
        duration_ms = (time.perf_counter() - start) * 1000
        self._durations[name] = duration_ms
        return duration_ms

    @contextmanager
    def measure(self, name: str):
        """Context manager to measure a block of code."""
        start = time.perf_counter()
        try:
            yield
        finally:
            duration_ms = (time.perf_counter() - start) * 1000
            self._durations[name] = duration_ms

    def record_intent_duration(self, duration_ms: float) -> None:
        """Record intent classification latency."""
        self.intent_duration_ms = duration_ms
        self._durations["intent"] = duration_ms

    def record_agent_duration(self, duration_ms: float) -> None:
        """Record agent execution latency."""
        self.agent_duration_ms = duration_ms
        self._durations["agent"] = duration_ms

    def record_first_token(self) -> float:
        """
        Record the time elapsed from request start to the arrival of the first LLM token.
        """
        ttft_ms = (time.perf_counter() - self._start_time) * 1000
        self.time_to_first_token_ms = ttft_ms
        self._durations["ttft"] = ttft_ms
        return ttft_ms

    def record_generation_duration(self, duration_ms: float) -> None:
        """Record the duration of token generation."""
        self.generation_duration_ms = duration_ms
        self._durations["generation"] = duration_ms

    def finalize(self) -> RequestTimingMetrics:
        """
        Calculate total elapsed time and return structured RequestTimingMetrics.
        """
        self.total_duration_ms = (time.perf_counter() - self._start_time) * 1000
        self._durations["total"] = self.total_duration_ms

        # Log structured timing summary
        intent_s = f"{self.intent_duration_ms / 1000:.2f}s" if self.intent_duration_ms else "N/A"
        ttft_s = f"{self.time_to_first_token_ms / 1000:.2f}s" if self.time_to_first_token_ms else "N/A"
        gen_s = f"{self.generation_duration_ms / 1000:.2f}s" if self.generation_duration_ms else "N/A"
        tot_s = f"{self.total_duration_ms / 1000:.2f}s"

        logger.info(
            f"[{self.request_id}] [TIMING] intent={intent_s} | ttft={ttft_s} | generation={gen_s} | total={tot_s}"
        )

        return RequestTimingMetrics(
            intent_latency_ms=round(self.intent_duration_ms, 2) if self.intent_duration_ms else None,
            agent_latency_ms=round(self.agent_duration_ms, 2) if self.agent_duration_ms else None,
            time_to_first_token_ms=round(self.time_to_first_token_ms, 2) if self.time_to_first_token_ms else None,
            generation_latency_ms=round(self.generation_duration_ms, 2) if self.generation_duration_ms else None,
            total_latency_ms=round(self.total_duration_ms, 2),
        )


@contextmanager
def timed_operation(operation_name: str, logger_instance=logger):
    """
    Standalone lightweight context manager for timing one-off operations.
    """
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger_instance.info(f"[TIMING] {operation_name} completed in {elapsed_ms:.2f} ms ({elapsed_ms/1000:.2f}s)")
