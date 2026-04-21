"""
静态分析编排：组合 tree_builder + dep_parser + key_files 产出完整分析结果。
"""
from app.core.tree_builder import build_tree, tree_to_text
from app.core.dep_parser import parse_dependencies
from app.core.key_files import extract_key_files


def run_static_analysis(repo_path: str) -> dict:
    """
    运行完整的静态分析，返回:
    {
        "tree": {...},
        "tree_text": "...",
        "dependencies": {...},
        "key_files": {...},
    }
    """
    tree = build_tree(repo_path)
    tree_text = tree_to_text(tree)
    deps = parse_dependencies(repo_path)
    key_files = extract_key_files(repo_path)

    return {
        "tree": tree,
        "tree_text": tree_text,
        "dependencies": deps,
        "key_files": key_files,
    }
