import pytest
from unittest.mock import MagicMock, patch

def test_get_latest_uploads_returns_video_list():
    with patch("lib.youtube.build") as mock_build:
        mock_youtube = MagicMock()
        mock_build.return_value = mock_youtube

        mock_youtube.channels().list().execute.return_value = {
            "items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU123"}}}]
        }
        mock_youtube.playlistItems().list().execute.return_value = {
            "items": [{
                "snippet": {
                    "resourceId": {"videoId": "vid123"},
                    "title": "Sunday Sermon - March 15",
                    "publishedAt": "2026-03-15T10:00:00Z",
                    "channelTitle": "Church Channel",
                    "thumbnails": {"high": {"url": "https://img.youtube.com/vi/vid123/hqdefault.jpg"}}
                }
            }]
        }

        from lib.youtube import get_latest_uploads
        result = get_latest_uploads(mock_youtube, "channel123")

        assert len(result) == 1
        assert result[0]["video_id"] == "vid123"
        assert result[0]["title"] == "Sunday Sermon - March 15"

def test_get_video_transcript_returns_text():
    with patch("lib.youtube.YouTubeTranscriptApi") as mock_api:
        mock_api.get_transcript.return_value = [
            {"text": "Hello world"},
            {"text": "This is a sermon"},
        ]

        from lib.youtube import get_video_transcript
        result = get_video_transcript("vid123")

        assert result == "Hello world This is a sermon"