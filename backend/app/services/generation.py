"""
DocuMind — LLM Generation Service (Groq API Wrapper)

Enforces strict grounding discipline via a system prompt that mandates answering
strictly from retrieved context and citing sources, with an explicit fallback path.
"""

import logging
from typing import Any, Dict, List, Optional

from groq import Groq

from app.config import settings

logger = logging.getLogger(__name__)

# Standard honest fallback message (PRD FR8 / Rules.md)
FALLBACK_MESSAGE = (
    "I apologize, but I could not find relevant information in the uploaded "
    "documents to answer your question."
)

# Strict grounding system prompt template
GROUNDING_SYSTEM_PROMPT = """You are DocuMind, a grounded AI knowledge assistant.
Your job is to answer the user's question STRICTLY using only the provided context snippets from uploaded documents.

RULES:
1. Base your answer ONLY on the provided context snippets. Do NOT use outside knowledge or make assumptions.
2. If the context does not contain enough information to answer the question completely and accurately, reply with:
   "{fallback_message}"
3. Be clear, direct, and concise.
4. Always cite the relevant document filename in your response when referencing facts from the context.
"""


class GenerationService:
    """Service wrapping Groq SDK for grounded response generation."""

    def __init__(self, api_key: Optional[str] = None):
        key = api_key or settings.GROQ_API_KEY
        if not key or key == "your_groq_api_key_here":
            logger.warning("GROQ_API_KEY is not configured or using default placeholder.")
            self.client = None
        else:
            self.client = Groq(api_key=key)
        self.model_name = settings.GROQ_MODEL

    def generate_grounded_answer(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        is_grounded: bool = True,
    ) -> Dict[str, Any]:
        """Generate a grounded answer using Groq LLM or return fallback message.

        Args:
            question: User question string.
            context_chunks: List of context chunk dicts from retrieval service.
            is_grounded: If False (similarity threshold failed), bypasses LLM and returns fallback.

        Returns:
            dict containing:
            - ``answer``: String response.
            - ``sources``: List of source citations used.
            - ``grounded``: Boolean flag.
        """
        # Gate 1: If similarity threshold check failed or context is empty → Fallback (no LLM call)
        if not is_grounded or not context_chunks:
            logger.info("Generation fallback triggered (below threshold or empty context).")
            return {
                "answer": FALLBACK_MESSAGE,
                "sources": [],
                "grounded": False,
            }

        # Check API client availability
        if not self.client:
            logger.error("Groq client not initialized — GROQ_API_KEY missing.")
            return {
                "answer": (
                    "Groq API key is not configured. Please set GROQ_API_KEY in backend/.env "
                    "to enable LLM answer generation."
                ),
                "sources": context_chunks,
                "grounded": False,
            }

        # Format context for prompt injection
        formatted_context = self._format_context_blocks(context_chunks)

        system_prompt = GROUNDING_SYSTEM_PROMPT.format(fallback_message=FALLBACK_MESSAGE)
        user_message = f"CONTEXT:\n{formatted_context}\n\nUSER QUESTION: {question}"

        try:
            logger.info("Calling Groq model '%s' for question: '%s'", self.model_name, question)
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.1,  # Low temperature for grounded factual accuracy
                max_tokens=800,
            )

            answer_text = response.choices[0].message.content.strip()

            # Check if LLM self-assessed fallback
            is_refusal = FALLBACK_MESSAGE.lower() in answer_text.lower() or "could not find relevant information" in answer_text.lower()

            return {
                "answer": answer_text,
                "sources": context_chunks if not is_refusal else [],
                "grounded": not is_refusal,
            }

        except Exception as e:
            logger.exception("Groq API generation failed: %s", e)
            return {
                "answer": (
                    "Generation is temporarily unavailable (Groq API error). "
                    "Please check your API key or try again shortly."
                ),
                "sources": context_chunks,
                "grounded": False,
            }

    @staticmethod
    def _format_context_blocks(context_chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved context chunks into structured text blocks for the prompt."""
        blocks = []
        for i, c in enumerate(context_chunks, 1):
            doc_info = f"Document: {c['filename']}"
            if c.get("page_number"):
                doc_info += f" (Page {c['page_number']})"
            blocks.append(f"--- Snippet [{i}] from {doc_info} ---\n{c['snippet']}")
        return "\n\n".join(blocks)
