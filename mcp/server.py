#!/usr/bin/env python3
"""Read-only MCP server for skills-hub.

index.csv is the single source of skill membership and metadata (version,
tags, dependencies). For registered skills with a local skills/<name>/SKILL.md,
only the body is added from disk; registered-only skills return registry
metadata with an empty body. Reference material under reference/ is never
scanned. stdout is reserved for JSON-RPC; logs go to stderr.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
INDEX = ROOT / "index.csv"
SERVER_NAME = "skills-hub"
SERVER_VERSION = "0.1.0"
SUPPORTED_PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
DEFAULT_PROTOCOL = "2025-06-18"


def log(*args):
    print(*args, file=sys.stderr, flush=True)


def _split_list(value: str) -> list[str]:
    """Decode a pipe-separated CSV cell into a list. Empty cell -> empty list."""
    return [part.strip() for part in str(value or "").split("|") if part.strip()]


def load_index() -> list[dict]:
    """Read index.csv: the registry that decides which skills exist.

    Field names and values are stripped, so the hand-written header with
    spaces is accepted. `tags` and `dependencies` are pipe-separated lists.
    Invalid rows are ignored.
    """
    if not INDEX.exists():
        return []
    rows = []
    with INDEX.open(encoding="utf-8", newline="") as handle:
        for raw in csv.DictReader(handle):
            row = {(key or "").strip(): (value or "").strip() for key, value in raw.items()}
            name = row.get("name", "")
            if name:
                row["tags"] = _split_list(row.get("tags", ""))
                row["dependencies"] = _split_list(row.get("dependencies", ""))
                rows.append(row)
    return rows


def parse_front_matter(text: str) -> tuple[dict, str]:
    """Parse the flat `key: value` front matter used by SKILL.md files."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text.strip()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fields: dict[str, str] = {}
            for line in lines[1:i]:
                match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line.strip())
                if match:
                    value = match.group(2).strip()
                    fields[match.group(1)] = value.strip('"').strip("'")
            return fields, "\n".join(lines[i + 1:]).strip()
    return {}, text.strip()


def scan_skills() -> list[dict]:
    """Build skill records from index.csv, enriching those with local files.

    The registry decides membership and metadata. The SKILL.md body comes from
    either the local skills/<name>/ directory (status=registered) or
    <source>/<name>/ (status=registered-external) — source records only the
    parent directory. A registry row with no readable body stays
    status=registered-only.
    """
    registered = load_index()
    local: dict[str, Path] = {}
    if SKILLS.exists():
        for directory in SKILLS.iterdir():
            if directory.is_dir() and (directory / "SKILL.md").exists():
                local[directory.name] = directory

    skills = []
    seen: set[str] = set()
    for row in registered:
        name = row["name"]
        seen.add(name)
        directory = local.get(name)
        base = {
            "name": name,
            "source": row.get("source", ""),
            "upstream_repository": row.get("upstream-repository", ""),
            "package": row.get("package", ""),
            "description": "",
            "path": "",
            "body": "",
            "version": row.get("version", ""),
            "tags": row.get("tags", []),
            "dependencies": row.get("dependencies", []),
            "eval_count": 0,
            "status": "registered-only",
        }
        if directory is not None:
            fields, body = parse_front_matter((directory / "SKILL.md").read_text(encoding="utf-8"))
            eval_path = directory / "eval.jsonl"
            eval_count = 0
            if eval_path.exists():
                eval_count = sum(
                    1 for line in eval_path.read_text(encoding="utf-8").splitlines() if line.strip()
                )
            base.update({
                "description": fields.get("description", ""),
                "path": str(directory.relative_to(ROOT)),
                "body": body,
                "eval_count": eval_count,
                "status": "registered",
            })
        elif row.get("source", "") and row["source"] != "./skills":
            # Registered but no local entity: source is the PARENT directory of
            # the skill; the directory name comes from `name`. A `../` source
            # may point at a sibling project under ROOT.parent.
            external = (ROOT / row["source"] / name).resolve()
            md = external / "SKILL.md"
            if external.is_dir() and ROOT.parent in external.parents and md.is_file():
                fields, body = parse_front_matter(md.read_text(encoding="utf-8"))
                base.update({
                    "description": fields.get("description", ""),
                    "path": str(Path(row["source"]) / name),
                    "body": body,
                    "status": "registered-external",
                })
        skills.append(base)

    unregistered = sorted(name for name in local if name not in seen)
    return skills, unregistered


def _registered_only(skills: list[dict]) -> list[dict]:
    return [s for s in skills if s["status"] == "registered-only"]


def _external(skills: list[dict]) -> list[dict]:
    return [s for s in skills if s["status"] == "registered-external"]


