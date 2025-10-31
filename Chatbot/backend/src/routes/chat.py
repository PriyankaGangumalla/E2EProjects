from fastapi import APIRouter
from pydantic import BaseModel
from src.services import groq_service

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

@router.post("/")
async def chat_endpoint(request: ChatRequest):
    try:
        response = groq_service.generate_response(request.message)
        return {"answer": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))