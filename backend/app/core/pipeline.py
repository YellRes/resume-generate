"""
Pipeline: 编排 Phase1 (克隆 -> 分析 -> LLM) 和 Phase2 (LLM 生成简历)。
每个 phase 是异步生成器，yield SSE 事件。
"""
import json
from app.core.task_manager import task_store
from app.core.git_loader import clone_repo, validate_github_url, check_repo_size
from app.core.analyzer import run_static_analysis
from app.cache.sqlite_cache import get_cache, set_cache
from app.llm.factory import create_provider
from app.prompts.analyze import build_phase1_prompt
from app.prompts.resume import build_phase2_prompt


async def run_phase1(task_id, llm_config):
    task = task_store[task_id]

    yield {"type": "phase", "data": {"phase": "validating", "message": "校验 GitHub URL..."}}
    task["status"] = "cloning"
    owner, repo_name = validate_github_url(task["repo_url"])

    yield {"type": "phase", "data": {"phase": "checking_size", "message": "检查仓库大小..."}}
    size_kb = await check_repo_size(owner, repo_name)
    if size_kb > 100 * 1024:
        raise ValueError(f"仓库太大 ({size_kb // 1024} MB)，超过 100MB 限制")

    yield {"type": "phase", "data": {"phase": "cloning", "message": f"克隆 {owner}/{repo_name}..."}}
    repo_path, commit_sha = await clone_repo(task["repo_url"])

    cached = get_cache(commit_sha)
    if cached:
        yield {"type": "phase", "data": {"phase": "cache_hit", "message": "命中缓存，跳过静态分析"}}
        analysis = cached["analysis"]
        task["analysis"] = analysis
        if cached.get("phase1_result"):
            task["phase1_result"] = cached["phase1_result"]
            task["status"] = "waiting_user"
            yield {"type": "phase1_result", "data": cached["phase1_result"]}
            yield {"type": "done", "data": {"phase": "1"}}
            return
    else:
        yield {"type": "phase", "data": {"phase": "analyzing", "message": "静态分析代码结构..."}}
        task["status"] = "analyzing"
        analysis = run_static_analysis(repo_path)
        task["analysis"] = analysis

    yield {"type": "phase", "data": {"phase": "llm_phase1", "message": "AI 正在分析架构亮点..."}}
    task["status"] = "llm_phase1"

    provider = create_provider(llm_config)
    prompt = build_phase1_prompt(analysis)

    full_response = ""
    async for chunk in provider.stream_chat([
        {"role": "system", "content": "你是一个资深软件工程师，擅长分析项目架构并提炼简历亮点。请严格按照要求的 JSON 格式输出。"},
        {"role": "user", "content": prompt},
    ]):
        full_response += chunk
        yield {"type": "token", "data": {"token": chunk}}

    try:
        cleaned = full_response.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
        phase1_result = json.loads(cleaned)
    except json.JSONDecodeError:
        phase1_result = {
            "summary": full_response,
            "tech_highlights": [],
            "questions": [
                {"id": "q1", "question": "这个项目的日活/月活用户量？", "why": "量化数据让简历更有说服力"},
                {"id": "q2", "question": "你在团队中负责哪些模块？", "why": "需要明确个人贡献边界"},
                {"id": "q3", "question": "项目解决了什么核心业务问题？", "why": "体现商业价值"},
            ],
        }

    task["phase1_result"] = phase1_result
    task["status"] = "waiting_user"

    set_cache(commit_sha, task["repo_url"], analysis, phase1_result)

    yield {"type": "phase1_result", "data": phase1_result}
    yield {"type": "done", "data": {"phase": "1"}}


async def run_phase2(task_id, llm_config):
    task = task_store[task_id]
    task["status"] = "llm_phase2"

    yield {"type": "phase", "data": {"phase": "llm_phase2", "message": "正在用 STAR 法则生成简历描述..."}}

    provider = create_provider(llm_config)
    prompt = build_phase2_prompt(
        analysis=task["analysis"],
        phase1_result=task["phase1_result"],
        answers=task["answers"],
    )

    resume_md = ""
    async for chunk in provider.stream_chat([
        {"role": "system", "content": "你是一个资深技术招聘专家，擅长用 STAR 法则撰写简历项目描述。输出高质量的 Markdown 格式简历内容。"},
        {"role": "user", "content": prompt},
    ]):
        resume_md += chunk
        yield {"type": "token", "data": {"token": chunk}}

    task["resume_md"] = resume_md
    task["status"] = "done"
    yield {"type": "done", "data": {"phase": "2", "resume_md": resume_md}}
