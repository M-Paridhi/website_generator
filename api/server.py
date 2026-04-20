"""
AutoMETHic-Web — FastAPI Backend
----------------------------------
Exposes the pipeline as HTTP endpoints so any frontend or tool can call it.

Endpoints:
  POST /generate          — Start a generation job (async)
  GET  /status/{job_id}   — Poll job status
  GET  /result/{job_id}   — Get final result
  GET  /health            — Health check
"""

import asyncio
import os
import sys
from uuid import uuid4
from typing import Optional
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipeline import run_pipeline


app = FastAPI(
    title="AutoMETHic-Web API",
    description="Multi-agent web app generator — natural language → live URL",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store (use Redis in production)
jobs: dict = {}


# ─── Request / Response Models ────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    prompt: str

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Build a landing page for a SaaS fitness tracker called FitPulse with hero, features, pricing, and footer."
            }
        }


class JobStatus(BaseModel):
    job_id: str
    status: str                   # "pending" | "running" | "done" | "failed"
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None


class GenerateResult(BaseModel):
    job_id: str
    status: str
    app_name: Optional[str] = None
    repo_url: Optional[str] = None
    live_url: Optional[str] = None
    deploy_status: Optional[str] = None
    debug_report: Optional[str] = None
    files: Optional[dict] = None
    errors: Optional[list] = None
    generation_time_ms: Optional[int] = None


# ─── Background Worker ────────────────────────────────────────────────────────

def run_job(job_id: str, prompt: str):
    """Runs the pipeline synchronously in a background thread."""
    jobs[job_id]["status"] = "running"
    try:
        result = run_pipeline(prompt)
        jobs[job_id].update({
            "status": "done",
            "result": result,
            "completed_at": datetime.utcnow().isoformat(),
        })
    except Exception as e:
        jobs[job_id].update({
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.utcnow().isoformat(),
        })


# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "AutoMETHic-Web API"}


@app.post("/generate", response_model=JobStatus, status_code=202)
async def generate(req: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Start a new web app generation job.
    Returns a job_id to poll for status/result.
    """
    if not req.prompt or len(req.prompt.strip()) < 10:
        raise HTTPException(status_code=400, detail="Prompt must be at least 10 characters.")

    job_id = uuid4().hex
    jobs[job_id] = {
        "job_id": job_id,
        "prompt": req.prompt,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
        "completed_at": None,
        "result": None,
        "error": None,
    }

    # Run pipeline in background thread (FastAPI background tasks are async-safe)
    background_tasks.add_task(run_job, job_id, req.prompt)

    return JobStatus(
        job_id=job_id,
        status="pending",
        created_at=jobs[job_id]["created_at"],
    )


@app.get("/status/{job_id}", response_model=JobStatus)
def get_status(job_id: str):
    """Poll the status of a generation job."""
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")

    return JobStatus(
        job_id=job_id,
        status=job["status"],
        created_at=job["created_at"],
        completed_at=job.get("completed_at"),
        error=job.get("error"),
    )


@app.get("/result/{job_id}", response_model=GenerateResult)
def get_result(job_id: str):
    """
    Get the full result of a completed generation job.
    Returns 202 if still running, 200 when done.
    """
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found.")

    if job["status"] in ("pending", "running"):
        return GenerateResult(job_id=job_id, status=job["status"])

    if job["status"] == "failed":
        return GenerateResult(job_id=job_id, status="failed", errors=[job.get("error", "Unknown")])

    result = job.get("result", {})
    return GenerateResult(
        job_id=job_id,
        status="done",
        app_name=result.get("app_name"),
        repo_url=result.get("repo_url"),
        live_url=result.get("live_url"),
        deploy_status=result.get("deploy_status"),
        debug_report=result.get("debug_report"),
        files=result.get("files_fixed") or result.get("files"),
        errors=result.get("errors", []),
        generation_time_ms=result.get("generation_time_ms"),
    )


@app.get("/jobs")
def list_jobs():
    """List all jobs (dev/debug only — remove in production)."""
    return [
        {"job_id": jid, "status": j["status"], "created_at": j["created_at"]}
        for jid, j in jobs.items()
    ]