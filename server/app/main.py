from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import chat, invoices, gst_docs
from app.utils.logging import setup_logging
from app.ingestion.gst_watchdog import start_watchdog
import asyncio

setup_logging()

app = FastAPI(title="GST RAG & Invoice NL2SQL System")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(invoices.router, prefix="/invoices", tags=["Invoices"])
app.include_router(gst_docs.router, prefix="/gst", tags=["GST Documents"])

from app.db.session import engine, Base
from app.db import models

@app.on_event("startup")
async def startup_event():
    # Create DB Tables
    Base.metadata.create_all(bind=engine)
    print("System Startup: Database tables created.")
    
    # Start the watchdog in a background thread or proper async task
    start_watchdog()
    print("System Startup: Watchdog initiated.")

@app.get("/health")
def health_check():
    return {"status": "ok"}
