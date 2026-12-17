#!/usr/bin/env python3
"""Fail if skills are unpublished-quality: missing frontmatter, secrets, host paths."""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FORBIDDEN = (
    re.compile(r"/workspace/"),
    re.compile(r"/home/box\b"),
    re.compile(r"/data/docker"),
    re.compile(r"/data/docs"),
    re.compile(r"/data/project"),
    re.compile(r"zl@dify"),
    re.compile(r"gho_[A-Za-z0-9]+"),
    re.compile(r"sk-[A-Za-z0-9]{10,}"),
    re.compile(r"pbocwx", re.I),
    re.compile(r"pboc_open"),
    re.compile(r"hetonshencha"),
    re.compile(r"xyjk_"),
    re.compile(r"zhulei@"),
    re.compile(r"wx@qq\.com"),
    re.compile(r"app-blPfU6KGVCAbMIBGB4DADo8b"),
    re.compile(r"app-[A-Za-z0-9]{20,}"),
    re.compile(r"192\.168\.33\."),
    re.compile(r"10\.10\.1\.4"),
)
errors: list[str] = []
skills = sorted(p for p in SKILLS.glob("*/SKILL.md"))
if not skills:
    errors.append("no skills/*/SKILL.md found")


def zf_read(zpath: Path, name: str) -> bytes:
    with zipfile.ZipFile(zpath) as zf:
        return zf.read(name)

for path in skills:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()
    if not text.startswith("---"):
        errors.append(f"{rel}: missing YAML frontmatter")
        continue
    parts = text.split("---", 2)
    if len(parts) < 3:
        errors.append(f"{rel}: unterminated frontmatter")
        continue
    fm, body = parts[1], parts[2]
    if "name:" not in fm:
        errors.append(f"{rel}: frontmatter missing name")
    if "description:" not in fm:
        errors.append(f"{rel}: frontmatter missing description")
    elif "Use this when" not in fm and "Use this first" not in fm:
        errors.append(f"{rel}: description should say when to use the skill")
    if len(body.strip()) < 200:
        errors.append(f"{rel}: body too short")
    nlines = body.count("\n") + 1
    if nlines > 520:
        errors.append(f"{rel}: SKILL.md body {nlines} lines (keep ≤500; split a reference.md)")
    for pat in FORBIDDEN:
        if pat.search(text):
            errors.append(f"{rel}: forbidden pattern {pat.pattern}")

version = (ROOT / "VERSION").read_text(encoding="utf-8")
if "dify:" not in version:
    errors.append("VERSION: missing dify pin")
if "status:" not in version:
    errors.append("VERSION: missing status")

dist = ROOT / "dist"
for zpath in sorted(dist.glob("*.zip")) + sorted(dist.glob("*.skill")):
    rel = zpath.relative_to(ROOT).as_posix()
    try:
        with zipfile.ZipFile(zpath) as zf:
            names = zf.namelist()
    except zipfile.BadZipFile:
        errors.append(f"{rel}: not a valid zip")
        continue
    if "SKILL.md" not in names:
        errors.append(f"{rel}: SKILL.md must be at the archive root (Dify Import)")
        continue
    # dist zip must match its source skill (stale zip = forgotten repackage)
    src = SKILLS / zpath.stem / "SKILL.md"
    if src.exists() and zf_read(zpath, "SKILL.md") != src.read_bytes():
        errors.append(f"{rel}: out of sync with {src.relative_to(ROOT).as_posix()} — rerun scripts/package-dify-workspace.py")

# cross-references must resolve to real skills
all_names = {p.parent.name for p in skills}
ref_re = re.compile(r"sand-workflow:(dify-[a-z-]+)")
for path in skills:
    for name in ref_re.findall(path.read_text(encoding="utf-8")):
        if name not in all_names:
            errors.append(f"{path.relative_to(ROOT).as_posix()}: references missing skill {name}")

# leftover markers
for path in skills:
    if re.search(r"\bTODO\b|\bFIXME\b", path.read_text(encoding="utf-8")):
        errors.append(f"{path.relative_to(ROOT).as_posix()}: TODO/FIXME marker left in text")

# README badge must match the VERSION pin
badge = re.search(r"badge/Dify-([0-9.]+)", (ROOT / "README.md").read_text(encoding="utf-8"))
pin = re.search(r"^dify:\s*([0-9.]+)", version, re.M)
if badge and pin and badge.group(1) != pin.group(1):
    errors.append(f"README badge Dify-{badge.group(1)} != VERSION pin {pin.group(1)}")

if errors:
    print("check-skills: FAIL")
    print("\n".join(f"- {e}" for e in errors))
    sys.exit(1)
print(f"check-skills: OK ({len(skills)} skills)")
