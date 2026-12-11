"""One small LLM client. Works with any OpenAI-compatible API (Groq, Gemini, ...).

Settings come from .env (never commit .env):
    LLM_API_KEY    your key
    LLM_BASE_URL   Groq:   https://api.groq.com/openai/v1
                   Gemini: https://generativelanguage.googleapis.com/v1beta/openai/
    LLM_MODEL      a model your console lists today
"""
import os
import time

from dotenv import load_dotenv

load_dotenv()

TIMEOUT_S = 60
RETRIES = 1           # one retry with back-off, then give up (the API returns 503)


class LLMError(Exception):
    """The LLM could not be reached or returned nothing usable."""


class LLMClient:
    def __init__(self):
        from openai import OpenAI
        key, base, self.model = (os.getenv("LLM_API_KEY"), os.getenv("LLM_BASE_URL"), os.getenv("LLM_MODEL"))
        missing = [n for n, v in [("LLM_API_KEY", key), ("LLM_BASE_URL", base), ("LLM_MODEL", self.model)] if not v]
        if missing:
            raise LLMError(f"Missing settings in .env: {', '.join(missing)}")
        self.client = OpenAI(api_key=key, base_url=base, timeout=TIMEOUT_S)
        self.last_usage = None

    def chat(self, system, user):
        self.last_usage = None
        last_error = None
        for attempt in range(RETRIES + 1):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    temperature=0,
                    messages=[{"role": "system", "content": system},
                              {"role": "user", "content": user}],
                )
                usage = getattr(resp, "usage", None)
                if usage is not None:
                    self.last_usage = {
                        "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                        "completion_tokens": int(getattr(usage, "completion_tokens", 0) or 0),
                        "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
                    }
                text = (resp.choices[0].message.content or "").strip()
                if text:
                    return text
                last_error = "empty response"
            except Exception as exc:          # rate limit, timeout, network, 5xx ...
                cause = exc.__cause__ or exc.__context__
                last_error = f"{type(exc).__name__}: {exc}" + \
                    (f" (cause: {type(cause).__name__}: {cause})" if cause else "")
            if attempt < RETRIES:
                time.sleep(2 * (attempt + 1))
        raise LLMError(f"LLM call failed: {last_error}")
