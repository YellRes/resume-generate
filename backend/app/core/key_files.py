"""
关键文件提取器：识别入口文件、配置文件、README，提取内容供 LLM 分析。
"""
from pathlib import Path
from pygments.lexers import get_lexer_for_filename
from pygments.util import ClassNotFound

MAX_LINES_PER_FILE = 80
MAX_TOTAL_CHARS = 50000

ENTRY_PATTERNS = [
    "main.*", "index.*", "app.*", "server.*", "manage.py",
    "src/main.*", "src/index.*", "src/app.*", "src/App.*",
    "cmd/main.go", "lib/main.dart",
]

CONFIG_PATTERNS = [
    "package.json", "tsconfig.json", "jsconfig.json",
    "vite.config.*", "next.config.*", "webpack.config.*",
    "docker-compose.*", "Dockerfile", ".env.example",
    "Makefile", "Cargo.toml", "pyproject.toml", "setup.py", "setup.cfg",
]

README_PATTERNS = ["README.md", "README.rst", "README.txt", "README"]


def _detect_language(filepath: Path) -> str:
    try:
        lexer = get_lexer_for_filename(filepath.name)
        return lexer.name
    except ClassNotFound:
        return "unknown"


def _read_file_head(filepath: Path, max_lines: int = MAX_LINES_PER_FILE) -> str:
    try:
        text = filepath.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        if len(lines) > max_lines:
            return "\n".join(lines[:max_lines]) + f"\n... (truncated, {len(lines)} lines total)"
        return text
    except Exception:
        return ""


def _match_patterns(name: str, patterns: list) -> bool:
    from fnmatch import fnmatch
    return any(fnmatch(name, p) for p in patterns)


def extract_key_files(repo_path: str) -> dict:
    """
    提取关键文件内容。返回:
    {
        "readme": {"path": "...", "content": "..."},
        "entry_files": [{"path": "...", "language": "...", "content": "..."}],
        "config_files": [{"path": "...", "content": "..."}],
    }
    """
    root = Path(repo_path)
    result = {
        "readme": None,
        "entry_files": [],
        "config_files": [],
    }
    total_chars = 0

    for pattern_list in [README_PATTERNS]:
        for f in root.rglob("*"):
            if f.is_file() and _match_patterns(f.name, pattern_list) and not result["readme"]:
                content = _read_file_head(f, max_lines=200)
                result["readme"] = {
                    "path": f.relative_to(root).as_posix(),
                    "content": content,
                }
                total_chars += len(content)
                break

    for f in sorted(root.rglob("*"), key=lambda p: len(p.parts)):
        if total_chars > MAX_TOTAL_CHARS:
            break
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix()
        if any(skip in rel for skip in ["node_modules", ".git", "__pycache__", "dist", "build"]):
            continue

        if _match_patterns(rel, CONFIG_PATTERNS) or _match_patterns(f.name, CONFIG_PATTERNS):
            content = _read_file_head(f)
            result["config_files"].append({"path": rel, "content": content})
            total_chars += len(content)
        elif _match_patterns(rel, ENTRY_PATTERNS) or _match_patterns(f.name, ENTRY_PATTERNS):
            content = _read_file_head(f)
            lang = _detect_language(f)
            result["entry_files"].append({"path": rel, "language": lang, "content": content})
            total_chars += len(content)

    return result
