from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import tasks, stream, questions

app = FastAPI(title="RepoResume", description="GitHub 仓库分析 -> 简历项目描述生成器")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router, prefix="/api")
app.include_router(stream.router, prefix="/api")
app.include_router(questions.router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok"}
