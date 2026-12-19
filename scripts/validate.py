#!/usr/bin/env python3
"""Repository self-check and engineering guardrails for goal-workflow."""
from __future__ import annotations

import json
import os
import py_compile
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from sync_skill_scripts import sync

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
MAX_SKILL_LINES = 160

BANNED_PATTERNS = [
    "PwaTierInvitationService",
    "Vert.x",
    "(Ducc)",
    ".autoresearch",
    "iCafe",
    "icafe-cli",
    "architecture-diagram",
    "humanizer-zh",
    "humanize-chinese",
    "via the `run` skill",
    "~/.claude/skills/",
    "skills/graph/scripts/",
]

MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise ValueError(f"missing YAML frontmatter: {path.relative_to(ROOT)}")
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if km:
            val = km.group(2).strip()
            if (val.startswith('"') and val.endswith('"')) or (
                val.startswith("'") and val.endswith("'")
            ):
                val = val[1:-1]
            fields[km.group(1)] = val
    return fields


def check_skills(errors: list[str]) -> list[Path]:
    if not SKILLS_DIR.is_dir():
        errors.append("skills/ directory missing")
        return []

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    plugin_data = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
    manifest_skills = sorted(
        s[len("./skills/") :] for s in plugin_data.get("skills", [])
    )
    disk_skills = [p.name for p in skill_dirs]
    if manifest_skills != disk_skills:
        errors.append(
            f"plugin.json skills mismatch: manifest={manifest_skills} vs disk={disk_skills}"
        )

    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"missing SKILL.md in {sdir.relative_to(ROOT)}")
            continue
        try:
            fm = parse_frontmatter(skill_md)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if fm.get("name") != sdir.name:
            errors.append(
                f"frontmatter name mismatch in {skill_md.relative_to(ROOT)}: "
                f"{fm.get('name')!r} != {sdir.name!r}"
            )
        if not fm.get("description"):
            errors.append(f"empty description in {skill_md.relative_to(ROOT)}")

        line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
        if line_count > MAX_SKILL_LINES:
            errors.append(
                f"{skill_md.relative_to(ROOT)} exceeds {MAX_SKILL_LINES} lines ({line_count})"
            )

        # Verify relative references/ and scripts/ links inside skill markdown files
        for md_file in sdir.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            for target in MD_LINK_RE.findall(content):
                clean = target.split("#", 1)[0].strip()
                if clean.startswith(("references/", "./references/", "scripts/", "./scripts/")):
                    resolved = (md_file.parent / clean).resolve()
                    if not resolved.exists():
                        errors.append(
                            f"broken link {clean!r} in {md_file.relative_to(ROOT)}"
                        )

    return skill_dirs


def check_banned_patterns(errors: list[str]) -> None:
    targets: list[Path] = [
        ROOT / "README.md",
        ROOT / "README_CN.md",
        PLUGIN_JSON,
        ROOT / ".claude-plugin" / "marketplace.json",
    ]
    for folder in (SKILLS_DIR, ROOT / "docs"):
        if folder.is_dir():
            targets.extend(
                p for p in folder.rglob("*") if p.is_file() and p.suffix in {".md", ".html", ".json", ".py", ".sh"}
            )

    for path in targets:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), 1):
            for pat in BANNED_PATTERNS:
                if pat in line:
                    errors.append(
                        f"banned pattern {pat!r} at {path.relative_to(ROOT)}:{lineno}"
                    )


def check_scripts(errors: list[str]) -> None:
    py_files = list((ROOT / "scripts").rglob("*.py")) + list(SKILLS_DIR.rglob("*.py"))
    with tempfile.NamedTemporaryFile(suffix=".pyc") as tmp:
        for py in sorted(py_files):
            try:
                py_compile.compile(str(py), cfile=tmp.name, doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"py_compile failed for {py.relative_to(ROOT)}: {exc}")

    sh_files = list((ROOT / "scripts").glob("*.sh")) + list(SKILLS_DIR.rglob("*.sh"))
    for sh in sorted(sh_files):
        if not os.access(sh, os.X_OK):
            errors.append(f"shell script not executable: {sh.relative_to(ROOT)}")
        res = subprocess.run(
            ["bash", "-n", str(sh)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if res.returncode != 0:
            errors.append(f"bash -n failed for {sh.relative_to(ROOT)}: {res.stderr.strip()}")


def check_docs_sync(errors: list[str]) -> None:
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "generate_docs.py"), "--check"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if res.returncode != 0:
        errors.append(f"doc sync check failed:\n{res.stdout.strip()}")


def main() -> int:
    errors: list[str] = []
    skill_dirs = check_skills(errors)
    check_banned_patterns(errors)
    check_scripts(errors)
    errors.extend(f"Outdated helper {path}, run scripts/sync_skill_scripts.py" for path in sync(True))
    check_docs_sync(errors)

    if errors:
        print(f"FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"OK: {len(skill_dirs)}/{len(skill_dirs)} skills validated "
        f"(all <= {MAX_SKILL_LINES} lines, links ok, 0 banned patterns, scripts ok, docs in sync)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
