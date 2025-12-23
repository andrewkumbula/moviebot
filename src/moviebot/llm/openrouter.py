from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import httpx


@dataclass
class OpenRouterClient:
    api_key: str
    base_url: str
    model: str
    app_name: str
    app_url: str

    async def chat(self, messages: List[Dict[str, str]], timeout_s: int = 60) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        if self.app_name:
            headers["X-Title"] = self.app_name
        if self.app_url:
            headers["HTTP-Referer"] = self.app_url

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,
        }

        retries = 2
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            for attempt in range(retries + 1):
                try:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    if resp.status_code in {429, 500, 502, 503, 504}:
                        if attempt < retries:
                            continue
                    resp.raise_for_status()
                    data = resp.json()
                    return data["choices"][0]["message"]["content"]
                except httpx.HTTPError:
                    if attempt >= retries:
                        raise
        return ""
