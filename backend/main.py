from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, field_validator
import os

from backend.evaluator import evaluate_prompt
from backend.config import should_use_api

app = FastAPI(
    title="Prompt Engineering Literacy Scale (PELS)",
    version="1.0.0",
    description="Evaluate and improve prompt quality using rule-based or LLM analysis.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


class EvaluateRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Prompt cannot be empty.")
        if len(v.strip()) < 3:
            raise ValueError("Prompt is too short to evaluate.")
        if len(v) > 10000:
            raise ValueError("Prompt exceeds maximum length of 10,000 characters.")
        return v.strip()


@app.get("/")
async def serve_frontend():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "PELS API is running. Visit /docs for API reference."}


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "mode": "API" if should_use_api() else "FALLBACK",
        "version": "1.0.0",
    }


@app.post("/api/evaluate")
async def evaluate(request: EvaluateRequest):
    try:
        result = await evaluate_prompt(request.prompt)
        return result
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")
