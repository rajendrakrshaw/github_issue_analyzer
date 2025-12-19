import httpx
import json
from typing import List, Dict, Any
from app.core.config import settings

MAX_ISSUES = 10
MAX_BODY_CHARS = 200
MAX_OUTPUT_TOKENS = 300


async def analyze_issues_stream(
    issues: List[Dict[str, Any]],
    prompt: str
):
    if not issues:
        yield "No issues found to analyze."
        return

    issues = issues[:MAX_ISSUES]

    issues_text = ""
    for issue in issues:
        body = (issue.get("body") or "")[:MAX_BODY_CHARS]
        issues_text += (
            f"Title: {issue['title']}\n"
            f"Body: {body}\n\n"
        )

    full_prompt = f"""
Analyze the following GitHub issues.

Issues:
{issues_text}

User request:
{prompt}
"""

    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": True,
        "options": {
            "num_predict": MAX_OUTPUT_TOKENS
        }
    }

    timeout = httpx.Timeout(
        connect=30.0,
        read=None,   # REQUIRED for streaming
        write=30.0,
        pool=30.0
    )

    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream(
            "POST",
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json=payload
        ) as response:

            if response.status_code != 200:
                yield f"Error from Ollama: {response.status_code}"
                return

            async for line in response.aiter_lines():
                if not line:
                    continue

                try:
                    data = json.loads(line)   # ✅ CORRECT
                except json.JSONDecodeError:
                    continue

                if "response" in data:
                    yield data["response"]

                if data.get("done"):
                    break
