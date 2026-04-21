"""
SQLite 缓存层：按 commit_sha 缓存静态分析结果和 LLM 阶段1 结果。
"""
import sqlite3
import json
import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "cache.db"


def _ensure_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis_cache (
            commit_sha TEXT PRIMARY KEY,
            repo_url TEXT NOT NULL,
            tree_json TEXT,
            deps_json TEXT,
            key_files_json TEXT,
            llm_summary TEXT,
            phase1_result_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def get_cache(commit_sha: str) -> dict | None:
    """
    根据 commit_sha 查找缓存。
    返回 {"analysis": {...}, "phase1_result": {...}} 或 None。
    """
    _ensure_db()
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM analysis_cache WHERE commit_sha = ?",
        (commit_sha,),
    ).fetchone()
    conn.close()

    if not row:
        return None

    analysis = {
        "tree": json.loads(row["tree_json"]) if row["tree_json"] else {},
        "tree_text": "",
        "dependencies": json.loads(row["deps_json"]) if row["deps_json"] else {},
        "key_files": json.loads(row["key_files_json"]) if row["key_files_json"] else {},
    }

    from app.core.tree_builder import tree_to_text
    if analysis["tree"]:
        analysis["tree_text"] = tree_to_text(analysis["tree"])

    phase1_result = None
    if row["phase1_result_json"]:
        phase1_result = json.loads(row["phase1_result_json"])

    return {
        "analysis": analysis,
        "phase1_result": phase1_result,
    }


def set_cache(commit_sha: str, repo_url: str, analysis: dict, phase1_result: dict = None):
    """保存分析结果到缓存。"""
    _ensure_db()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        """INSERT OR REPLACE INTO analysis_cache
           (commit_sha, repo_url, tree_json, deps_json, key_files_json, phase1_result_json)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            commit_sha,
            repo_url,
            json.dumps(analysis.get("tree", {}), ensure_ascii=False),
            json.dumps(analysis.get("dependencies", {}), ensure_ascii=False),
            json.dumps(analysis.get("key_files", {}), ensure_ascii=False),
            json.dumps(phase1_result, ensure_ascii=False) if phase1_result else None,
        ),
    )
    conn.commit()
    conn.close()
