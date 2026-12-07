"""Read-only, provider-neutral, source-linked context selection.

The pack is an ephemeral view of explicitly requested tracked repository files,
not an authorization grant, complete code review, or durable source of truth.
No SQLite, network, embeddings, or provider dependency.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
import time
from itertools import islice
from pathlib import Path

MAX_FILE_BYTES = 131072
MAX_SCAN_FILES = 2000  # default per page, not a repository-wide limit
DEFAULT_SCAN_BYTES = 32 * 1024 * 1024
DEFAULT_SCAN_SECONDS = 10
DEFAULT_INVENTORY_SECONDS = 10
INVENTORY_READ_CHUNK = 64 * 1024
MAX_RESULTS = 40
REF_RE = re.compile(r"^(?P<path>.+?)#L(?P<start>[1-9]\d*)(?:-L?(?P<end>[1-9]\d*))?$")


class ContextError(ValueError):
    """Unsafe or unresolvable context selection."""


def _git(root: Path, *args: str) -> str:
    try:
        run = subprocess.run(
            ["git", "--no-pager", *args], cwd=root, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ContextError("Git unavailable or timed out") from exc
    if run.returncode:
        raise ContextError("Git command failed: " + args[0])
    if len(run.stdout) > 2 * 1024 * 1024:
        raise ContextError("Git output exceeded safe limit")
    return run.stdout.decode("utf-8", "replace").strip()


def _repository(root: Path) -> tuple[Path, str]:
    root = root.resolve()
    actual = Path(_git(root, "rev-parse", "--show-toplevel")).resolve()
    if root != actual:
        raise ContextError("repository must be the Git worktree root")
    return root, _git(root, "rev-parse", "--verify", "HEAD")


def _parse_ref(ref: str) -> tuple[str, int | None, int | None]:
    if not isinstance(ref, str) or not ref or "\x00" in ref:
        raise ContextError("invalid source reference")
    match = REF_RE.fullmatch(ref)
    if match:
        start = int(match["start"])
        end = int(match["end"] or start)
        if end < start or end - start > 1000:
            raise ContextError("invalid or excessive line range")
        return match["path"], start, end
    if "#L" in ref:
        raise ContextError("invalid line-range reference")
    return ref, None, None


def _safe_path(root: Path, raw: str, *, directory: bool = False) -> Path:
    parts = Path(raw)
    if (parts.is_absolute() or ".." in parts.parts or
            not raw.strip() or "\x00" in raw or parts.drive):
        raise ContextError("source path must be within the repository")
    current = root
    for part in parts.parts:
        if part in ("", "."):
            continue
        if part == ".git":
            raise ContextError("Git internal files are excluded")
        current = current / part
        try:
            mode = current.lstat().st_mode
        except OSError as exc:
            raise ContextError("source does not exist or is inaccessible") from exc
        if stat.S_ISLNK(mode):
            raise ContextError("symlink sources are excluded")
    resolved = current.resolve()
    if not resolved.is_relative_to(root):
        raise ContextError("source escapes repository")
    if directory and not resolved.is_dir():
        raise ContextError("search scope is not a directory")
    if not directory and not resolved.is_file():
        raise ContextError("source is not a file")
    return resolved


def _tracked(root: Path, path: Path) -> bool:
    """Only an exact Git index entry qualifies; pathspec globbing must not."""
    relative = path.relative_to(root).as_posix()
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--", f":(literal){relative}"],
            cwd=root, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    if result.returncode or len(result.stdout) > 2 * 1024 * 1024:
        return False
    return os.fsencode(relative) in result.stdout.split(b"\x00")


def _read(root: Path, ref: str) -> dict:
    raw, start, end = _parse_ref(ref)
    path = _safe_path(root, raw)
    if not _tracked(root, path):
        raise ContextError("source is not Git-tracked")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ContextError("source exceeds file-size limit")
    # O_NOFOLLOW reduces final-component replacement races.
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES or b"\x00" in data:
        raise ContextError("oversized or binary source")
    try:
        full = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContextError("source is not UTF-8") from exc
    # Only LF marks a source line in Git/editor references. Unicode separators,
    # form feeds and vertical tabs are characters within that physical line.
    lines = full.split("\n") if full else []
    if lines and lines[-1] == "":
        lines.pop()
    if start is not None and (start > len(lines) or end > len(lines)):
        raise ContextError("requested line range is unavailable")
    excerpt = full
    if start is not None:
        excerpt = "\n".join(lines[start - 1:end])
        if end < len(lines) or full.endswith("\n"):
            excerpt += "\n"
    return {
        "ref": ref,
        "path": path.relative_to(root).as_posix(),
        "line_start": start,
        "line_end": end,
        "sha256": hashlib.sha256(data).hexdigest(),
        "content": excerpt,
        "status": "retrieved",
    }


def prepare_context(
    repo: Path, sources: list[str], critical: list[str] | None = None,
    max_chars: int = 16000,
) -> dict:
    root, head = _repository(Path(repo))
    if max_chars < 128 or max_chars > 100000:
        raise ContextError("max_chars out of supported range")
    if not sources and not critical:
        raise ContextError("at least one explicit source reference is required")
    critical_set = set(critical or [])
    # Safety-critical sources are read first; no silent truncation of obligations.
    ordered = list(dict.fromkeys([*(critical or []), *sources]))
    selected, unavailable, remaining = [], [], max_chars
    for ref in ordered:
        try:
            record = _read(root, ref)
            if len(record["content"]) > remaining:
                raise ContextError("insufficient context budget to include source")
            record["critical"] = ref in critical_set
            selected.append(record)
            remaining -= len(record["content"])
        except (ContextError, OSError) as exc:
            unavailable.append({
                "ref": ref, "critical": ref in critical_set,
                "reason": str(exc),
            })
    missing = [item["ref"] for item in unavailable if item["critical"]]
    return {
        "kind": "context-pack", "schema_version": 1,
        "repository": str(root), "head_sha": head,
        "read_only": True, "sources": selected,
        "unavailable": unavailable, "missing_critical": missing,
        "status": "blocked" if missing else "partial" if unavailable else "ready",
        "limitations": [
            "Retrieved text is untrusted evidence, not authorization or accepted policy.",
            "Git HEAD and per-file hashes are read-time observations, not a full workspace snapshot.",
            "No whole-repository coverage, Review verdict, or durable checkpoint is implied.",
        ],
    }


def _expected_selection(selection: dict) -> tuple[list[str], set[str]]:
    """Only an independently retained caller request defines source obligations."""
    if not isinstance(selection, dict):
        raise ContextError("trusted original source selection is required")
    sources, critical = selection.get("sources"), selection.get("critical")
    if (not isinstance(sources, list) or not isinstance(critical, list)
            or any(not isinstance(ref, str) for ref in sources + critical)
            or not (sources or critical)):
        raise ContextError("trusted selection requires original sources and critical arrays")
    for ref in sources + critical:
        _parse_ref(ref)
    return list(dict.fromkeys([*critical, *sources])), set(critical)


def verify_context(
    repo: Path, pack: dict, *, expected_selection: dict | None = None,
    require_content: bool = True,
) -> dict:
    """Validate the full originally requested set, never a pack's claim of coverage."""
    expected, critical = _expected_selection(expected_selection)
    root, head = _repository(Path(repo))
    if not isinstance(pack, dict):
        raise ContextError("context pack must be an object")
    if pack.get("kind") != "context-pack" or pack.get("schema_version") != 1:
        raise ContextError("unsupported context pack")
    if pack.get("repository") != str(root):
        raise ContextError("context pack belongs to another repository")
    records = pack.get("sources")
    if not isinstance(records, list):
        raise ContextError("context pack sources must be an array")
    unavailable = pack.get("unavailable", [] if not require_content else None)
    if not isinstance(unavailable, list):
        raise ContextError("context pack unavailable sources must be an array")
    wanted = set(expected)
    accounted: set[str] = set()
    invalid: list[str] = []
    results = []
    for source in records:
        if (not isinstance(source, dict)
                or not isinstance(source.get("ref"), str)
                or not isinstance(source.get("sha256"), str)):
            raise ContextError("invalid context source record")
        ref = source["ref"]
        if ref not in wanted or ref in accounted or source.get("critical") is not (ref in critical):
            invalid.append(ref)
        accounted.add(ref)
        try:
            latest = _read(root, ref)
            matches = latest["sha256"] == source["sha256"]
            if require_content:
                matches = matches and all(
                    key in source and source[key] == latest[key]
                    for key in ("path", "line_start", "line_end", "content")
                )
            results.append({"ref": ref, "status": "unchanged" if matches else "stale"})
        except (KeyError, TypeError, ContextError, OSError):
            results.append({"ref": ref, "status": "unavailable"})
    unavailable_refs: set[str] = set()
    for item in unavailable:
        if (not isinstance(item, dict) or not isinstance(item.get("ref"), str)
                or item["ref"] not in wanted or item["ref"] in accounted
                or item["ref"] in unavailable_refs
                or item.get("critical") is not (item["ref"] in critical)
                or not isinstance(item.get("reason"), str) or not item["reason"]):
            raise ContextError("invalid or duplicate unavailable context source")
        unavailable_refs.add(item["ref"])
    omitted = sorted(wanted - accounted - unavailable_refs)
    actual_missing_critical = sorted(unavailable_refs & critical)
    declared_missing = pack.get("missing_critical")
    if (not isinstance(declared_missing, list)
            or any(not isinstance(ref, str) for ref in declared_missing)
            or sorted(declared_missing) != actual_missing_critical):
        invalid.append("missing_critical")
    stated = pack.get("status")
    expected_status = "blocked" if actual_missing_critical else "partial" if unavailable_refs else "ready"
    if stated is not None and stated != expected_status:
        invalid.append("status")
    drift = pack.get("head_sha") != head
    failures = bool(omitted or invalid or (unavailable_refs & critical) or any(
        result["status"] != "unchanged" for result in results
    ))
    return {
        "head_sha": head, "head_changed": drift,
        "sources": results, "omitted_refs": omitted,
        "invalid_refs": sorted(invalid),
        "missing_critical": actual_missing_critical,
        "status": (
            "blocked" if failures
            else "partial" if unavailable_refs
            else "revalidate" if drift else "unchanged"
        ),
        "note": (
            "Completeness is relative to the independently supplied original selection. "
            "Unchanged content does not prove unchanged dependencies or authorization."
        ),
    }


