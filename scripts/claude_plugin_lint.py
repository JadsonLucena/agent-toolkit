#!/usr/bin/env python3
"""Static coverage check for the optional Claude-format plugin.

This does not run Claude Code, VS Code, or Copilot. No host behavior is attested.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
COMPONENTS = ("skills", "commands", "agents")
ALLOWED_KEYS = {
    "name", "displayName", "version", "description", "author", "repository",
    "license", "keywords", "icon", *COMPONENTS,
}
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
NAME = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
FRONTMATTER_NAME = re.compile(r"\A---\r?\nname: ([a-z][a-z0-9]*(?:-[a-z0-9]+)*)\r?\n")


def canonical_files(root: Path, kind: str) -> set[str]:
    pattern = {
        "skills": "contexts/*/skills/*/SKILL.md",
        "commands": "contexts/*/commands/*.md",
        "agents": "contexts/*/agents/*.md",
    }[kind]
    return {path.relative_to(root).as_posix() for path in root.glob(pattern)}


def lint_claude_marketplace(root: Path, plugin: dict) -> list[str]:
    """Check the co-located root-plugin marketplace against its installed manifest."""
    path = root / ".claude-plugin/marketplace.json"
    if not path.is_file():
        return [".claude-plugin/marketplace.json: marketplace is missing"]
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return [f".claude-plugin/marketplace.json: invalid JSON: {exc}"]
    if not isinstance(catalog, dict):
        return [".claude-plugin/marketplace.json: expected an object"]

    errors: list[str] = []
    prefix = ".claude-plugin/marketplace.json"
    if set(catalog) - {"name", "description", "owner", "plugins"}:
        errors.append(f"{prefix}: unsupported marketplace fields")
    if catalog.get("name") != "engcraft-marketplace":
        errors.append(f"{prefix}: unexpected marketplace name")
    if not isinstance(catalog.get("description"), str) or not catalog["description"].strip():
        errors.append(f"{prefix}: missing description")
    owner = catalog.get("owner")
    author = plugin.get("author") if isinstance(plugin.get("author"), dict) else {}
    if (not isinstance(owner, dict) or set(owner) != {"name"}
            or not isinstance(owner.get("name"), str)
            or owner["name"] != author.get("name")):
        errors.append(f"{prefix}: owner.name must match plugin author")
    entries = catalog.get("plugins")
    if (not isinstance(entries, list) or len(entries) != 1
            or not isinstance(entries[0], dict)):
        errors.append(f"{prefix}: expected exactly one plugin entry")
        return errors
    entry = entries[0]
    if set(entry) != {"name", "source", "description"}:
        errors.append(f"{prefix}: unexpected or missing plugin entry fields")
    if entry.get("name") != plugin.get("name"):
        errors.append(f"{prefix}: plugin name must match plugin.json")
    # The source is relative to the marketplace root, not .claude-plugin.
    # Keeping both manifests at the checkout root needs no duplicated files.
    if entry.get("source") != "./":
        errors.append(f"{prefix}: plugin source must be './' (repository root)")
    if entry.get("description") != plugin.get("description"):
        errors.append(f"{prefix}: plugin description must match plugin.json")
    return errors


def lint_claude_plugin(root: Path) -> list[str]:
    """Validate a single root-installable package with direct canonical references."""
    root = root.resolve()
    path = root / ".claude-plugin/plugin.json"
    if not path.is_file():
        return [".claude-plugin/plugin.json: manifest is missing"]
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return [f".claude-plugin/plugin.json: invalid JSON: {exc}"]
    if not isinstance(manifest, dict):
        return [".claude-plugin/plugin.json: expected an object"]

    errors: list[str] = []
    if manifest.get("name") != "engcraft":
        errors.append(".claude-plugin/plugin.json: unexpected plugin name")
    if manifest.get("displayName") != "EngCraft":
        errors.append(".claude-plugin/plugin.json: displayName must be EngCraft")
    if manifest.get("repository") != "https://github.com/JadsonLucena/engcraft":
        errors.append(".claude-plugin/plugin.json: unexpected repository URL")
    if not isinstance(manifest.get("version"), str) or not SEMVER.fullmatch(manifest["version"]):
        errors.append(".claude-plugin/plugin.json: version must be explicit SemVer for strict validation")
    if set(manifest) - ALLOWED_KEYS:
        errors.append(".claude-plugin/plugin.json: unsupported manifest fields")
    if (not isinstance(manifest.get("description"), str)
            or not manifest["description"].strip()):
        errors.append(".claude-plugin/plugin.json: missing description")
    if (not isinstance(manifest.get("author"), dict)
            or not isinstance(manifest["author"].get("name"), str)
            or not manifest["author"]["name"].strip()):
        errors.append(".claude-plugin/plugin.json: missing author.name")

    # Claude uses this directory-listing field only in the plugin manifest.
    icon = "assets/branding/icon-512.png"
    if (manifest.get("icon") != "./" + icon or not (root / icon).is_file()
            or not (root / icon).resolve().is_relative_to(root)):
        errors.append(".claude-plugin/plugin.json: icon must reference the existing 512 px branding PNG")

    errors.extend(lint_claude_marketplace(root, manifest))

    cursor_manifest_path = root / ".cursor-plugin/plugin.json"
    if cursor_manifest_path.is_file():
        try:
            cursor = json.loads(cursor_manifest_path.read_text(encoding="utf-8"))
            if manifest.get("description") != cursor.get("description"):
                errors.append(".claude-plugin/plugin.json: public descriptions must match Cursor")
        except (ValueError, OSError) as exc:
            errors.append(f".cursor-plugin/plugin.json: invalid JSON: {exc}")

    for kind in COMPONENTS:
        raw_paths = manifest.get(kind)
        if not isinstance(raw_paths, list) or not raw_paths:
            errors.append(f".claude-plugin/plugin.json: {kind} requires nonempty path list")
            continue
        found: set[str] = set()
        for raw in raw_paths:
            if (not isinstance(raw, str) or not raw.startswith("./")
                    or raw in {"./", "."} or "\\" in raw
                    or ".." in PurePosixPath(raw).parts):
                errors.append(f".claude-plugin/plugin.json: unsafe {kind} path {raw!r}")
                continue
            entry = (root / raw[2:]).resolve()
            if not entry.is_relative_to(root):
                errors.append(f".claude-plugin/plugin.json: escaping {kind} path {raw!r}")
                continue
            if kind == "skills" and entry.is_dir():
                paths = list(entry.glob("*/SKILL.md"))
                if not paths:
                    errors.append(f".claude-plugin/plugin.json: empty skills directory {raw}")
            elif kind != "skills" and entry.is_file() and entry.suffix == ".md":
                paths = [entry]
            else:
                errors.append(f".claude-plugin/plugin.json: invalid {kind} path {raw}")
                continue
            for candidate in paths:
                if not candidate.is_file() or not candidate.resolve().is_relative_to(root):
                    errors.append(f".claude-plugin/plugin.json: unsafe referenced artifact {candidate}")
                    continue
                rel = candidate.relative_to(root).as_posix()
                if rel in found:
                    errors.append(f".claude-plugin/plugin.json: duplicate {kind} artifact {rel}")
                found.add(rel)
                match = FRONTMATTER_NAME.match(candidate.read_text(encoding="utf-8"))
                name = candidate.parent.name if kind == "skills" else candidate.stem
                if not NAME.fullmatch(name) or not match or match.group(1) != name:
                    errors.append(f".claude-plugin/plugin.json: invalid {kind} identity {rel}")
        expected = canonical_files(root, kind)
        if kind == "skills":
            # Explicitly approved vendor skill is packaged, not canonical Review policy.
            expected.add(".agents/skills/security-audit/SKILL.md")
        if found != expected:
            errors.append(f".claude-plugin/plugin.json: {kind} coverage mismatch "
                          f"(missing={sorted(expected - found)}, extra={sorted(found - expected)})")
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors = lint_claude_plugin(args.root)
    for error in errors:
        print(error)
    print(f"Claude plugin static validation: {len(errors)} error(s); HOST NOT TESTED")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
