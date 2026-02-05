from fastapi import APIRouter
from app.ingestion.gst_watchdog import process_pdf
import os
from app.config import get_settings

router = APIRouter()
settings = get_settings()

@router.post("/ingest")
async def manual_ingest(filename: str):
    """
    Manually trigger ingestion for a file in the gst_docs directory.
    """
    file_path = os.path.join(settings.GST_DOCS_PATH, filename)
    if not os.path.exists(file_path):
        return {"status": "error", "message": "File not found"}
        
    process_pdf(file_path)
    return {"status": "success", "message": f"Triggered ingestion for {filename}"}
