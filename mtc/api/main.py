from fastapi import FastAPI
from celery.result import AsyncResult
from pydantic import BaseModel
from typing import Optional

from tasks.celery_app import app as celery_app
from tasks.celery_tasks import research as research_task


app = FastAPI(title="HR Two CrewAI API", version="1.0.0")


class ResearchInput(BaseModel):
    topic: str


class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[dict | str] = None
    error: Optional[str] = None


@app.get("/")
def root():
    return {"message": "HR Two CrewAI API is running", "version": "two-crewai-v1"}


@app.get("/health")
def health():
    return {"fastapi": "ok"}


@app.post("/research/")
def run_research(payload: ResearchInput):
    task = research_task.delay(payload.topic)
    return {"task_id": task.id, "status": "queued", "message": "Research task berhasil masuk antrean Celery."}


@app.get("/status/{task_id}", response_model=TaskStatus)
def get_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    response = {"task_id": task_id, "status": task_result.state, "result": None, "error": None}

    if task_result.state == "SUCCESS":
        response["result"] = task_result.result
    elif task_result.state == "FAILURE":
        response["error"] = str(task_result.info)

    return response
