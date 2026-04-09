"""
openrouter_provider.py
----------------------
Async HTTP provider for the OpenRouter API.

Why OpenRouter?
---------------
OpenRouter is a unified API gateway that routes requests to models from
Anthropic, OpenAI, Google, Meta, Mistral, and others — all through a
single endpoint and a single API key.

Why a dedicated provider class?
--------------------------------
Separating the HTTP transport layer from the story generation logic is a
core architectural principle of this system.  The pipelines (planner,
writer, editor) describe *what* to generate.  This provider handles *how*
to send that request to a model.

Consequence: swapping from OpenRouter to a direct provider (e.g. raw
Anthropic SDK, a local Ollama instance) only requires changing this file.
Nothing in the pipeline or service layers needs to change.

This file uses httpx directly rather than the openai SDK so the request
construction is fully visible and easy to explain in a dissertation context.
"""

import time
import asyncio
import logging
from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

# ── Constants ────────────────────────────────────────────────────────────────

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
VENICE_API_URL = "https://api.venice.ai/api/v1/chat/completions"

# Default system prompt injected into every request unless overridden.
# Keeping it here (rather than in each prompt builder) ensures a consistent
# persona across all pipeline stages.
DEFAULT_SYSTEM_PROMPT = (
    "You are a creative writing assistant specialising in age-appropriate "
    "storytelling. Follow all formatting instructions exactly. "
    "Always complete your final sentence."
)


# ── Custom exception ─────────────────────────────────────────────────────────

class OpenRouterError(Exception):
    """
    Raised when the OpenRouter API returns an error or an unexpected response.

    Wrapping provider errors in a custom exception type means the pipeline
    and service layers can catch OpenRouterError specifically, rather than
    catching broad Exception and accidentally swallowing unrelated bugs.
    """

    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.status_code = status_code

    def __str__(self) -> str:
        if self.status_code:
            return f"[HTTP {self.status_code}] {super().__str__()}"
        return super().__str__()


# ── Response metadata ────────────────────────────────────────────────────────

@dataclass
class GenerationMetadata:
    """
    Optional metadata extracted from the OpenRouter response.

    Not all models return token counts, so fields default to None.
    This data is useful for cost estimation and dissertation analysis.
    """

    model: str                        # model that actually served the request
    input_tokens: Optional[int]       # prompt token count
    output_tokens: Optional[int]      # completion token count
    latency_ms: float                 # wall-clock time for the HTTP round-trip


# ── Provider ─────────────────────────────────────────────────────────────────