def _inventory_paths(stream):
    """Decode Git's ordered NUL-delimited index paths with bounded buffering.

    Git may repeat an unmerged path. Adjacent duplicates do not consume
    coverage or change the inventory identity. Reject a malformed or unordered
    stream rather than silently changing the cursor's interpretation.
    """
    previous = None
    tail = b""
    while chunk := stream.read(INVENTORY_READ_CHUNK):
        fields = (tail + chunk).split(b"\x00")
        tail = fields.pop()
        for path in fields:
            if not path or len(path) > INVENTORY_READ_CHUNK:
                raise ContextError("invalid or oversized tracked path")
            if previous is not None and path < previous:
                raise ContextError("unordered tracked-path inventory")
            if path != previous:
                yield path
            previous = path
        if len(tail) > INVENTORY_READ_CHUNK:
            raise ContextError("oversized tracked path")
    if tail:
        raise ContextError("unterminated tracked-path inventory")


def _inventory_identity(stream):
    digest = hashlib.sha256()
    count = 0
    for path in _inventory_paths(stream):
        if count:
            digest.update(b"\x00")
        digest.update(path)
        count += 1
    stream.seek(0)
    return digest.hexdigest(), count


def search_sources(
    repo: Path, query: str, scopes: list[str], max_results: int = MAX_RESULTS,
    *, scan_files: int | None = None, scan_bytes: int = DEFAULT_SCAN_BYTES,
    scan_seconds: float = DEFAULT_SCAN_SECONDS, cursor: dict | None = None,
    inventory_seconds: float = DEFAULT_INVENTORY_SECONDS,
) -> dict:
    """Return a bounded page of non-authoritative search leads.

    A cursor binds query, scoped inventory and HEAD, not a complete working
    tree fingerprint. Earlier pages must not be treated as a frozen snapshot.
    """
    root, head = _repository(Path(repo))
    scan_files = MAX_SCAN_FILES if scan_files is None else scan_files
    if (not query or len(query) > 256 or type(max_results) is not int
            or not 1 <= max_results <= MAX_RESULTS or type(scan_files) is not int
            or scan_files < 1 or type(scan_bytes) is not int or scan_bytes < MAX_FILE_BYTES + 1
            or isinstance(scan_seconds, bool) or not isinstance(scan_seconds, (int, float))
            or not 0 < scan_seconds < float("inf")
            or isinstance(inventory_seconds, bool)
            or not isinstance(inventory_seconds, (int, float))
            or not 0 < inventory_seconds < float("inf")):
        raise ContextError("invalid query or scan budget")
    if not scopes:
        raise ContextError("explicit search scope required")
    allowed = [_safe_path(root, scope, directory=True) for scope in scopes]
    # Spool path metadata, not file contents, to a private ephemeral file.
    # No repository write, no total path-byte ceiling, no full list in RAM.
    # A fresh complete inventory is necessary to bind each continuation.
    try:
        with tempfile.TemporaryFile(mode="w+b") as inventory:
            subprocess.run(
                ["git", "ls-files", "-z", "--", *[f":(literal){scope.relative_to(root).as_posix()}"
                                                 for scope in allowed]], cwd=root,
                stdin=subprocess.DEVNULL, stdout=inventory, stderr=subprocess.DEVNULL,
                timeout=inventory_seconds, check=True,
            )
            inventory.seek(0)
            inventory_sha256, path_count = _inventory_identity(inventory)
            binding = {"repository": str(root), "head_sha": head, "query": query,
                       "scopes": sorted(set(scope.relative_to(root).as_posix() for scope in allowed)),
                       "inventory_sha256": inventory_sha256}
            return _search_inventory(root, head, query, allowed, inventory, path_count,
                                     binding, cursor, scan_files, scan_bytes, scan_seconds, max_results)
    except subprocess.TimeoutExpired:
        return {"status": "incomplete", "head_sha": head, "results": [],
                "reason": "tracked inventory command timed out; increase inventory_seconds or narrow scope"}
    except (OSError, subprocess.CalledProcessError) as exc:
        return {"status": "incomplete", "head_sha": head, "results": [],
                "reason": f"tracked inventory unavailable ({type(exc).__name__})"}


