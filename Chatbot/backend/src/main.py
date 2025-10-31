from fastapi import FastAPI
from src.routes.chat import router as chat_router
from src.routes import chat

app = FastAPI(title="Groq Chat API")

# Include chat routes
app.include_router(chat.router, prefix="/api/v1/chat")

@app.get("/health")
async def health_check():
    return {"status": "ok"}