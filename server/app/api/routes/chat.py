from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.orchestration_service import orchestrate_query

router = APIRouter()

class ChatRequest(BaseModel):
    query: str

@router.post("/")
async def chat_endpoint(request: ChatRequest):
    try:
        response = orchestrate_query(request.query)
        return {"response": response}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
