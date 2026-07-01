"""深信服 AI 平台 API 客户端 (FR-BASE-002)"""
import time
import logging
from typing import Optional, Dict, Any
import httpx
from config.settings import settings

logger = logging.getLogger(__name__)


class LLMClient:
    MODEL_OPS_GPT = "ops_gpt"
    MODEL_DETECT_GPT = "detect_gpt"

    def __init__(self, api_key=None, max_retries=3, timeout=30):
        self.api_key = api_key or settings.SANGFOR_API_KEY
        self.max_retries = max_retries
        self.timeout = timeout

    def _get_endpoint(self, model):
        if model == self.MODEL_OPS_GPT:
            return settings.SANGFOR_OPS_GPT_ENDPOINT
        elif model == self.MODEL_DETECT_GPT:
            return settings.SANGFOR_DETECT_GPT_ENDPOINT
        raise ValueError(f"Unknown model: {model}")

    async def chat(self, model, prompt, history=None, temperature=0.1):
        endpoint = self._get_endpoint(model)
        messages = history or []
        messages.append({"role": "user", "content": prompt})

        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                start = time.time()
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        endpoint,
                        json={"messages": messages, "temperature": temperature},
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json",
                        },
                    )
                    response.raise_for_status()
                    data = response.json()
                    elapsed_ms = int((time.time() - start) * 1000)
                    return {
                        "content": data["choices"][0]["message"]["content"],
                        "model": model,
                        "tokens": data.get("usage", {}).get("total_tokens", 0),
                        "elapsed_ms": elapsed_ms,
                    }
            except httpx.TimeoutException:
                last_error = f"Timeout ({self.timeout}s)"
            except httpx.HTTPStatusError as e:
                if e.response.status_code in (401, 403):
                    raise
                last_error = f"HTTP {e.response.status_code}"
            except Exception as e:
                last_error = str(e)
            if attempt < self.max_retries:
                time.sleep(2 ** attempt)
        raise RuntimeError(f"LLM call failed after {self.max_retries} retries: {last_error}")
