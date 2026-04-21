"""
依赖文件解析器：从常见依赖管理文件中提取技术栈信息。
"""
import json
from pathlib import Path

DEP_FILES = {
    "package.json": "_parse_package_json",
    "requirements.txt": "_parse_requirements_txt",
    "Pipfile": "_parse_pipfile",
    "go.mod": "_parse_go_mod",
    "Cargo.toml": "_parse_cargo_toml",
    "pom.xml": "_parse_pom_xml",
    "build.gradle": "_parse_gradle",
    "Gemfile": "_parse_gemfile",
    "composer.json": "_parse_composer_json",
    "pubspec.yaml": "_parse_pubspec",
}


def parse_dependencies(repo_path: str) -> dict:
    """
    扫描仓库根目录及一级子目录的依赖文件。
    返回 {"files_found": [...], "dependencies": {...}, "dev_dependencies": {...}, "tech_summary": "..."}
    """
    root = Path(repo_path)
    all_deps = {}
    all_dev_deps = {}
    files_found = []

    search_dirs = [root] + [d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")]

    for search_dir in search_dirs:
        for filename, parser_name in DEP_FILES.items():
            filepath = search_dir / filename
            if filepath.exists():
                rel = filepath.relative_to(root).as_posix()
                files_found.append(rel)
                try:
                    parser = globals()[parser_name]
                    deps, dev_deps = parser(filepath)
                    all_deps.update(deps)
                    all_dev_deps.update(dev_deps)
                except Exception:
                    pass

    tech_summary = _generate_tech_summary(all_deps, all_dev_deps, files_found)

    return {
        "files_found": files_found,
        "dependencies": all_deps,
        "dev_dependencies": all_dev_deps,
        "tech_summary": tech_summary,
    }


def _parse_package_json(filepath: Path) -> tuple:
    data = json.loads(filepath.read_text(encoding="utf-8", errors="ignore"))
    deps = data.get("dependencies", {})
    dev_deps = data.get("devDependencies", {})
    return deps, dev_deps


def _parse_requirements_txt(filepath: Path) -> tuple:
    deps = {}
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith("-"):
            parts = line.split("==")
            name = parts[0].split(">=")[0].split("<=")[0].split("~=")[0].split("!=")[0].strip()
            version = parts[1].strip() if len(parts) > 1 else "*"
            if name:
                deps[name] = version
    return deps, {}


def _parse_pipfile(filepath: Path) -> tuple:
    deps, dev_deps = {}, {}
    section = None
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line == "[packages]":
            section = "deps"
        elif line == "[dev-packages]":
            section = "dev"
        elif line.startswith("["):
            section = None
        elif "=" in line and section:
            name = line.split("=")[0].strip().strip('"')
            target = deps if section == "deps" else dev_deps
            target[name] = "*"
    return deps, dev_deps


def _parse_go_mod(filepath: Path) -> tuple:
    deps = {}
    in_require = False
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("require ("):
            in_require = True
            continue
        if line == ")" and in_require:
            in_require = False
            continue
        if in_require and line:
            parts = line.split()
            if len(parts) >= 2:
                deps[parts[0]] = parts[1]
    return deps, {}


def _parse_cargo_toml(filepath: Path) -> tuple:
    deps, dev_deps = {}, {}
    section = None
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line == "[dependencies]":
            section = "deps"
        elif line == "[dev-dependencies]":
            section = "dev"
        elif line.startswith("["):
            section = None
        elif "=" in line and section:
            name = line.split("=")[0].strip()
            target = deps if section == "deps" else dev_deps
            target[name] = "*"
    return deps, dev_deps


def _parse_pom_xml(filepath: Path) -> tuple:
    text = filepath.read_text(encoding="utf-8", errors="ignore")
    deps = {}
    import re
    for m in re.finditer(r"<groupId>(.*?)</groupId>\s*<artifactId>(.*?)</artifactId>", text):
        deps[f"{m.group(1)}:{m.group(2)}"] = "*"
    return deps, {}


def _parse_gradle(filepath: Path) -> tuple:
    deps = {}
    text = filepath.read_text(encoding="utf-8", errors="ignore")
    import re
    for m in re.finditer(r"(?:implementation|compile|api)\s+['\"](.+?)['\"]", text):
        deps[m.group(1)] = "*"
    return deps, {}


def _parse_gemfile(filepath: Path) -> tuple:
    deps = {}
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("gem "):
            parts = line[4:].split(",")
            name = parts[0].strip().strip("'\"")
            deps[name] = "*"
    return deps, {}


def _parse_composer_json(filepath: Path) -> tuple:
    data = json.loads(filepath.read_text(encoding="utf-8", errors="ignore"))
    return data.get("require", {}), data.get("require-dev", {})


def _parse_pubspec(filepath: Path) -> tuple:
    deps = {}
    in_deps = False
    for line in filepath.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped == "dependencies:":
            in_deps = True
            continue
        if stripped == "dev_dependencies:" or (not line.startswith(" ") and ":" in line):
            in_deps = False
        if in_deps and ":" in stripped:
            name = stripped.split(":")[0].strip()
            if name and not name.startswith("#"):
                deps[name] = "*"
    return deps, {}


def _generate_tech_summary(deps: dict, dev_deps: dict, files: list) -> str:
    all_names = set(deps.keys()) | set(dev_deps.keys())
    all_lower = {n.lower() for n in all_names}
    file_str = ", ".join(files) if files else "none"

    categories = {
        "框架": [],
        "UI库": [],
        "状态管理": [],
        "测试": [],
        "构建工具": [],
        "数据库": [],
        "其他关键依赖": [],
    }

    framework_map = {
        "react": "React", "next": "Next.js", "vue": "Vue", "nuxt": "Nuxt",
        "angular": "Angular", "svelte": "Svelte", "django": "Django",
        "flask": "Flask", "fastapi": "FastAPI", "express": "Express",
        "spring": "Spring", "gin": "Gin", "actix-web": "Actix",
    }
    for key, label in framework_map.items():
        if any(key in n for n in all_lower):
            categories["框架"].append(label)

    ui_map = {
        "tailwind": "TailwindCSS", "antd": "Ant Design", "ant-design": "Ant Design",
        "element": "Element UI", "material": "Material UI", "chakra": "Chakra UI",
        "bootstrap": "Bootstrap", "shadcn": "shadcn/ui",
    }
    for key, label in ui_map.items():
        if any(key in n for n in all_lower):
            categories["UI库"].append(label)

    parts = [f"依赖文件: {file_str}"]
    for cat, items in categories.items():
        if items:
            parts.append(f"{cat}: {', '.join(items)}")

    return " | ".join(parts)
