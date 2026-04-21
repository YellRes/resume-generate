from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    CLONING = "cloning"
    ANALYZING = "analyzing"
    LLM_PHASE1 = "llm_phase1"
    WAITING_USER = "waiting_user"
    LLM_PHASE2 = "llm_phase2"
    DONE = "done"
    ERROR = "error"


class CreateTaskRequest(BaseModel):
    repo_url: str = Field(..., description="GitHub 仓库 URL")


class LLMConfig(BaseModel):
    provider: str = Field(default="openai", description="LLM provider: openai / claude / deepseek / byok")
    api_key: str = Field(default="", description="API Key")
    base_url: Optional[str] = Field(default=None, description="自定义 base URL (BYOK)")
    model: Optional[str] = Field(default=None, description="模型名称")


class AnswerRequest(BaseModel):
    answers: dict = Field(..., description="用户对反问的回答 {question_id: answer_text}")
    llm_config: LLMConfig = Field(default_factory=LLMConfig)


class TaskResponse(BaseModel):
    task_id: str
    status: TaskStatus
    repo_url: str


class AnalysisQuestion(BaseModel):
    id: str
    question: str
    why: str


class Phase1Result(BaseModel):
    summary: str
    tech_highlights: list[str]
    questions: list[AnalysisQuestion]
