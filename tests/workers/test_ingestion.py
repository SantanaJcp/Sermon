import pytest
from unittest.mock import MagicMock, patch

def test_run_ingestion_skips_existing_videos():
    with patch("workers.ingestion.get_youtube_client") as mock_yc, \
         patch("workers.ingestion.get_latest_uploads") as mock_uploads, \
         patch("workers.ingestion.SupabaseIntegration") as mock_si:

        mock_youtube = MagicMock()
        mock_yc.return_value = mock_youtube

        mock_uploads.return_value = [
            {"video_id": "vid123", "title": "Sermon 1", "published_at": "2026-03-15T10:00:00Z"}
        ]

        mock_supabase = MagicMock()
        mock_si.return_value = mock_supabase
        mock_supabase.get_sermon_by_video_id.return_value = {"id": "existing"}  # Already exists

        from workers.ingestion import run_ingestion
        run_ingestion()

        mock_supabase.create_sermon.assert_not_called()  # Should skip existing

def test_run_ingestion_creates_sermon_and_processes():
    with patch("workers.ingestion.get_youtube_client") as mock_yc, \
         patch("workers.ingestion.get_latest_uploads") as mock_uploads, \
         patch("workers.ingestion.get_video_transcript") as mock_transcript, \
         patch("workers.ingestion.generate_theme_summary") as mock_summary, \
         patch("workers.ingestion.SupabaseIntegration") as mock_si, \
         patch("workers.ingestion._send_review_email") as mock_email:

        mock_youtube = MagicMock()
        mock_yc.return_value = mock_youtube

        mock_uploads.return_value = [
            {"video_id": "vid123", "title": "Sermon 1", "published_at": "2026-03-15T10:00:00Z"}
        ]

        mock_supabase = MagicMock()
        mock_si.return_value = mock_supabase
        mock_supabase.get_sermon_by_video_id.return_value = None  # New video
        mock_supabase.create_sermon.return_value = {"id": "sermon-123", "title": "Sermon 1"}
        mock_transcript.return_value = "This is the transcript"
        mock_summary.return_value = {
            "theme": "Faith and Grace",
            "summary": "Paragraph 1\n\nParagraph 2",
            "quotes": ["Quote 1", "Quote 2"]
        }

        from workers.ingestion import run_ingestion
        run_ingestion()

        mock_supabase.create_sermon.assert_called_once()
        mock_supabase.update_sermon.assert_any_call("sermon-123", {"status": "processing"})
        mock_supabase.update_sermon.assert_any_call("sermon-123", {"transcript": "This is the transcript"})
        mock_supabase.update_sermon.assert_any_call("sermon-123", {
            "theme": "Faith and Grace",
            "summary": "Paragraph 1\n\nParagraph 2",
            "quotes": ["Quote 1", "Quote 2"],
            "status": "review",
        })
        mock_email.assert_called_once()