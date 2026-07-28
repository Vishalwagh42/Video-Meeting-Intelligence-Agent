import os
import shutil
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from main import run_pipeline
from core.rag_engine import ask_question, load_rag_chain

load_dotenv()

app = FastAPI(title="AI Video Assistant API")

# Allow calls from frontend during development
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global reference to active RAG chain
active_rag_chain = None


class ProcessRequest(BaseModel):
    source: str
    language: str = "english"


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/process")
def process_video(request: ProcessRequest) -> dict:
    global active_rag_chain
    try:
        result = run_pipeline(request.source, request.language)
        active_rag_chain = result.get("rag_chain")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    safe_result = {k: v for k, v in result.items() if k != "rag_chain"}
    safe_result["rag_available"] = True
    return safe_result


@app.post("/upload")
async def upload_and_process(
    file: UploadFile = File(...),
    language: str = Form("english")
) -> dict:
    global active_rag_chain
    uploads_dir = Path("downloads") / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = uploads_dir / file.filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        result = run_pipeline(str(file_path), language)
        active_rag_chain = result.get("rag_chain")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    safe_result = {k: v for k, v in result.items() if k != "rag_chain"}
    safe_result["rag_available"] = True
    return safe_result


@app.post("/chat")
def chat_with_transcript(request: ChatRequest) -> dict:
    global active_rag_chain
    chain = active_rag_chain or load_rag_chain()
    if not chain:
        raise HTTPException(
            status_code=400,
            detail="No processed transcript available. Please process a video or audio file first."
        )
    
    try:
        answer = ask_question(chain, request.question)
        return {"answer": answer}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("api:app", host="0.0.0.0", port=port)
