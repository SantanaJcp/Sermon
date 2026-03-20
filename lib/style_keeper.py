import os
import sys
import httpx
# Add project root to path (parent of lib/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib.supabase_integration import SupabaseIntegration
from typing import Optional

DEFAULT_STYLE_PROMPT = (
    "BibleProject illustration style — warm earth tones, stylized figures, "
    "symbolic imagery, minimalist background, artbook quality, A4 landscape format"
)

MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY")
if not MINIMAX_API_KEY:
    raise ValueError("MINIMAX_API_KEY environment variable is not set")
MINIMAX_API_BASE = os.getenv("MINIMAX_API_BASE", "https://api.minimax.chat/v1")

class StyleKeeper:
    def __init__(self):
        self.supabase = SupabaseIntegration()

    def get_current_style_prompt(self, quarter: int, year: int) -> str:
        """Get the current style prompt for a given quarter/year."""
        result = self.supabase.client.table('style_keeper').select('style_prompt_text').eq('quarter', quarter).eq('year', year).execute()
        if result.data:
            return result.data[0]['style_prompt_text']
        # Fall back to most recent prior quarter's prompt
        prior = self.supabase.client.table('style_keeper').select('style_prompt_text').order('year', ascending=False).order('quarter', ascending=False).limit(1).execute()
        return prior.data[0]['style_prompt_text'] if prior.data else DEFAULT_STYLE_PROMPT

    def _call_minimax_vision(self, art_url: str, current_prompt: str) -> str:
        """
        Use MiniMax to analyze a church artwork URL and suggest a refined style prompt.
        MiniMax-Text-01 is a text model, so we pass the art URL as context.
        """
        prompt = f"""Analyze this church artwork URL: {art_url}
Extract the visual style characteristics — color palette, figure style, symbolic elements, background treatment.
Given the current style guidance: "{current_prompt}"
Suggest 1-2 specific refinements to make future AI-generated covers match this artwork's aesthetic.
Return ONLY a refined prompt string, max 200 characters. No explanation."""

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
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()
            try:
                return data["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as e:
                raise ValueError(f"Unexpected response format from MiniMax API: {e}") from e

    def evaluate_and_update(self, quarter: int, year: int, church_art_urls: list[str], notes: Optional[str] = None):
        """
        After a quarter ends, evaluate the church's submitted artwork and update style guidance.
        This is the auto-improve loop — it calls MiniMax for each art URL, accumulates refinements,
        and stores an improved prompt for the next quarter.
        """
        current_prompt = self.get_current_style_prompt(quarter, year)
        refined_prompt = current_prompt

        evaluation_parts = [f"Evaluated {len(church_art_urls)} artwork pieces for Q{quarter} {year}."]

        for art_url in church_art_urls:
            try:
                suggestion = self._call_minimax_vision(art_url, refined_prompt)
                evaluation_parts.append(f"From {art_url}: {suggestion}")
                # Merge suggestion: append to current prompt
                if suggestion and suggestion != refined_prompt:
                    refined_prompt = f"{refined_prompt} {suggestion}"
            except Exception as e:
                evaluation_parts.append(f"Failed to analyze {art_url}: {e}")

        if notes:
            evaluation_parts.append(f"Manual notes: {notes}")

        evaluation_text = " | ".join(evaluation_parts)

        # Upsert style keeper record
        try:
            self.supabase.client.table('style_keeper').upsert({
                'quarter': quarter,
                'year': year,
                'style_prompt_text': refined_prompt[:500],  # truncate to fit column
                'evaluation_notes': evaluation_text,
            }, on_conflict='quarter,year')
        except Exception as e:
            evaluation_parts.append(f"Failed to upsert style record: {e}")

        return refined_prompt