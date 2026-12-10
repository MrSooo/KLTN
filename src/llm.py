"""Minimal OpenAI-compatible chat client (urllib only) — zero deps so `-I` stays clean.

Reads LLM_* from the process environment. No key+model => enabled() is False and
complete() returns None — LLM-backed steps then fall back to deterministic behavior.
"""
import json
import os
import time
import urllib.error
import urllib.request

MAX_ATTEMPTS = 3
RETRY_BASE_SECONDS = 0.5


class LLMRequestError(RuntimeError):
    """A configured LLM request failed after the permitted attempts."""


def _env(name):
    return os.environ.get(name, "").strip()


def enabled():
    """True when a key + model are configured."""
    return bool(_env("LLM_API_KEY") and _env("LLM_MODEL"))


def _strip_fences(text):
    """Drop a single surrounding ```...``` fenced block Qwen may wrap around JSON answers."""
    lines = text.splitlines()
    if lines and lines[0].lstrip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def _extract_content(body):
    """Return choices[0].message.content (string), or None when absent / non-string.

    Qwen3.8 reasoning models emit `reasoning_content` (chain-of-thought) alongside
    `content` (the answer). We read only `content`; the extra `reasoning_content` key
    never reaches callers. Missing / non-string content => None, so callers treat it
    as "LLM returned nothing" instead of crashing.
    """
    try:
        msg = body["choices"][0]["message"]
    except (KeyError, IndexError, TypeError):
        return None
    content = msg.get("content")
    if not isinstance(content, str):
        return None
    content = content.strip()
    return _strip_fences(content) if content else ""


def complete(prompt, system=None, temperature=None, max_tokens=None):
    """Call chat completions; return content, None if unconfigured, or raise on failure."""
    if not enabled():
        return None
    base = _env("LLM_BASE_URL") or "https://api.openai.com/v1"
    url = base.rstrip("/") + "/chat/completions"
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {"model": _env("LLM_MODEL"), "messages": messages}
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    # Alibaba reasoning models: LLM_ENABLE_THINKING=false skips the thinking pass
    # (no reasoning_content) and returns much faster — right for high-volume extraction.
    thinking = _env("LLM_ENABLE_THINKING").strip().lower()
    if thinking in ("0", "false", "off", "no"):
        payload["enable_thinking"] = False
    elif thinking in ("1", "true", "on", "yes"):
        payload["enable_thinking"] = True
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + _env("LLM_API_KEY")},
    )
    try:
        timeout = float(_env("LLM_TIMEOUT") or 60)
    except ValueError as exc:
        raise ValueError("LLM_TIMEOUT must be a positive number of seconds") from exc
    if timeout <= 0:
        raise ValueError("LLM_TIMEOUT must be a positive number of seconds")

    for attempt in range(MAX_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            content = _extract_content(body)
            if content is None:
                raise LLMRequestError("LLM response has no textual choices[0].message.content")
            return content
        except urllib.error.HTTPError as exc:
            retryable = exc.code == 429 or 500 <= exc.code <= 599
            if not retryable or attempt + 1 == MAX_ATTEMPTS:
                raise LLMRequestError(
                    f"LLM HTTP {exc.code} after {attempt + 1} attempt(s)"
                ) from exc
        except (urllib.error.URLError, OSError) as exc:
            if attempt + 1 == MAX_ATTEMPTS:
                raise LLMRequestError(
                    f"LLM transport failed after {attempt + 1} attempt(s): {type(exc).__name__}"
                ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LLMRequestError(f"LLM returned an invalid JSON response: {exc}") from exc
        time.sleep(RETRY_BASE_SECONDS * (2 ** attempt))

    raise AssertionError("unreachable")