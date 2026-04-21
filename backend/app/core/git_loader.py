"""
GitHub 仓库加载器：URL 校验、大小预检、浅克隆、临时目录管理。
"""
import re
import tempfile
import shutil
import asyncio
from pathlib import Path

import httpx
from git import Repo

_GITHUB_PATTERN = re.compile(
    r"^https?://github\.com/(?P<owner>[a-zA-Z0-9\-_.]+)/(?P<repo>[a-zA-Z0-9\-_.]+?)(?:\.git)?/?$"
)

CLONE_TIMEOUT = 30


def validate_github_url(url: str) -> tuple:
    """校验 GitHub URL，返回 (owner, repo_name)。"""
    m = _GITHUB_PATTERN.match(url.strip())
    if not m:
        raise ValueError(
            f"无效的 GitHub URL: {url}。仅支持 https://github.com/owner/repo 格式"
        )
    return m.group("owner"), m.group("repo")


async def check_repo_size(owner: str, repo: str) -> int:
    """通过 GitHub API 获取仓库大小(KB)。不需要 token 即可访问公开仓库。"""
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}",
            headers={"Accept": "application/vnd.github.v3+json"},
        )
        if resp.status_code == 404:
            raise ValueError(f"仓库 {owner}/{repo} 不存在或为私有仓库")
        if resp.status_code == 403:
            return 0
        resp.raise_for_status()
        return resp.json().get("size", 0)


async def clone_repo(url: str) -> tuple:
    """
    浅克隆仓库到临时目录。返回 (repo_path, commit_sha)。
    调用方负责在分析完成后删除临时目录。
    """
    tmp_dir = tempfile.mkdtemp(prefix="reporesume_")
    repo_path = Path(tmp_dir) / "repo"

    loop = asyncio.get_event_loop()
    try:
        repo = await asyncio.wait_for(
            loop.run_in_executor(
                None,
                lambda: Repo.clone_from(
                    url,
                    str(repo_path),
                    depth=1,
                    single_branch=True,
                ),
            ),
            timeout=CLONE_TIMEOUT,
        )
    except asyncio.TimeoutError:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise ValueError(f"克隆超时 ({CLONE_TIMEOUT}s)，仓库可能太大或网络问题")
    except Exception as e:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise ValueError(f"克隆失败: {e}")

    commit_sha = repo.head.commit.hexsha
    return str(repo_path), commit_sha


def cleanup_repo(repo_path: str):
    """分析完成后清理临时目录。"""
    parent = Path(repo_path).parent
    if parent.name.startswith("reporesume_"):
        shutil.rmtree(str(parent), ignore_errors=True)
    else:
        shutil.rmtree(repo_path, ignore_errors=True)