class OpenRouterProvider:
    """
    Async HTTP client for the OpenRouter chat completions API.

    Usage
    -----
    provider = OpenRouterProvider()
    text = await provider.generate(
        model="anthropic/claude-3.5-sonnet",
        messages=[{"role": "user", "content": "Write a short story about a fox."}],
    )

    The provider is intentionally stateless beyond the shared httpx client,
    so a single instance can be safely reused across all pipeline stages.
    """

    def __init__(self) -> None:
        # A single AsyncClient is reused for all requests.
        # This keeps TCP connections alive between calls (connection pooling),
        # which reduces latency on multi-stage pipelines.
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(120.0),   # generous timeout for long generations
        )

    def _resolve_endpoint(self, model: str) -> tuple[str, dict, str]:
        """
        Resolve endpoint + headers by model id.

        To call Venice directly, set model as `venice/<model_name>`, e.g.
        `venice/venice-uncensored`.
        """
        if model.startswith("venice/"):
            venice_model = model.split("/", 1)[1]
            if not settings.venice_api_key:
                raise OpenRouterError(
                    "VENICE_API_KEY is missing but a Venice model was requested."
                )
            return (
                VENICE_API_URL,
                {
                    "Authorization": f"Bearer {settings.venice_api_key}",
                    "Content-Type": "application/json",
                },
                venice_model,
            )

        return (
            OPENROUTER_API_URL,
            {
                "Authorization": f"Bearer {settings.openrouter_api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "AI Story Co-Creation System",
            },
            model,
        )

    async def generate(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.8,
        max_tokens: int | None = None,
        system_prompt: str | None = None,
    ) -> str:
        """
        Send a chat completion request to OpenRouter and return the assistant text.

        Parameters
        ----------
        model         : OpenRouter model identifier, e.g. "anthropic/claude-3.5-sonnet".
                        See https://openrouter.ai/models for the full list.
        messages      : Conversation history in OpenAI message format:
                        [{"role": "user", "content": "..."}, ...]
                        Do NOT include a system message here — pass system_prompt instead.
        temperature   : Sampling temperature.  Higher values (e.g. 0.9) produce more
                        creative output; lower values (e.g. 0.3) produce more focused output.
        max_tokens    : Maximum tokens to generate.  None lets OpenRouter use the model default.
        system_prompt : Override the default system prompt for this request.

        Returns
        -------
        str
            The assistant's reply text, stripped of leading/trailing whitespace.

        Raises
        ------
        OpenRouterError
            If the API returns a non-2xx status, an empty response, or a
            malformed JSON body.
        """
        # Prepend the system message so it is always the first turn
        full_messages = [
            {"role": "system", "content": system_prompt or DEFAULT_SYSTEM_PROMPT},
            *messages,
        ]

        endpoint_url, headers, upstream_model = self._resolve_endpoint(model)

        payload: dict = {
            "model": upstream_model,
            "messages": full_messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        t0 = time.perf_counter()

        max_attempts = 6
        base_backoff = 2.0  # increased base backoff

        for attempt in range(1, max_attempts + 1):
            try:
                response = await self._client.post(
                    endpoint_url,
                    json=payload,
                    headers=headers,
                )
            except httpx.RequestError as exc:
                # Network-level failure (DNS, timeout, connection refused, etc.)
                raise OpenRouterError(f"Network error contacting OpenRouter: {exc}") from exc

            latency_ms = (time.perf_counter() - t0) * 1000

            if response.status_code in (429, 502, 503, 504):
                # Retry on rate limit and transient server errors
                if attempt == max_attempts:
                    break
                # Use longer backoff for rate limits
                if response.status_code == 429:
                    wait = base_backoff * (3 ** (attempt - 1))  # 2, 6, 18, 54, 162 seconds
                else:
                    wait = base_backoff * (2 ** (attempt - 1))  # 2, 4, 8, 16, 32 seconds
                logger.warning(
                    "OpenRouter %s on attempt %d/%d, status %d, retrying in %.1fs",
                    "rate-limit" if response.status_code == 429 else "transient error",
                    attempt,
                    max_attempts,
                    response.status_code,
                    wait,
                )
                await asyncio.sleep(wait)
                continue

            if response.status_code != 200:
                # Try to extract the error message from the response body
                try:
                    error_body = response.json()
                    detail = error_body.get("error", {}).get("message", response.text)
                except Exception:
                    detail = response.text
                raise OpenRouterError(
                    f"OpenRouter request failed: {detail}",
                    status_code=response.status_code,
                )

            break

        if response.status_code != 200:
            try:
                error_body = response.json()
                detail = error_body.get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            raise OpenRouterError(
                f"OpenRouter request failed after retries: {detail}",
                status_code=response.status_code,
            )

        # ── Parse response ────────────────────────────────────────────────
        try:
            data = response.json()
        except Exception as exc:
            raise OpenRouterError("OpenRouter returned non-JSON response.") from exc

        try:
            content: str = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise OpenRouterError(
                f"Unexpected OpenRouter response structure: {data}"
            ) from exc

        if not content or not content.strip():
            raise OpenRouterError(
                f"OpenRouter returned an empty completion for model '{model}'."
            )

        # ── Log metadata ──────────────────────────────────────────────────
        usage = data.get("usage", {})
        meta = GenerationMetadata(
            model=data.get("model", model),
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            latency_ms=round(latency_ms, 2),
        )
        logger.info(
            "OpenRouter | model=%s latency=%.0fms in=%s out=%s",
            meta.model,
            meta.latency_ms,
            meta.input_tokens,
            meta.output_tokens,
        )

        return content.strip()

    async def generate_with_metadata(
        self,
        model: str,
        messages: list[dict],
        temperature: float = 0.8,
        max_tokens: int | None = None,
        system_prompt: str | None = None,
    ) -> tuple[str, GenerationMetadata]:
        """
        Same as generate() but also returns the GenerationMetadata.

        Use this when you need token counts or latency for logging or
        cost analysis (e.g. in the orchestration service's run log).
        """
        full_messages = [
            {"role": "system", "content": system_prompt or DEFAULT_SYSTEM_PROMPT},
            *messages,
        ]

        endpoint_url, headers, upstream_model = self._resolve_endpoint(model)

        payload: dict = {
            "model": upstream_model,
            "messages": full_messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        t0 = time.perf_counter()

        max_attempts = 6
        base_backoff = 2.0

        for attempt in range(1, max_attempts + 1):
            try:
                response = await self._client.post(
                    endpoint_url,
                    json=payload,
                    headers=headers,
                )
            except httpx.RequestError as exc:
                raise OpenRouterError(f"Network error contacting OpenRouter: {exc}") from exc

            latency_ms = (time.perf_counter() - t0) * 1000

            if response.status_code in (429, 502, 503, 504):
                # Retry on rate limit and transient server errors
                if attempt == max_attempts:
                    break
                # Use longer backoff for rate limits
                if response.status_code == 429:
                    wait = base_backoff * (3 ** (attempt - 1))  # 2, 6, 18, 54, 162 seconds
                else:
                    wait = base_backoff * (2 ** (attempt - 1))  # 2, 4, 8, 16, 32 seconds
                logger.warning(
                    "OpenRouter %s on attempt %d/%d, status %d, retrying in %.1fs",
                    "rate-limit" if response.status_code == 429 else "transient error",
                    attempt,
                    max_attempts,
                    response.status_code,
                    wait,
                )
                await asyncio.sleep(wait)
                continue

            if response.status_code != 200:
                try:
                    error_body = response.json()
                    detail = error_body.get("error", {}).get("message", response.text)
                except Exception:
                    detail = response.text
                raise OpenRouterError(
                    f"OpenRouter request failed: {detail}",
                    status_code=response.status_code,
                )

            break

        if response.status_code != 200:
            try:
                error_body = response.json()
                detail = error_body.get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            raise OpenRouterError(
                f"OpenRouter request failed: {detail}",
                status_code=response.status_code,
            )

        try:
            data = response.json()
            content: str = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, Exception) as exc:
            raise OpenRouterError(
                f"Unexpected OpenRouter response structure: {data}"
            ) from exc

        if not content or not content.strip():
            raise OpenRouterError(
                f"OpenRouter returned an empty completion for model '{model}'."
            )

        usage = data.get("usage", {})
        meta = GenerationMetadata(
            model=data.get("model", model),
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            latency_ms=round(latency_ms, 2),
        )

        return content.strip(), meta

    async def close(self) -> None:
        """Close the underlying httpx client. Call on application shutdown."""
        await self._client.aclose()

    async def complete(
        self,
        model: str,
        prompt: str,
        stage_name: str,
        prompt_version: str,
        temperature: float = 0.8,
        max_tokens: int = 2000,
        system_prompt: str | None = None,
    ):
        """
        Pipeline-facing method that wraps generate_with_metadata() and returns
        a StageOutput.  Used by all pipeline classes (single_model, planner_writer,
        writer_editor, full_chain) so they don't need to construct StageOutput
        themselves.

        Parameters mirror generate() with the addition of stage_name and
        prompt_version for structured logging.
        """
        from app.models.pipeline_types import StageOutput

        request_messages = [{"role": "user", "content": prompt}]
        fallback_model = settings.venice_fallback_model
        timeout_s = settings.trinity_fallback_timeout_seconds
        is_trinity_request = "trinity" in model.lower()

        if is_trinity_request:
            try:
                text, meta = await asyncio.wait_for(
                    self.generate_with_metadata(
                        model=model,
                        messages=request_messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        system_prompt=system_prompt,
                    ),
                    timeout=timeout_s,
                )
            except asyncio.TimeoutError:
                logger.warning(
                    "Primary model '%s' exceeded %ss; falling back to '%s'.",
                    model,
                    timeout_s,
                    fallback_model,
                )
                text, meta = await self.generate_with_metadata(
                    model=fallback_model,
                    messages=request_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    system_prompt=system_prompt,
                )
        else:
            text, meta = await self.generate_with_metadata(
                model=model,
                messages=request_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                system_prompt=system_prompt,
            )

        return StageOutput(
            stage_name=stage_name,
            model_used=meta.model,
            prompt_version=prompt_version,
            raw_output=text,
            latency_ms=meta.latency_ms,
            input_tokens=meta.input_tokens or 0,
            output_tokens=meta.output_tokens or 0,
        )