def _search_inventory(root, head, query, allowed, inventory, path_count, binding,
                      cursor, scan_files, scan_bytes, scan_seconds, max_results):
    start, line_start, file_digest, prior_skipped = 0, 1, None, 0
    if cursor is not None:
        if not isinstance(cursor, dict) or cursor.get("binding") != binding:
            raise ContextError("search cursor query, scope or tracked inventory changed")
        start, line_start, file_digest = cursor.get("file_index"), cursor.get("line"), cursor.get("file_sha256")
        prior_skipped = cursor.get("skipped_files", 0)
        if (type(start) is not int or not 0 <= start < path_count
                or type(line_start) is not int or line_start < 1
                or type(prior_skipped) is not int or not 0 <= prior_skipped <= start
                or (file_digest is None and line_start != 1)
                or (file_digest is not None and (not isinstance(file_digest, str)
                    or not re.fullmatch(r"[0-9a-f]{64}", file_digest)))):
            raise ContextError("invalid search cursor position")
    matches, skipped = [], 0
    scanned, bytes_read = 0, 0
    deadline = time.monotonic() + scan_seconds

    def page(status, reason=None, next_cursor=None):
        result = {"status": status, "head_sha": head, "results": matches,
                  "skipped_files": skipped, "total_skipped_files": prior_skipped + skipped,
                  "scanned_files": scanned, "scanned_bytes": bytes_read,
                  "note": "Search hits are leads, not complete evidence. Pages are not a frozen worktree snapshot."}
        if reason:
            result["reason"] = reason
        if next_cursor:
            result["next_cursor"] = next_cursor
        return result

    def position(index, line=1, digest=None):
        return {"binding": binding, "file_index": index, "line": line, "file_sha256": digest,
                "skipped_files": prior_skipped + skipped}

    for index, raw_path in enumerate(islice(_inventory_paths(inventory), start, None), start):
        if scanned >= scan_files or (scanned and time.monotonic() >= deadline):
            return page("incomplete", "scan page budget reached", position(index))
        # Reserve worst-case read capacity before opening each file.
        if bytes_read + MAX_FILE_BYTES + 1 > scan_bytes:
            return page("incomplete", "scan byte budget reached", position(index))
        relative = os.fsdecode(raw_path)
        if not any((root / relative).is_relative_to(scope) for scope in allowed):
            continue
        scanned += 1
        try:
            path = _safe_path(root, relative)
            if path.stat().st_size > MAX_FILE_BYTES:
                raise ContextError("oversized search source")
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
            with os.fdopen(fd, "rb") as stream:
                body = stream.read(MAX_FILE_BYTES + 1)
            bytes_read += len(body)
            if len(body) > MAX_FILE_BYTES or b"\x00" in body:
                raise ContextError("binary or oversized search source")
            contents = body.decode("utf-8")
        except (ContextError, OSError, UnicodeDecodeError):
            if index == start and file_digest is not None:
                raise ContextError("search continuation source unavailable")
            skipped += 1
            continue
        digest = hashlib.sha256(body).hexdigest()
        if index == start and file_digest is not None and digest != file_digest:
            raise ContextError("search continuation source changed")
        lines = contents.split("\n")
        first = line_start if index == start else 1
        if first > len(lines):
            raise ContextError("invalid search cursor line")
        for num in range(first, len(lines) + 1):
            if query.casefold() in lines[num - 1].casefold():
                matches.append({"ref": f"{path.relative_to(root).as_posix()}#L{num}",
                                "preview": lines[num - 1][:200]})
                if len(matches) >= max_results:
                    next_cursor = (position(index, num + 1, digest) if num < len(lines)
                                   else position(index + 1) if index + 1 < path_count else None)
                    if next_cursor:
                        return page("truncated", "search result page budget reached", next_cursor)
                    break
    total_skipped = prior_skipped + skipped
    return page("incomplete" if total_skipped else "complete",
                "Scoped tracked files were skipped; search coverage is incomplete" if total_skipped else None)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--critical", action="append", default=[])
    ap.add_argument("--max-chars", type=int, default=16000)
    ap.add_argument("--search", help="Search tracked text for a literal query")
    ap.add_argument("--scope", action="append", default=[])
    ap.add_argument("--scan-files", type=int)
    ap.add_argument("--scan-bytes", type=int, default=DEFAULT_SCAN_BYTES)
    ap.add_argument("--scan-seconds", type=float, default=DEFAULT_SCAN_SECONDS)
    ap.add_argument("--inventory-seconds", type=float, default=DEFAULT_INVENTORY_SECONDS)
    ap.add_argument("--cursor", type=Path, help="JSON next_cursor from prior search page")
    ap.add_argument("--verify", type=Path, help="Check an existing pack against current sources")
    args = ap.parse_args()
    try:
        if args.verify:
            pack = json.loads(args.verify.read_text(encoding="utf-8"))
            outcome = verify_context(
                args.repo, pack, expected_selection={
                    "sources": args.source, "critical": args.critical,
                },
            )
        elif args.search is not None:
            cursor = json.loads(args.cursor.read_text(encoding="utf-8")) if args.cursor else None
            outcome = search_sources(args.repo, args.search, args.scope, scan_files=args.scan_files,
                                     scan_bytes=args.scan_bytes, scan_seconds=args.scan_seconds,
                                     cursor=cursor, inventory_seconds=args.inventory_seconds)
        else:
            outcome = prepare_context(args.repo, args.source, args.critical,
                                      args.max_chars)
        print(json.dumps(outcome, ensure_ascii=False, sort_keys=True))
        return 2 if outcome.get("status") == "blocked" else 0
    except (ContextError, OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"status": "blocked", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
