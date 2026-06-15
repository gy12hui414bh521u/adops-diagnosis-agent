"""Optional DeepSeek-compatible transport for the controlled report writer."""

from collections.abc import Callable, Mapping
from copy import deepcopy
import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_TIMEOUT = 30.0

Transport = Callable[
    [str, dict[str, str], bytes, float],
    Any,
]


class DeepSeekAdapterError(ValueError):
    """Raised when adapter configuration or provider output is unusable."""


def _default_transport(
    url: str,
    headers: dict[str, str],
    body: bytes,
    timeout: float,
) -> Any:
    request = Request(
        url,
        data=body,
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.read()
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()
        suffix = f": {detail}" if detail else ""
        raise DeepSeekAdapterError(
            f"DeepSeek request failed with HTTP {exc.code}{suffix}"
        ) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise DeepSeekAdapterError(
            f"DeepSeek request failed: {exc}"
        ) from exc


def _decode_response(response: Any) -> dict[str, Any]:
    if isinstance(response, Mapping):
        return deepcopy(dict(response))
    if isinstance(response, bytes):
        text = response.decode("utf-8")
    elif isinstance(response, str):
        text = response
    else:
        raise DeepSeekAdapterError(
            "DeepSeek response must be a mapping, JSON string, or bytes"
        )

    try:
        decoded = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DeepSeekAdapterError(
            "DeepSeek response is not valid JSON"
        ) from exc
    if not isinstance(decoded, dict):
        raise DeepSeekAdapterError(
            "DeepSeek JSON response must be an object"
        )
    return decoded


def _extract_content(response: Any) -> str:
    payload = _decode_response(response)
    if "error" in payload:
        error = payload["error"]
        if isinstance(error, Mapping):
            message = error.get("message")
        else:
            message = error
        detail = str(message).strip() if message is not None else "unknown"
        raise DeepSeekAdapterError(f"DeepSeek provider error: {detail}")

    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        raise DeepSeekAdapterError(
            "DeepSeek response must contain at least one choice"
        )
    first_choice = choices[0]
    if not isinstance(first_choice, Mapping):
        raise DeepSeekAdapterError(
            "DeepSeek response choice must be an object"
        )
    message = first_choice.get("message")
    if not isinstance(message, Mapping):
        raise DeepSeekAdapterError(
            "DeepSeek response choice must contain a message object"
        )
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise DeepSeekAdapterError(
            "DeepSeek response message content must be a non-empty string"
        )
    return content


class DeepSeekAdapter:
    """Callable adapter that returns provider text to T021 safety checks."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        transport: Transport | None = None,
    ) -> None:
        resolved_api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not isinstance(resolved_api_key, str) or not resolved_api_key.strip():
            raise DeepSeekAdapterError(
                "DeepSeek API key is required via api_key or "
                "DEEPSEEK_API_KEY"
            )
        resolved_base_url = (
            base_url or os.getenv("DEEPSEEK_BASE_URL") or DEFAULT_BASE_URL
        )
        resolved_model = model or os.getenv("DEEPSEEK_MODEL") or DEFAULT_MODEL
        if not isinstance(resolved_base_url, str) or not resolved_base_url.strip():
            raise DeepSeekAdapterError(
                "DeepSeek base URL must be a non-empty string"
            )
        if not isinstance(resolved_model, str) or not resolved_model.strip():
            raise DeepSeekAdapterError(
                "DeepSeek model must be a non-empty string"
            )
        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or timeout <= 0
        ):
            raise DeepSeekAdapterError(
                "DeepSeek timeout must be a positive number"
            )
        if transport is not None and not callable(transport):
            raise TypeError("transport must be callable")

        self._api_key = resolved_api_key.strip()
        self.base_url = resolved_base_url.rstrip("/")
        self.model = resolved_model.strip()
        self.timeout = float(timeout)
        self.transport = transport or _default_transport

    def __call__(self, prompt: dict[str, Any]) -> str:
        if not isinstance(prompt, dict):
            raise TypeError("prompt must be a dict")

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": json.dumps(
                        prompt,
                        ensure_ascii=False,
                        separators=(",", ":"),
                    ),
                }
            ],
            "response_format": {"type": "json_object"},
            "stream": False,
            "temperature": 0,
        }
        body = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

        try:
            response = self.transport(url, headers, body, self.timeout)
        except DeepSeekAdapterError:
            raise
        except Exception as exc:
            raise DeepSeekAdapterError(
                f"DeepSeek transport failed: {exc}"
            ) from exc
        return _extract_content(response)
