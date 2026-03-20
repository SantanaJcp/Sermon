import os
import json
import httpx

MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY")
MINIMAX_API_BASE = os.getenv("MINIMAX_API_BASE", "https://api.minimax.chat/v1")

if not MINIMAX_API_KEY:
    raise ValueError("MINIMAX_API_KEY environment variable is not set")

def generate_theme_summary(transcript: str) -> dict:
    """Extract theme, 2-paragraph summary, and 2-3 key quotes from transcript via MiniMax."""
    prompt = f"""You are a sermon analyst. Given the following transcript, extract:
1. A one-line theme (e.g., "The Prodigal Son and Gods Unlimited Mercy")
2. A 2-paragraph summary of the sermon message
3. 2-3 key quotes (the most memorable, quotable lines from the sermon)

Return ONLY valid JSON in this format (no markdown, no extra text):
{{"theme": "...", "summary": "Paragraph 1\\n\\nParagraph 2", "quotes": ["Quote 1", "Quote 2", "Quote 3"]}}

Transcript:
{transcript[:8000]}

JSON:"""

    with httpx.Client() as client:
        response = client.post(
            f"{MINIMAX_API_BASE}/text/chatcompletion_v2",
            headers={
                "Authorization": f"Bearer {MINIMAX_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "MiniMax-Text-01",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            },
            timeout=60.0,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse MiniMax response as JSON: {e}") from e