import os
import sys
import logging
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.supabase_integration import SupabaseIntegration
from lib.youtube import get_youtube_client, get_latest_uploads, get_video_transcript
from lib.minimax import generate_theme_summary

def run_ingestion():
    """Main ingestion loop — checks for new videos and processes them."""
    try:
        supabase = SupabaseIntegration()
        youtube = get_youtube_client()
    except Exception as e:
        logging.error(f"Failed to initialize ingestion: {e}")
        return

    channel_id = os.environ.get("YOUTUBE_CHANNEL_ID")
    if not channel_id:
        logging.error("YOUTUBE_CHANNEL_ID environment variable is not set")
        return

    # Get latest 5 videos
    try:
        videos = get_latest_uploads(youtube, channel_id, max_results=5)
    except Exception as e:
        logging.error(f"Failed to get latest uploads: {e}")
        return

    for video in videos:
        video_id = video["video_id"]

        # Check if already in database
        existing = supabase.get_sermon_by_video_id(video_id)
        if existing:
            continue  # Already processed

        # Create pending sermon record
        sermon = supabase.create_sermon({
            "youtube_video_id": video_id,
            "title": video["title"],
            "upload_date": video["published_at"],
            "status": "pending",
        })

        sermon_id = sermon["id"]
        print(f"Created sermon record: {sermon_id} - {video['title']}")

        # Process: fetch transcript + MiniMax summary
        try:
            supabase.update_sermon(sermon_id, {"status": "processing"})

            transcript = get_video_transcript(video_id)
            if not transcript:
                print(f"No transcript for {video_id}, marking for manual review")
                supabase.update_sermon(sermon_id, {"status": "review"})
                continue

            supabase.update_sermon(sermon_id, {"transcript": transcript})

            # Generate theme + summary via MiniMax
            result = generate_theme_summary(transcript)
            supabase.update_sermon(sermon_id, {
                "theme": result["theme"],
                "summary": result["summary"],
                "quotes": result["quotes"],
                "status": "review",
            })

            print(f"Processed sermon {sermon_id}: {result['theme']}")

            # Send review email
            _send_review_email(sermon_id, video["title"], result["summary"])

        except Exception as e:
            print(f"Error processing {sermon_id}: {e}")
            supabase.update_sermon(sermon_id, {"status": "review"})

def _send_review_email(sermon_id: str, title: str, summary: str):
    """Trigger review email via Brevo API."""
    try:
        import brevo

        pastor_email = os.environ.get("PASTOR_EMAIL")
        brevo_from_email = os.environ.get("BREVO_FROM_EMAIL")
        review_base_url = os.environ.get("REVIEW_BASE_URL")

        if not pastor_email or not brevo_from_email or not review_base_url:
            logging.warning("Email environment variables not fully set, skipping review email")
            return

        api_instance = brevo.TransactionalEmailsApi(brevo.ApiClient(brevo.Configuration()))
        api_instance.send_transac_email(
            brevo.SendSmtpEmail(
                to=[brevo.SendSmtpEmailTo(email=pastor_email, name="Pastor")],
                sender=brevo.SendSmtpEmailSender(email=brevo_from_email, name="Sermon Archive"),
                subject=f"Review: {title}",
                html_content=f"<p>Please review this sermon: <a href='{review_base_url}/{sermon_id}'>Open Review Dashboard</a></p><p>Summary: {summary[:200]}...</p>",
            )
        )
        logging.info(f"Review email sent for sermon {sermon_id}")
    except Exception as e:
        logging.error(f"Failed to send review email for {sermon_id}: {e}")

if __name__ == "__main__":
    run_ingestion()