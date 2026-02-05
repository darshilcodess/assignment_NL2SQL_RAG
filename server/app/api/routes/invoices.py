from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.ingestion.invoice_to_xml import convert_invoice_to_xml
from app.ingestion.xml_to_sql import parse_xml_and_insert

router = APIRouter()

@router.post("/upload")
async def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
    try:
        content = await file.read()
        
        # 1. Convert to XML
        xml_data = convert_invoice_to_xml(content, file.filename)
        
        if "<Error>" in xml_data:
             raise HTTPException(status_code=400, detail="Could not parse PDF content")
             
        # 2. Insert into SQL
        invoice_id = parse_xml_and_insert(xml_data, db)
        
        return {"status": "success", "invoice_id": invoice_id, "message": "Invoice processed successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
