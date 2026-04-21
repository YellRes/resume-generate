from fastapi import APIRouter, Header
from sse_starlette.sse import EventSourceResponse
from typing import Optional
import asyncio
import json

from app.core.task_manager import task_store
from app.core.pipeline import run_phase1, run_phase2
from app.models.schemas import LLMConfig

router = APIRouter()


async def _phase1_event_generator(task_id: str, llm_config: LLMConfig):
    task = task_store.get(task_id)
    if not task:
        yield {"event": "error", "data": json.dumps({"message": "Task not found"})}
        return

    try:
        async for event in run_phase1(task_id, llm_config):
            yield {"event": event["type"], "data": json.dumps(event["data"], ensure_ascii=False)}
    except Exception as e:
        task["status"] = "error"
        task["error"] = str(e)
        yield {"event": "error", "data": json.dumps({"message": str(e)})}


async def _phase2_event_generator(task_id: str):
    task = task_store.get(task_id)
    if not task:
        yield {"event": "error", "data": json.dumps({"message": "Task not found"})}
        return

    llm_config = task.get("llm_config_phase2") or task.get("llm_config")
    if isinstance(llm_config, dict):
        llm_config = LLMConfig(**llm_config)

    try:
        async for event in run_phase2(task_id, llm_config):
            yield {"event": event["type"], "data": json.dumps(event["data"], ensure_ascii=False)}
    except Exception as e:
        task["status"] = "error"
        task["error"] = str(e)
        yield {"event": "error", "data": json.dumps({"message": str(e)})}


@router.get("/tasks/{task_id}/stream")
async def stream_task(
    task_id: str,
    phase: str = "1",
    x_llm_provider: Optional[str] = Header(default="openai"),
    x_llm_api_key: Optional[str] = Header(default=""),
    x_llm_base_url: Optional[str] = Header(default=None),
    x_llm_model: Optional[str] = Header(default=None),
):
    if phase == "2":
        return EventSourceResponse(_phase2_event_generator(task_id))

    llm_config = LLMConfig(
        provider=x_llm_provider or "openai",
        api_key=x_llm_api_key or "",
        base_url=x_llm_base_url,
        model=x_llm_model,
    )
    return EventSourceResponse(_phase1_event_generator(task_id, llm_config))