def list_skills(_: dict | None = None) -> dict:
    skills, unregistered = scan_skills()
    return {
        "count": len(skills),
        "skills": [
            {key: skill[key] for key in
             ("name", "description", "path", "version", "tags", "dependencies",
              "package", "source", "upstream_repository", "status", "eval_count")}
            for skill in skills
        ],
        "unregistered": unregistered,
    }


def search_skills(args: dict) -> dict:
    query = str(args.get("query", "")).strip().lower()
    if not query:
        return {"query": "", "count": 0, "skills": []}
    top = max(1, min(int(args.get("top", 10)), 50))
    skills, unregistered = scan_skills()
    matches = []
    for skill in skills:
        haystack = " ".join([
            skill["name"], skill["description"], " ".join(skill["tags"]), skill["package"],
        ]).lower()
        if query in haystack:
            matches.append({
                "name": skill["name"],
                "description": skill["description"],
                "path": skill["path"],
                "version": skill["version"],
                "tags": skill["tags"],
                "package": skill["package"],
                "status": skill["status"],
            })
    return {
        "query": args.get("query", ""),
        "count": len(matches),
        "skills": matches[:top],
        "unregistered": unregistered,
    }


def get_skill(args: dict) -> dict:
    name = str(args.get("name", "")).strip()
    skills, _ = scan_skills()
    for skill in skills:
        if skill["name"] == name or (skill["path"] and Path(skill["path"]).name == name):
            result = dict(skill)
            if not args.get("include_eval"):
                result.pop("eval_count", None)
            return result
    raise ValueError(f"未知技能: {name}")


def stats(_: dict | None = None) -> dict:
    skills, unregistered = scan_skills()
    tags: dict[str, int] = {}
    packages: dict[str, int] = {}
    for skill in skills:
        for tag in skill["tags"]:
            tags[tag] = tags.get(tag, 0) + 1
        if skill["package"]:
            packages[skill["package"]] = packages.get(skill["package"], 0) + 1
    return {
        "skills": len(skills),
        "registered": sum(1 for s in skills if s["status"] == "registered"),
        "registered_external": len(_external(skills)),
        "registered_only": len(_registered_only(skills)),
        "unregistered": unregistered,
        "with_version": sum(1 for s in skills if s["version"]),
        "eval_records": sum(s["eval_count"] for s in skills),
        "tags": dict(sorted(tags.items())),
        "packages": dict(sorted(packages.items())),
        "index": str(INDEX),
        "skills_root": str(SKILLS),
    }


TOOLS = [
    {
        "name": "list_skills",
        "description": "列出 index.csv 登记的全部技能：名称、来源、包、版本、标签、依赖与状态（registered / registered-external / registered-only）。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "search_skills",
        "description": "按名称、描述、标签或包检索登记的技能。只读，不执行技能。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索词"},
                "top": {"type": "integer", "description": "返回条数，默认 10，最大 50"},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_skill",
        "description": "读取一个登记技能的登记元数据与 SKILL.md 正文；正文来自本地实体或 source 指向的外部路径，无正文时只返回登记元数据。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "技能名或目录名"},
                "include_eval": {"type": "boolean", "description": "是否附带 eval 记录数，默认 false"},
            },
            "required": ["name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "stats",
        "description": "统计登记技能数、已迁入/待迁入数、未登记数、包与标签分布、版本覆盖率。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def call_tool(name: str, args: dict) -> dict:
    if name == "list_skills":
        return list_skills(args)
    if name == "search_skills":
        return search_skills(args)
    if name == "get_skill":
        return get_skill(args)
    if name == "stats":
        return stats(args)
    raise ValueError(f"未知工具: {name}")


def send(msg: dict):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def reply(rid, result):
    send({"jsonrpc": "2.0", "id": rid, "result": result})


def error(rid, code, message):
    send({"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}})


def handle(msg: dict):
    method = msg.get("method")
    rid = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        want = params.get("protocolVersion", DEFAULT_PROTOCOL)
        ver = want if want in SUPPORTED_PROTOCOLS else DEFAULT_PROTOCOL
        reply(rid, {
            "protocolVersion": ver,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        })
        return
    if method in ("notifications/initialized", "notifications/cancelled"):
        return
    if method == "ping":
        reply(rid, {})
        return
    if method == "tools/list":
        reply(rid, {"tools": TOOLS})
        return
    if method == "tools/call":
        try:
            data = call_tool(params.get("name"), params.get("arguments") or {})
            reply(rid, {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}],
                "isError": False,
            })
        except Exception as exc:
            reply(rid, {
                "content": [{"type": "text", "text": f"错误: {exc}"}],
                "isError": True,
            })
        return
    if rid is not None:
        error(rid, -32601, f"不支持的方法: {method}")


def main():
    log(f"{SERVER_NAME} MCP 就绪，skills={SKILLS}")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        try:
            handle(msg)
        except Exception as exc:
            if msg.get("id") is not None:
                error(msg["id"], -32603, f"内部错误: {exc}")


if __name__ == "__main__":
    main()
