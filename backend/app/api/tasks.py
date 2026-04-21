from fastapi import APIRouter, Header
from typing import Optional
import uuid

from app.models.schemas import (
    CreateTaskRequest, TaskResponse, TaskStatus, LLMConfig,
)
from app.core.task_manager import task_store, create_task_entry

router = APIRouter()


@router.post("/tasks", response_model=TaskResponse)
async def create_task(
    req: CreateTaskRequest,
    x_llm_provider: Optional[str] = Header(default="openai"),
    x_llm_api_key: Optional[str] = Header(default=""),
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
):
    task_id = str(uuid.uuid4())
    llm_config = LLMConfig(
        provider=x_llm_provider or "openai",
        api_key=x_llm_api_key or "",
        base_url=x_llm_base_url,
        model=x_llm_model,
    )
    create_task_entry(task_id, req.repo_url, llm_config)
    return TaskResponse(
        task_id=task_id,
        status=TaskStatus.PENDING,
        repo_url=req.repo_url,
    )
