"""
SysFix LLM Client

Wrapper around the Groq API. If you switch from Groq to Gemini or OpenRouter,
only this file changes. Every other file calls llm.client methods.
"""

import json
import time
from groq import Groq

from sysfix.config import settings
from sysfix.logger import logger


class LLMClient:
    """Unified LLM client. Wraps Groq API with logging and error handling."""

    def __init__(self):
        self._client = None
        self.model = settings.MODEL
        self.temperature = settings.TEMPERATURE

    @property
    def client(self) -> Groq:
        """Lazy init — only creates client when first called."""
        if self._client is None:
            if not settings.GROQ_API_KEY:
                raise RuntimeError(
                    "GROQ_API_KEY not set. "
                    "Copy .env.example to .env and add your key."
                )
            self._client = Groq(api_key=settings.GROQ_API_KEY)
        return self._client

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float | None = None,
        json_mode: bool = False,
    ) -> str:
        """
        Send a chat completion request.

        Args:
            system_prompt: System instructions for the LLM.
            user_message: The user's input / problem description.
            temperature: Override default temperature.
            json_mode: If True, request JSON response format.

        Returns:
            The LLM's response text.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
            "max_tokens": 2048,
        }

        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        logger.info(f"LLM request | model={self.model} | json_mode={json_mode}")
        logger.debug(f"System prompt: {system_prompt[:200]}...")
        logger.debug(f"User message: {user_message[:200]}...")

        start = time.time()
        try:
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content or ""
            elapsed = time.time() - start

            logger.info(f"LLM response | {elapsed:.2f}s | tokens={response.usage.total_tokens if response.usage else '?'}")
            logger.debug(f"Response: {content[:300]}...")

            return content

        except Exception as e:
            elapsed = time.time() - start
            logger.error(f"LLM error after {elapsed:.2f}s: {e}")
            raise

    def chat_json(self, system_prompt: str, user_message: str) -> dict:
        """
        Send a chat request and parse the response as JSON.

        Returns:
            Parsed JSON dict.

        Raises:
            json.JSONDecodeError: If response isn't valid JSON.
        """
        raw = self.chat(system_prompt, user_message, json_mode=True)

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("JSON parse failed, attempting to extract JSON from response")
            # Try to find JSON in the response (LLM sometimes wraps in markdown)
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start != -1 and end > start:
                return json.loads(raw[start:end])
            raise

    def is_available(self) -> bool:
        """Check if the LLM API is reachable. Used by health command."""
        try:
            response = self.chat(
                system_prompt="Reply with exactly: ok",
                user_message="health check",
                temperature=0,
            )
            return "ok" in response.lower()
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False


# Singleton instance — import this everywhere
llm = LLMClient()
