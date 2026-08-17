"""
CyberSecureGPT Chat Service
Orchestrates Input Validation, Intent Classification, Memory Context, RAG Semantic Search, Agent Routing, and SSE Streaming.
"""

import asyncio
from datetime import datetime
from typing import Any, AsyncGenerator, Dict, Optional
from uuid import uuid4

from app.core.exceptions import LLMUnavailableException
from app.core.logger import logger
from app.llm.manager import llm_manager
from app.llm.streaming import (
    sse_chunk,
    sse_cursor,
    sse_done,
    sse_error,
    sse_fallback,
    sse_start,
)
from app.memory import conversation_memory
from app.nlp.intent_classifier import FastIntentClassifier
from app.rag.pipeline import rag_pipeline
from app.schemas.chat import ChatRequest, ChatResponse
from app.utils.timing import ExecutionTimer
from app.validators import InputValidator
from app.agents.router import AgentRouter
from app.nlp.intent_types import IntentType


class ChatService:
    """Core chat service managing synchronous and streaming AI responses with optional RAG grounding."""

    def __init__(self):
        self.llm = llm_manager
        self.router = AgentRouter(self.llm)
        self.rag = rag_pipeline

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Execute non-streaming chat request with full timing observability.
        """
        conversation_id = request.conversation_id or str(uuid4())
        timer = ExecutionTimer(request_id=conversation_id)

        logger.info(f"[CHAT] request started | id={conversation_id} | module={request.module}")

        # 1. Validation
        message = InputValidator.validate(request.message)

        # 2. Intent Classification (Deterministic NLP - no LLM call)
        with timer.measure("intent"):
            intent_result = FastIntentClassifier.classify_with_confidence(message)
            timer.record_intent_duration(intent_result.processing_time_ms)

        logger.info(f"[CHAT] intent={intent_result.intent.value} (conf={intent_result.confidence:.2f})")

        # 3. Context & Memory
        conversation_memory.add_user_message(conversation_id, message)
        memory_context = conversation_memory.get_context(conversation_id)

        # 4. Optional RAG Document Retrieval
        if self.rag.should_trigger_rag(message, intent=intent_result.intent):
            with timer.measure("rag_retrieval"):
                rag_ctx = self.rag.retrieve_context(message)
                if not rag_ctx.is_empty:
                    memory_context["rag_context"] = rag_ctx.formatted_context
                    memory_context["citations"] = rag_ctx.citations

        # 5. Agent Resolution & Execution
        agent = self.router.get_agent(
            intent_result.intent,
            confidence=intent_result.confidence,
            module=request.module,
        )
        logger.info(f"[CHAT] agent={agent.name}")

        timer.start_checkpoint("agent_execution")
        response = await agent.handle(
            message=message,
            history=memory_context["recent_turns"],
            memory_context=memory_context,
            response_style=intent_result.response_style,
        )
        timer.end_checkpoint("agent_execution")

        # 6. Save Assistant Turn
        conversation_memory.add_assistant_message(conversation_id, response)

        # Finalize timing metrics
        timing_metrics = timer.finalize()
        logger.info(f"[CHAT] request complete | id={conversation_id}")

        return ChatResponse(
            success=True,
            response=response,
            provider=self.llm.provider_name(),
            model=self.llm.model_name(),
            timestamp=datetime.utcnow(),
            conversation_id=conversation_id,
            intent=intent_result.intent.value,
            agent=agent.name,
            timing=timing_metrics,
        )

    async def chat_stream(
        self,
        request: ChatRequest,
    ) -> AsyncGenerator[str, None]:
        """
        Stream response token-by-token using standardized SSE JSON events.
        """
        conversation_id = request.conversation_id or str(uuid4())
        timer = ExecutionTimer(request_id=conversation_id)

        logger.info(f"[CHAT] stream request started | id={conversation_id} | module={request.module}")

        # 1. Validation
        message = InputValidator.validate(request.message)

        # 2. Intent Classification (Deterministic NLP - no LLM call)
        intent_result = FastIntentClassifier.classify_with_confidence(message)
        timer.record_intent_duration(intent_result.processing_time_ms)

        logger.info(f"[CHAT] intent={intent_result.intent.value} (conf={intent_result.confidence:.2f})")

        # 3. Context & Memory
        conversation_memory.add_user_message(conversation_id, message)
        memory_context = conversation_memory.get_context(conversation_id)

        # 4. Optional RAG Document Retrieval
        if self.rag.should_trigger_rag(message, intent=intent_result.intent):
            rag_ctx = self.rag.retrieve_context(message)
            if not rag_ctx.is_empty:
                memory_context["rag_context"] = rag_ctx.formatted_context
                memory_context["citations"] = rag_ctx.citations

        # 5. Specialized Agent Resolution
        agent = self.router.get_agent(
            intent_result.intent,
            confidence=intent_result.confidence,
            module=request.module,
        )
        logger.info(f"[CHAT] agent={agent.name}")

        # 6. Emit Start & Cursor Events
        yield sse_start(conversation_id=conversation_id, request_id=conversation_id)
        yield sse_cursor(state="typing", conversation_id=conversation_id)

        response_parts = []
        first_token_seen = False
        gen_start_time = None

        try:
            stream_iter = agent.stream(
                message=message,
                history=memory_context["recent_turns"],
                memory_context=memory_context,
                response_style=intent_result.response_style,
            )

            async for chunk in stream_iter:
                if not chunk:
                    continue

                if not first_token_seen:
                    timer.record_first_token()
                    gen_start_time = asyncio.get_event_loop().time()
                    first_token_seen = True

                response_parts.append(chunk)
                yield sse_chunk(delta=chunk, conversation_id=conversation_id)
                await asyncio.sleep(0)  # Yield execution back to event loop

            if gen_start_time is not None:
                gen_duration_ms = (asyncio.get_event_loop().time() - gen_start_time) * 1000
                timer.record_generation_duration(gen_duration_ms)

            final_text = "".join(response_parts)
            conversation_memory.add_assistant_message(conversation_id, final_text)

            timing_metrics = timer.finalize()
            logger.info(f"[CHAT] stream request complete | id={conversation_id}")

            yield sse_done(
                text=final_text,
                conversation_id=conversation_id,
                timing=timing_metrics,
            )

        except asyncio.CancelledError:
            logger.info(f"[{conversation_id}] Stream cancelled by client")
            raise

        except LLMUnavailableException as exc:
            logger.warning(f"[{conversation_id}] LLM exception during stream: {exc.code} - {exc.message}")
            if response_parts:
                yield sse_fallback(
                    text="".join(response_parts),
                    conversation_id=conversation_id,
                    error=exc.message,
                )
            else:
                yield sse_error(
                    message=exc.message,
                    conversation_id=conversation_id,
                    code=exc.code,
                )

        except Exception as exc:
            logger.exception(f"[{conversation_id}] Stream error: {exc}")
            if response_parts:
                yield sse_fallback(
                    text="".join(response_parts),
                    conversation_id=conversation_id,
                    error=str(exc),
                )
            else:
                yield sse_error(
                    message="The local AI model took too long to respond. Try a shorter challenge input or retry.",
                    conversation_id=conversation_id,
                    code="LLM_TIMEOUT",
                )

        finally:
            yield sse_cursor(state="done", conversation_id=conversation_id)

    async def health(self) -> Dict[str, Any]:
        """
        Probe LLM provider connectivity and model availability.
        """
        return await self.llm.health()


chat_service = ChatService()