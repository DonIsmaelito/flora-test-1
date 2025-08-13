import os
from typing import Dict
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from .schemas import ChatRequest, ChatResponse
from .llm import generate_reply

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

app = FastAPI(title="Antibiotic Stewardship Assistant", version=APP_VERSION)

# Serve static UI
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
def root():
    return FileResponse(os.path.join(static_dir, "index.html"))

@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}

@app.get("/version")
def version() -> Dict[str, str]:
    return {"version": APP_VERSION}

@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages required")
    reply = generate_reply(req.messages)
    return ChatResponse(response=reply)


