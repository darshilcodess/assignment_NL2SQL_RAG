from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
import os
from threading import Thread
from app.config import get_settings
from app.ingestion.gst_ingest import process_pdf, delete_doc_embeddings

settings = get_settings()

class GSTHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(".pdf"):
            print(f"New PDF detected: {event.src_path}")
            process_pdf(event.src_path)

    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith(".pdf"):
            print(f"PDF modified: {event.src_path}")
            # Re-ingest (upsert handles updates if IDs are deterministic based on content, 
            # but we used filename+page as ID. If content changes, it's better to delete and re-ingest 
            # or just upsert. If page count changes, upsert might leave old pages. 
            # For robustness: delete first then process)
            delete_doc_embeddings(os.path.basename(event.src_path))
            process_pdf(event.src_path)

    def on_deleted(self, event):
        if not event.is_directory and event.src_path.endswith(".pdf"):
            print(f"PDF deleted: {event.src_path}")
            delete_doc_embeddings(os.path.basename(event.src_path))

def run_watchdog():
    path = settings.GST_DOCS_PATH
    # Ensure directory exists
    os.makedirs(path, exist_ok=True)
    
    # Initial scan
    print(f"Scanning {path} for existing PDFs...")
    for file in os.listdir(path):
        if file.endswith(".pdf"):
            process_pdf(os.path.join(path, file))
            
    event_handler = GSTHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

def start_watchdog():
    # Run in a separate thread so it doesn't block FastAPI
    t = Thread(target=run_watchdog, daemon=True)
    t.start()
