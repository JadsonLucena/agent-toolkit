#!/usr/bin/env python3
"""Report static source-byte reachability, never actual host activation or tokens."""
import argparse
import json
from pathlib import Path
import re

# Matches the canonical explicit references and local Markdown links.
PATH = re.compile(r"`((?:contexts|contracts)/[A-Za-z0-9_./-]+\.md)`")
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
CONDITIONAL = re.compile(r"\b(optional|conditional|applicable|when|if|where)\b", re.I)
DEFAULT = (
    "contexts/delivery/commands/implement.md",
    "contexts/delivery/skills/coordinate-delivery/SKILL.md",
    "contexts/implementation/skills/implement-slice/SKILL.md",
)


def source_budget(root: Path, entries: list[str]) -> dict:
    root = root.resolve()
    sizes = {}
    edges = set()
    broken = set()

    def resolve(source, ref, canonical=False):
        if ref.startswith(("#", "http:", "https:", "mailto:")):
            return None
        ref = ref.split("#", 1)[0]
        if not ref.endswith(".md"):
            return None
        candidate = (root / ref if canonical else root / source.parent / ref).resolve()
        if not candidate.is_relative_to(root):
            broken.add((source.as_posix(), ref))
            return None
        relative = candidate.relative_to(root)
        # This report scopes the canonical corpus and its supporting Markdown;
        # links to architecture, catalogs or external documents are not activation.
        if relative.parts[0] not in ("contexts", "contracts"):
            return None
        if not candidate.is_file():
            broken.add((source.as_posix(), relative.as_posix()))
            return None
        return relative

    roots = set()
    for entry in entries:
        p = (root / entry).resolve()
        if not p.is_relative_to(root) or not p.is_file() or p.suffix != ".md":
            raise ValueError(f"invalid entry: {entry}")
        rel = p.relative_to(root)
        if rel.parts[0] not in ("contexts", "contracts"):
            raise ValueError(f"entry outside core corpus: {entry}")
        roots.add(rel)
    pending = sorted(roots)
    while pending:
        source = pending.pop()
        if source in sizes:
            continue
        data = (root / source).read_bytes()
        sizes[source] = len(data)
        section = ""
        for line in data.decode("utf-8").splitlines():
            if line.startswith("## "):
                section = line[3:].strip()
            # Unqualified Uses is only a declared dependency, not proof of
            # unconditional loading: prose/host may narrow actual applicability.
            kind = ("declared" if section == "Uses" and not CONDITIONAL.search(line)
                    else "conditional" if section in ("Uses", "Composes")
                    else "possible")
            refs = [(r, True) for r in PATH.findall(line)]
            refs += [(r, False) for r in LINK.findall(line)]
            for ref, canonical in refs:
                target = resolve(source, ref, canonical)
                if target is not None:
                    edges.add((source, target, kind))
                    if target not in sizes:
                        pending.append(target)
    declared = set(roots)
    while True:
        enlarged = declared | {b for a, b, kind in edges if a in declared and kind == "declared"}
        if enlarged == declared:
            break
        declared = enlarged

    def names(paths):
        return sorted(p.as_posix() for p in paths)

    return {
        "measurement": "static source bytes only; actual context/tokens not measured",
        "entries": names(roots),
        "entry_bytes": sum(sizes[p] for p in roots),
        "declared_files": names(declared),
        "declared_bytes": sum(sizes[p] for p in declared),
        "possible_files": names(sizes),
        "possible_bytes": sum(sizes.values()),
        "possible_only_bytes": sum(sizes[p] for p in sizes if p not in declared),
        "edges": [{"from": a.as_posix(), "to": b.as_posix(), "kind": kind}
                  for a, b, kind in sorted(edges)],
        "broken_references": [{"from": a, "reference": b} for a, b in sorted(broken)],
        "limitations": [
            "Unqualified Uses closure is not the default host payload.",
            "Composes and conditional Uses are possible dependencies; other links are possible knowledge only.",
            "Only recognized explicit paths and local Markdown links into contexts/contracts are counted.",
            "Decision-specific sets require selecting actual owner roots and applicable sections; inspect host traces for actual loading.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--entry", action="append", help="core Markdown entry, repeat for a decision-scoped union")
    args = parser.parse_args()
    reports = [source_budget(args.root, [p]) for p in DEFAULT] if not args.entry else [
        source_budget(args.root, args.entry)]
    print(json.dumps(reports, indent=2, ensure_ascii=False))
    return int(any(r["broken_references"] for r in reports))


if __name__ == "__main__":
    raise SystemExit(main())
