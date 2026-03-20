import os
from supabase import create_client, Client
from typing import Optional

class SupabaseIntegration:
    def __init__(self):
        self.url = os.environ["NEXT_PUBLIC_SUPABASE_URL"]
        self.key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
        self.client: Client = create_client(self.url, self.key)

    def get_sermon_by_video_id(self, video_id: str) -> Optional[dict]:
        result = self.client.table("sermons").select("*").eq("youtube_video_id", video_id).execute()
        return result.data[0] if result.data else None

    def create_sermon(self, data: dict) -> dict:
        result = self.client.table("sermons").insert(data).execute()
        return result.data[0]

    def update_sermon(self, sermon_id: str, data: dict) -> dict:
        result = self.client.table("sermons").update(data).eq("id", sermon_id).execute()
        return result.data[0]

    def get_sermon(self, sermon_id: str) -> Optional[dict]:
        result = self.client.table("sermons").select("*").eq("id", sermon_id).execute()
        return result.data[0] if result.data else None

    def get_sermons_by_status(self, status: str) -> list[dict]:
        result = self.client.table("sermons").select("*").eq("status", status).execute()
        return result.data

    def get_sermons_for_compilation(self, year: int, quarter: int | None, status: str = "approved") -> list[dict]:
        """Get all approved sermons for a given year/quarter."""
        start_date = f"{year}-01-01" if not quarter else f"{year}-{(quarter-1)*3+1:02d}-01"
        if quarter:
            end_month = quarter * 3
            end_date = f"{year}-{end_month:02d}-01" if end_month <= 12 else f"{year+1}-01-01"
        else:
            end_date = f"{year+1}-01-01"
        result = self.client.table("sermons").select("*").eq("status", status).gte("upload_date", start_date).lt("upload_date", end_date).order("upload_date").execute()
        return result.data

    def get_compilation(self, compilation_id: str) -> Optional[dict]:
        result = self.client.table("compilations").select("*").eq("id", compilation_id).execute()
        return result.data[0] if result.data else None

    def get_compilation_sermons(self, compilation_id: str) -> list[dict]:
        result = self.client.table("compilation_sermons").select("order_index, sermons(*)").eq("compilation_id", compilation_id).order("order_index").execute()
        return [r["sermons"] for r in result.data]

    def create_compilation(self, data: dict) -> dict:
        result = self.client.table("compilations").insert(data).execute()
        return result.data[0]

    def update_compilation(self, compilation_id: str, data: dict) -> dict:
        result = self.client.table("compilations").update(data).eq("id", compilation_id).execute()
        return result.data[0]

    def add_sermons_to_compilation(self, compilation_id: str, sermon_ids: list[str]):
        """Add sermons to a compilation with auto-incrementing order_index."""
        existing = self.client.table("compilation_sermons").select("order_index").eq("compilation_id", compilation_id).order("order_index", desc=True).limit(1).execute()
        start_index = existing.data[0]["order_index"] + 1 if existing.data else 0
        rows = [{"compilation_id": compilation_id, "sermon_id": sid, "order_index": start_index + i} for i, sid in enumerate(sermon_ids)]
        self.client.table("compilation_sermons").insert(rows).execute()

    def upload_pdf(self, local_path: str, remote_path: str) -> str:
        """Upload a PDF file to Supabase Storage."""
        with open(local_path, "rb") as f:
            self.client.storage.from_("archive").upload(remote_path, f.read(), {"content-type": "application/pdf"})
        return self.client.storage.from_("archive").create_signed_url(remote_path, 60 * 60 * 24 * 30)["signedURL"]