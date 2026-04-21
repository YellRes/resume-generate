from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.models.schemas import AnswerRequest
from app.core.task_manager import task_store

router = APIRouter()


@router.post("/tasks/{task_id}/answer")
async def submit_answers(task_id: str, req: AnswerRequest):
    task = task_store.get(task_id)
    if not task:
        return JSONResponse(status_code=404, content={"error": "Task not found"})
    task["answers"] = req.answers
    task["llm_config_phase2"] = req.llm_config
    task["status"] = "llm_phase2"
    return {"status": "ok", "task_id": task_id}
