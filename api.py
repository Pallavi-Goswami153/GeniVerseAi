from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from io import BytesIO

from core import MultiTaskGenerativeAISystem, validate_environment

# Initialize the AI backend lazily or at startup
ai_system: MultiTaskGenerativeAISystem | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup on startup
    try:
        validate_environment()
    except EnvironmentError as e:
        print(f"Warning: {e}")
        # Not raising here so the server still starts and we can see errors in the UI if needed
        # But in production we'd want to fail fast.
        
    global ai_system
    ai_system = MultiTaskGenerativeAISystem(
        model_name=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.3")),
    )
    yield
    # Cleanup on shutdown
    ai_system = None

app = FastAPI(title="GeniVerse AI API", lifespan=lifespan)

# Allow CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to frontend URL e.g. ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BaseGenRequest(BaseModel):
    model_name: str | None = None
    temperature: float | None = None

class TextRequest(BaseGenRequest):
    text: str

class QARequest(BaseGenRequest):
    context: str
    question: str

class TopicRequest(BaseGenRequest):
    topic: str

def apply_config(req: BaseGenRequest):
    if ai_system and req.model_name and req.temperature is not None:
        ai_system.update_config(req.model_name, req.temperature)

@app.post("/api/summarize")
def summarize(request: TextRequest):
    if not ai_system: raise HTTPException(status_code=500, detail="AI System not initialized")
    apply_config(request)
    try: return {"result": ai_system.summarize_text(request.text)}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/qa")
def answer_question(request: QARequest):
    if not ai_system: raise HTTPException(status_code=500, detail="AI System not initialized")
    apply_config(request)
    try: return {"result": ai_system.answer_question(request.context, request.question)}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/quiz")
def generate_quiz(request: TextRequest):
    if not ai_system: raise HTTPException(status_code=500, detail="AI System not initialized")
    apply_config(request)
    try: return {"result": ai_system.generate_quiz(request.text)}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/study-plan")
def create_study_plan(request: TopicRequest):
    if not ai_system: raise HTTPException(status_code=500, detail="AI System not initialized")
    apply_config(request)
    try: return {"result": ai_system.create_study_plan(request.topic)}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        content = await file.read()
        file_name = file.filename.lower() if file.filename else ""
        text = ""
        if file_name.endswith(".pdf"):
            reader = PdfReader(BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        else:
            text = content.decode("utf-8", errors="ignore").strip()
        return {"filename": file_name, "text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing file: {str(e)}")

@app.post("/api/clear-memory")
def clear_memory():
    if not ai_system:
        raise HTTPException(status_code=500, detail="AI System not initialized")
    ai_system.clear_memory()
    return {"message": "Memory cleared completely"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
