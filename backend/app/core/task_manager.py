"""
内存中的任务存储 + 任务生命周期管理。
生产环境可替换为 Redis / DB。
"""

task_store: dict = {}


def create_task_entry(task_id, repo_url, llm_config):
    task_store[task_id] = {
        "task_id": task_id,
        "repo_url": repo_url,
        "status": "pending",
        "llm_config": llm_config.model_dump() if hasattr(llm_config, "model_dump") else dict(llm_config),
        "analysis": None,
        "phase1_result": None,
        "answers": None,
        "resume_md": None,
        "error": None,
    }
    return task_store[task_id]
