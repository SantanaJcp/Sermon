import os
import logging
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import Optional

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID")

if not YOUTUBE_API_KEY:
    raise ValueError("YOUTUBE_API_KEY environment variable is not set")
if not YOUTUBE_CHANNEL_ID:
    raise ValueError("YOUTUBE_CHANNEL_ID environment variable is not set")

def get_youtube_client():
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

def get_latest_uploads(youtube, channel_id: str, max_results: int = 5) -> list[dict]:
    """Fetch the latest videos from a channel's uploads playlist."""
    response = youtube.channels().list(
        part="contentDetails",
        id=channel_id
    ).execute()

    items = response.get("items", [])
    if not items:
        raise ValueError(f"No channel found for ID: {channel_id}")
    uploads_playlist_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    playlist_response = youtube.playlistItems().list(
        part="snippet",
        playlistId=uploads_playlist_id,
        maxResults=max_results
    ).execute()

    videos = []
    for item in playlist_response.get("items", []):
        snippet = item["snippet"]
        videos.append({
            "video_id": snippet["resourceId"]["videoId"],
            "title": snippet["title"],
            "published_at": snippet["publishedAt"],
            "thumbnail_url": snippet.get("thumbnails", {}).get("high", {}).get("url"),
            "channel_title": snippet["channelTitle"],
        })
    return videos

def get_video_transcript(video_id: str) -> Optional[str]:
    """Fetch transcript using youtube-transcript-api."""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=["en"])
        return " ".join([t["text"] for t in transcript])
    except Exception as e:
        logging.warning(f"Failed to get transcript for {video_id}: {e}")
        return None