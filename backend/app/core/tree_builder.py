"""
目录树构建器：支持 .gitignore 过滤、深度限制、跳过常见无用目录。
"""
import os
from pathlib import Path
from fnmatch import fnmatch

ALWAYS_SKIP = {
    "node_modules", ".git", "__pycache__", ".next", "dist", "build",
    ".cache", ".vscode", ".idea", "vendor", "venv", ".env",
    "coverage", ".nyc_output", ".turbo", ".vercel",
}

DEFAULT_MAX_DEPTH = 4


def _load_gitignore(repo_path: str) -> list:
    """解析 .gitignore 中的 glob 模式。"""
    gitignore = Path(repo_path) / ".gitignore"
    if not gitignore.exists():
        return []
    patterns = []
    for line in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append(line.rstrip("/"))
    return patterns


def _should_skip(name: str, rel_path: str, gitignore_patterns: list) -> bool:
    if name in ALWAYS_SKIP:
        return True
    if name.startswith(".") and name not in (".github",):
        return True
    for pattern in gitignore_patterns:
        if fnmatch(name, pattern) or fnmatch(rel_path, pattern):
            return True
    return False


def build_tree(repo_path: str, max_depth: int = DEFAULT_MAX_DEPTH) -> dict:
    """
    构建目录树，返回结构:
    {
        "name": "repo",
        "type": "dir",
        "children": [...],
        "file_count": 123,
        "dir_count": 45,
    }
    """
    gitignore_patterns = _load_gitignore(repo_path)
    root = Path(repo_path)
    stats = {"file_count": 0, "dir_count": 0}

    def _walk(path: Path, depth: int) -> list:
        if depth > max_depth:
            return [{"name": "...", "type": "truncated"}]
        items = []
        try:
            entries = sorted(path.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
        except PermissionError:
            return items

        for entry in entries:
            rel = entry.relative_to(root).as_posix()
            if _should_skip(entry.name, rel, gitignore_patterns):
                continue
            if entry.is_dir():
                stats["dir_count"] += 1
                children = _walk(entry, depth + 1)
                items.append({"name": entry.name, "type": "dir", "children": children})
            else:
                stats["file_count"] += 1
                items.append({"name": entry.name, "type": "file", "size": entry.stat().st_size})
        return items

    children = _walk(root, 1)
    return {
        "name": root.name,
        "type": "dir",
        "children": children,
        "file_count": stats["file_count"],
        "dir_count": stats["dir_count"],
    }


def tree_to_text(tree: dict, indent: int = 0) -> str:
    """将树结构转为文本格式，供 LLM 阅读。"""
    lines = []
    prefix = "  " * indent
    node_type = tree.get("type", "file")

    if node_type == "dir":
        lines.append(f"{prefix}{tree['name']}/")
        for child in tree.get("children", []):
            lines.append(tree_to_text(child, indent + 1))
    elif node_type == "truncated":
        lines.append(f"{prefix}... (depth limit)")
    else:
        lines.append(f"{prefix}{tree['name']}")

    return "\n".join(lines)
