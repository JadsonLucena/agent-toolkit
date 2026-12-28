#!/usr/bin/env python3
"""Explicit GitHub PR creation guarded by signed review evidence and trusted checks.

This optional runtime adapter requires an SSH-signed independent
``review_profile=gate`` attestation and passing trusted checks before creating
ANY remote PR, including a Draft. There is no unsigned-Draft publication path.
The invoking deployment MUST protect external trust policy, signing keys and
the launch path. This cannot regulate other GitHub clients or establish
reviewer isolation by itself.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Callable

# Import the installed toolkit's sibling validator, not the reviewed repository.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "review"))
from execution_evidence import ExecutionEvidenceError, validate_execution
from git_scope import GitScopeError, reject_unsafe_index
from continuity import ContinuityError, digest, plan as continuity_plan, reconcile, basis, sha256

REQUIRED_CHECKS = {"lint", "tests"}
MAX_EVIDENCE_BYTES = 2_000_000
SIGNATURE_NAMESPACE = "agent-toolkit-code-review"


class GateError(Exception):
    """A required pre-creation decision could not be verified."""


def invoke(
    argv: list[str], repo: Path, timeout: int = 300, *, env: dict[str, str] | None = None,
) -> str:
    return invoke_bytes(argv, repo, timeout, env=env).decode("utf-8", "replace").strip()


def invoke_bytes(
    argv: list[str], repo: Path, timeout: int = 300, *, env: dict[str, str] | None = None,
) -> bytes:
    try:
        result = subprocess.run(
            argv, cwd=repo, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=timeout, check=False, env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GateError(f"{argv[0]} unavailable or timed out: {type(exc).__name__}") from exc
    if result.returncode:
        raise GateError(f"{argv[0]} failed (exit {result.returncode})")
    return result.stdout


def git(repo: Path, *args: str) -> str:
    return invoke(["git", "--no-pager", *args], repo, 30)


def commit(repo: Path, ref: str) -> str:
    if not ref or ref.startswith("-") or "\n" in ref or "\0" in ref:
        raise GateError("invalid Git ref")
    value = git(repo, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")
    if len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
        raise GateError("could not establish full commit identity")
    return value


def read_bytes(path: Path) -> bytes:
    """Read bounded regular files without following symlinks or blocking on FIFOs."""
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_NONBLOCK"):
        raise GateError("secure evidence file access unavailable on this platform")
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode):
                raise GateError("evidence or policy must be a regular file")
            if info.st_size > MAX_EVIDENCE_BYTES:
                raise GateError("evidence or policy file exceeds size limit")
            with os.fdopen(fd, "rb") as stream:
                fd = -1
                payload = stream.read(MAX_EVIDENCE_BYTES + 1)
            if len(payload) > MAX_EVIDENCE_BYTES:
                raise GateError("evidence or policy file exceeds size limit")
            return payload
        finally:
            if fd >= 0:
                os.close(fd)
    except OSError as exc:
        raise GateError(f"file unavailable: {type(exc).__name__}") from exc


def parse_json(payload: bytes) -> dict[str, Any]:
    try:
        doc = json.loads(payload)
    except (UnicodeDecodeError, ValueError) as exc:
        raise GateError("invalid JSON evidence or trust policy") from exc
    if not isinstance(doc, dict):
        raise GateError("expected JSON object")
    return doc


def load_json(path: Path) -> dict[str, Any]:
    return parse_json(read_bytes(path))

def changed_paths(repo: Path, base: str, head: str) -> set[str]:
    merge_base = git(repo, "merge-base", base, head)
    try:
        out = subprocess.run(
            ["git", "--no-pager", "diff", "--no-ext-diff", "--no-textconv",
             "--no-renames", "--name-only", "-z", merge_base, head],
            cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GateError("could not inventory PR diff") from exc
    if out.returncode:
        raise GateError("cannot inventory PR diff")
    paths = {x.decode("utf-8", "surrogateescape") for x in out.stdout.split(b"\0") if x}
    if not paths:
        raise GateError("PR diff has no changes")
    return paths


def paths(items: Any, field: str) -> set[str]:
    if not isinstance(items, list):
        raise GateError(f"review evidence must include {field} array")
    selected: set[str] = set()
    for item in items:
        path = item if isinstance(item, str) else item.get("path") if isinstance(item, dict) else None
        if not isinstance(path, str) or not path or path in selected:
            raise GateError(f"invalid or duplicate review path in {field}")
        selected.add(path)
    return selected


def read_checks(document: dict[str, Any]) -> dict[str, list[str]]:
    """Read the trusted full-pipeline commands, including any applicable build.

    Lint and tests are the adapter minimum; the protected policy supplies all
    additional project obligations. Command names cannot prove semantic scope.
    """
    checks = document.get("checks")
    if not isinstance(checks, dict) or not REQUIRED_CHECKS <= checks.keys():
        raise GateError("trusted project checks must provide lint and tests")
    out = {}
    for name, argv in checks.items():
        if not isinstance(name, str) or not isinstance(argv, list) or not argv or any(
            not isinstance(v, str) or not v or "\x00" in v for v in argv
        ):
            raise GateError(f"invalid trusted check argv for {name}")
        out[name] = argv
    return out


def external_path(path: Path, repo: Path, field: str) -> Path:
    resolved = path.resolve()
    if not resolved.is_absolute() or resolved == repo or repo in resolved.parents:
        raise GateError(f"{field} must be protected outside the target repository")
    return resolved


def load_trust_policy(path: Path, repo: Path, remote: str) -> tuple[dict[str, Any], dict[str, list[str]], bytes]:
    path = external_path(path, repo, "trust policy")
    original = read_bytes(path)
    try:
        policy = json.loads(original)
    except (UnicodeDecodeError, ValueError) as exc:
        raise GateError("invalid trusted policy JSON") from exc
    if not isinstance(policy, dict) or policy.get("schema_version") != 1:
        raise GateError("unsupported trusted policy schema")
    repository = policy.get("github_repository")
    if not isinstance(repository, str) or re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) is None:
        raise GateError("trusted GitHub repository is missing or invalid")
    remote_url = policy.get("remote_url")
    if not isinstance(remote_url, str) or git(repo, "remote", "get-url", remote) != remote_url:
        raise GateError("Git remote does not match trusted repository origin")
    reviewers = policy.get("reviewers")
    if not isinstance(reviewers, list) or not reviewers or any(
        not isinstance(v, str) or not v.strip() or "\0" in v or "\n" in v for v in reviewers
    ):
        raise GateError("trusted policy must name authorized reviewers")
    allowed = policy.get("allowed_signers_file")
    if not isinstance(allowed, str) or not allowed:
        raise GateError("trusted policy must locate an allowed signers file")
    signer_file = external_path(Path(allowed), repo, "allowed signers")
    if not signer_file.is_file():
        raise GateError("allowed signers file unavailable")
    policy["allowed_signers_file"] = str(signer_file)
    checks = read_checks(policy)
    # The committed repository manifest is not itself trusted. Refuse a
    # different manifest rather than quietly overlooking project policy drift.
    manifest = repo / ".github" / "toolkit-pr-checks.json"
    if manifest.is_file() and read_checks(load_json(manifest)) != checks:
        raise GateError("repository check manifest differs from protected trust policy")
    return policy, checks, original


def verify_signature(
    evidence: bytes, signature: bytes, reviewer: str, allowed_signers_file: str,
    repo: Path,
) -> None:
    """Verify the exact evidence and signature buffers used by this decision."""
    if not signature.startswith(b"-----BEGIN SSH SIGNATURE-----"):
        raise GateError("missing valid SSH-signature envelope")
    # ssh-keygen requires a signature filename; use a private snapshot rather
    # than reopening the untrusted signature path.
    try:
        with tempfile.NamedTemporaryFile(prefix="agent-toolkit-sshsig-") as frozen:
            frozen.write(signature)
            frozen.flush()
            result = subprocess.run(
                ["ssh-keygen", "-Y", "verify", "-f", allowed_signers_file, "-I", reviewer,
                 "-n", SIGNATURE_NAMESPACE, "-s", frozen.name],
                cwd=repo, input=evidence, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                check=False, timeout=20,
            )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GateError(f"SSH signature verification unavailable: {type(exc).__name__}") from exc
    if result.returncode:
        raise GateError("review evidence signature is invalid or signer is unauthorized")

def verify_evidence(
    evidence: dict[str, Any], *, base: str, head: str, actual: set[str],
    repository: str, reviewers: list[str], repo: Path,
    source_basis_sha256: str | None = None,
    prior_loader: Callable[[str], dict[str, Any]] | None = None,
) -> str:
    target = evidence.get("target")
    if not isinstance(target, dict):
        raise GateError("review target missing")
    if target.get("base_sha") != base or target.get("head_sha") != head:
        raise GateError("review evidence bound to another head/base")
    if evidence.get("repository") != repository:
        raise GateError("review evidence refers to another repository")
    if evidence.get("review_profile") != "gate":
        raise GateError("pre-PR gate requires explicitly signed review_profile=gate evidence")
    if evidence.get("review_status") != "PASS" or evidence.get("coverage_status") != "complete":
        raise GateError("independent Code Review is not PASS with complete coverage")
    if evidence.get("reviewer_independent") is not True:
        raise GateError("missing affirmative independent-review attestation")
    reviewer = evidence.get("reviewer")
    if not isinstance(reviewer, str) or reviewer not in reviewers:
        raise GateError("reviewer is not approved by trusted policy")
    # A matching Git author email is definitive self-review evidence. A
    # non-matching address alone is NOT proof of independence; protected
    # signing-key custody and reviewer authorization remain necessary.
    authors = {a.lower() for a in git(repo, "log", "--format=%ae", f"{base}..{head}").splitlines()}
    if reviewer.lower() in authors:
        raise GateError("reviewer is also a change author")
    recorded = paths(evidence.get("changed_files"), "changed_files")
    reviewed = paths(evidence.get("reviewed_files"), "reviewed_files")
    covered = reviewed
    try:
        if "continuity" in evidence:
            continuity = evidence["continuity"]
            refs = continuity.get("prior_evidence_refs") if isinstance(continuity, dict) else None
            if prior_loader is None or not isinstance(refs, list) or len(refs) != 1 or not sha256(refs[0]):
                raise ContinuityError("cross-round continuity is not verified; full current review required")
            prior = prior_loader(refs[0])
            frozen = continuity_plan(repo, target=target, actual=actual, repository=repository,
                profile="gate", source_sha256=source_basis_sha256, prior=prior, prior_sha256=refs[0])
            covered = reconcile(repo, evidence, actual, prior, frozen, source_basis_sha256)
        elif "reuse_basis" in evidence:
            if not sha256(source_basis_sha256) or evidence.get("source_basis_sha256") != source_basis_sha256:
                raise ContinuityError("reuse basis is not bound to protected source authority")
            basis(evidence, actual, repo)
    except (ContinuityError, KeyError, TypeError) as exc:
        raise GateError(str(exc)) from exc
    if recorded != actual or not actual <= covered:
        raise GateError("review inventory or reviewed-file coverage does not match actual PR diff")
    for field in ("unreviewed_files", "blocking_findings"):
        if evidence.get(field) != []:
            raise GateError(f"review has missing or unresolved {field} evidence")
    questions = evidence.get("unresolved_questions")
    if not isinstance(questions, list) or any(
        not isinstance(q, dict) or q.get("material") is not False for q in questions
    ):
        raise GateError("review has missing or unresolved material questions")
    if evidence.get("limitations") and not evidence.get("limitations_accepted_by_policy"):
        raise GateError("material review limitations have no explicit policy disposition")
    try:
        validate_execution(evidence)
    except ExecutionEvidenceError as exc:
        raise GateError(f"invalid Review execution evidence: {exc}") from exc
    return reviewer


def remote_head(repo: Path, remote: str, branch: str, expected: str, what: str) -> None:
    """Match the exact remote branch ref rather than a tail-pattern collision."""
    if not branch or branch.startswith("-") or branch.startswith("refs/"):
        raise GateError("invalid branch name for remote verification")
    full_ref = f"refs/heads/{branch}"
    git(repo, "check-ref-format", full_ref)
    refs = git(repo, "ls-remote", remote, full_ref)
    matches = [row.split("\t", 1) for row in refs.splitlines() if "\t" in row]
    if matches != [[expected, full_ref]]:
        raise GateError(f"remote {what} does not match reviewed {what}")

def require_safe_index(repo: Path) -> None:
    try:
        reject_unsafe_index(repo, 30)
    except GitScopeError as exc:
        raise GateError(str(exc)) from exc


def require_checkout(
    repo: Path, base_ref: str, head_ref: str, trust_policy_path: Path, remote: str,
) -> dict[str, Any]:
    repo = repo.resolve()
    if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo:
        raise GateError("repository path must be its worktree root")
    policy, checks, original_policy = load_trust_policy(trust_policy_path, repo, remote)
    state = {
        "repo": repo, "policy": policy, "checks": checks,
        "original_policy": original_policy,
        "original_allowed_signers": read_bytes(Path(policy["allowed_signers_file"])),
        "base": commit(repo, base_ref), "head": commit(repo, head_ref),
    }
    if commit(repo, "HEAD") != state["head"]:
        raise GateError("must check out the exact proposed PR head")
    require_safe_index(repo)
    if git(repo, "status", "--porcelain=v1", "--untracked-files=all"):
        raise GateError("dirty worktree: checks would not validate proposed head")
    remote_head(repo, remote, base_ref, state["base"], "base")
    remote_head(repo, remote, head_ref, state["head"], "head")
    return state


def recheck_checkout(
    state: dict[str, Any], base_ref: str, head_ref: str, remote: str, trust_policy_path: Path,
) -> None:
    repo, base, head = state["repo"], state["base"], state["head"]
    require_safe_index(repo)
    if commit(repo, "HEAD") != head or git(repo, "status", "--porcelain=v1", "--untracked-files=all"):
        raise GateError("repository changed during verification")
    remote_head(repo, remote, head_ref, head, "head")
    remote_head(repo, remote, base_ref, base, "base")
    if commit(repo, base_ref) != base or commit(repo, head_ref) != head:
        raise GateError("base or head changed during verification")
    if read_bytes(external_path(trust_policy_path, repo, "trust policy")) != state["original_policy"]:
        raise GateError("trusted policy changed during verification")
    # Resolve protected paths and remote binding again, not just their previous
    # byte snapshots. A policy path may now resolve to a different signer file.
    policy, checks, original_policy = load_trust_policy(trust_policy_path, repo, remote)
    if (original_policy != state["original_policy"] or policy != state["policy"]
            or checks != state["checks"]):
        raise GateError("trusted policy changed during verification")
    if read_bytes(Path(policy["allowed_signers_file"])) != state["original_allowed_signers"]:
        raise GateError("trusted reviewer keys changed during verification")


def _is_unittest_discover_tests(argv: list[str]) -> bool:
    """Return True when argv is a Python unittest discovery command over tests/."""
    if len(argv) < 6 or argv[1:4] != ["-m", "unittest", "discover"] or "-s" not in argv:
        return False
    start_idx = argv.index("-s")
    if start_idx + 1 >= len(argv) or argv[start_idx + 1] != "tests":
        return False
    return not any(
        arg == flag or arg.startswith(flag + "=")
        for arg in argv[4:]
        for flag in ("-p", "--pattern", "-k")
    )


def _hunk_lines(start: str, count: str | None) -> range:
    return range(int(start), int(start) + (1 if count is None else int(count)))


def _changed_lines_in_file(
    source: Path, base: str, head: str, rel_path: str,
) -> tuple[set[int], set[int]] | None:
    """Return 1-based lines (removed from base, added in head), or None on error."""
    try:
        diff = git(source, "diff", "--no-renames", "-U0", f"{base}..{head}", "--", rel_path)
    except GateError:
        return None
    removed: set[int] = set()
    added: set[int] = set()
    for line in diff.splitlines():
        if not line.startswith("@@"):
            continue
        match = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if not match:
            return None
        removed.update(_hunk_lines(match.group(1), match.group(2)))
        added.update(_hunk_lines(match.group(3), match.group(4)))
    return removed, added


_UNITTEST_TESTCASE_NAMES = frozenset({"TestCase", "IsolatedAsyncioTestCase"})
_DYNAMIC_MODULE_CALLS = frozenset({
    "globals", "locals", "vars", "exec", "eval", "setattr", "delattr", "__import__",
})


def _module_nodes(tree: ast.Module) -> list[ast.AST]:
    """Return AST nodes at module scope without descending into function or class bodies."""
    nodes: list[ast.AST] = []
    stack: list[ast.AST] = list(tree.body)
    while stack:
        node = stack.pop()
        nodes.append(node)
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(node))
    return nodes


def _module_classes(tree: ast.Module) -> list[ast.ClassDef]:
    """Return module-scope classes, including conditional blocks, without descending into callables."""
    return [node for node in _module_nodes(tree) if isinstance(node, ast.ClassDef)]


def _has_load_tests_or_star_import(tree: ast.Module) -> bool:
    """Return True when module scope defines/imports load_tests or uses a star import."""
    for node in _module_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == "load_tests":
            return True
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id == "load_tests":
            return True
        if isinstance(node, ast.Import) and any((a.asname or a.name.split(".")[0]) == "load_tests" for a in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and any(
            a.name == "*" or (a.asname or a.name) == "load_tests" for a in node.names
        ):
            return True
    return any(isinstance(node, ast.Global) and "load_tests" in node.names for node in ast.walk(tree))


def _has_dynamic_class(tree: ast.Module) -> bool:
    """Return True when module-scope classes use decorators, keywords, custom id(), or external test bases."""
    modules, classes = _unittest_testcase_bindings(tree)
    module_classes = _module_classes(tree)
    local_names = {node.name for node in module_classes}
    for node in module_classes:
        if node.decorator_list or node.keywords:
            return True
        if any(isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "id" for item in node.body):
            return True
        has_tests = any(
            isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test_")
            for item in node.body
        )
        if has_tests and not _is_direct_unittest_testcase(node, modules, classes):
            if not node.bases or not all(isinstance(base, ast.Name) and base.id in local_names for base in node.bases):
                return True
    return False


def _has_dynamic_module_state(tree: ast.Module, runnable_names: set[str]) -> bool:
    """Return True when module scope uses dynamic reflection/mutation or alters runnable classes."""
    for node in _module_nodes(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            call_name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
            if call_name in _DYNAMIC_MODULE_CALLS or (call_name == "type" and len(node.args) == 3):
                return True
            if runnable_names and any(
                isinstance(arg, ast.Name) and arg.id in runnable_names
                for sub in (*node.args, *(kw.value for kw in node.keywords))
                for arg in ast.walk(sub)
            ):
                return True
        elif isinstance(node, ast.Attribute):
            if isinstance(node.value, ast.Name) and node.value.id == "sys" and node.attr == "modules":
                return True
            if (
                isinstance(node.ctx, (ast.Store, ast.Del))
                and isinstance(node.value, ast.Name)
                and node.value.id in runnable_names
            ):
                return True
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)) and node.id in runnable_names:
            return True
    return False


def _unittest_testcase_bindings(tree: ast.Module) -> tuple[set[str], set[str]]:
    """Return (unittest module names, direct TestCase names) cleanly imported at module scope."""
    modules: set[str] = set()
    classes: set[str] = set()
    rebound: set[str] = set()
    for node in _module_nodes(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".")[0]
                if alias.name == "unittest" or (alias.asname is None and alias.name.startswith("unittest.")):
                    modules.add(bound)
                else:
                    rebound.add(bound)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                bound = alias.asname or alias.name
                if (
                    node.level == 0
                    and node.module in {"unittest", "unittest.case", "unittest.async_case"}
                    and alias.name in _UNITTEST_TESTCASE_NAMES
                ):
                    classes.add(bound)
                else:
                    rebound.add(bound)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            rebound.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            rebound.add(node.id)
        elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store) and isinstance(node.value, ast.Name):
            rebound.add(node.value.id)
    return modules - rebound, classes - rebound


def _is_direct_unittest_testcase(node: ast.ClassDef, modules: set[str], classes: set[str]) -> bool:
    if len(node.bases) != 1:
        return False
    base = node.bases[0]
    if isinstance(base, ast.Name):
        return base.id in classes
    return (
        isinstance(base, ast.Attribute)
        and isinstance(base.value, ast.Name)
        and base.value.id in modules
        and base.attr in _UNITTEST_TESTCASE_NAMES
    )


def _test_methods(node: ast.ClassDef) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    """Return undecorated test_* methods with known line ranges in the class."""
    return [
        item for item in node.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        and item.name.startswith("test_")
        and not item.decorator_list
        and item.end_lineno is not None
    ]


def _test_method_spans(node: ast.ClassDef) -> list[tuple[int, int, str]]:
    """Return (first line, last line, qualified name) for each undecorated test method in the class."""
    return [(item.lineno, item.end_lineno, f"{node.name}.{item.name}") for item in _test_methods(node)]


_DYNAMIC_MODULE_LOADERS = frozenset({"import_module", "__import__", "run_module"})
_DYNAMIC_PATH_LOADERS = frozenset({"spec_from_file_location", "SourceFileLoader", "run_path"})
_ALL_DYNAMIC_LOADERS = _DYNAMIC_MODULE_LOADERS | _DYNAMIC_PATH_LOADERS


def _stem_matches(name: str, stems: set[str]) -> bool:
    cleaned = name.lstrip(".")
    return any(cleaned == stem or cleaned.endswith("." + stem) for stem in stems)


def _call_target_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _literal_paths_in_expr(
    expr: ast.AST, assigned: dict[str, list[ast.AST]], seen: set[str] | None = None,
) -> list[str] | None:
    """Return literal path strings referenced by expr, or None when expr cannot be bounded statically."""
    seen = seen or set()
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return [expr.value]
    if isinstance(expr, ast.Name):
        if expr.id in seen or expr.id not in assigned:
            return None
        resolved: list[str] = []
        for rhs in assigned[expr.id]:
            part = _literal_paths_in_expr(rhs, assigned, seen | {expr.id})
            if part is None:
                return None
            resolved.extend(part)
        return resolved or None
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div):
        right = _literal_paths_in_expr(expr.right, assigned, seen)
        if right is None:
            return None
        left = _literal_paths_in_expr(expr.left, assigned, seen)
        return [*(left or []), *right]
    if isinstance(expr, ast.Call):
        fn = expr.func
        if (
            (isinstance(fn, ast.Attribute) and fn.attr in {"with_name", "joinpath"} and expr.args)
            or (isinstance(fn, ast.Name) and fn.id == "Path" and expr.args)
        ):
            parts: list[str] = []
            for arg in expr.args:
                part = _literal_paths_in_expr(arg, assigned, seen)
                if part is None:
                    return None
                parts.extend(part)
            return parts
    return None


def _imports_any(path: Path, stems: set[str]) -> bool:
    """Return True when path imports any stem statically or via dynamic/unbounded loaders."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return True
    module_loaders = set(_DYNAMIC_MODULE_LOADERS)
    path_loaders = set(_DYNAMIC_PATH_LOADERS)
    assigned: dict[str, list[ast.AST]] = {}
    assign_values: set[ast.AST] = set()
    for node in ast.walk(tree):
        names: set[str] = set()
        if isinstance(node, ast.Import):
            names = {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            names = {alias.name for alias in node.names}
            if node.module:
                names.add(node.module)
            for alias in node.names:
                bound = alias.asname or alias.name
                if alias.name in _DYNAMIC_MODULE_LOADERS:
                    module_loaders.add(bound)
                elif alias.name in _DYNAMIC_PATH_LOADERS:
                    path_loaders.add(bound)
        elif isinstance(node, ast.Assign):
            rhs_name = _call_target_name(node.value)
            for target in node.targets:
                if isinstance(target, ast.Name):
                    assigned.setdefault(target.id, []).append(node.value)
                    assign_values.add(node.value)
                    if rhs_name in module_loaders:
                        module_loaders.add(target.id)
                    elif rhs_name in path_loaders:
                        path_loaders.add(target.id)
        if any(_stem_matches(name, stems) for name in names):
            return True
    call_funcs = {node.func for node in ast.walk(tree) if isinstance(node, ast.Call)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            loader = _call_target_name(node.func)
            if loader == "getattr" and node.args and isinstance(node.args[0], ast.Name) and node.args[0].id in {
                "importlib", "runpy", "builtins",
            }:
                return True
            if loader in module_loaders:
                arg = node.args[0] if node.args else next((kw.value for kw in node.keywords if kw.arg == "name"), None)
                if not isinstance(arg, ast.Constant) or not isinstance(arg.value, str) or _stem_matches(arg.value, stems):
                    return True
                fromlist = next(
                    (kw.value for kw in node.keywords if kw.arg == "fromlist"),
                    node.args[3] if len(node.args) > 3 else None,
                )
                if fromlist is not None and not (isinstance(fromlist, ast.Constant) and fromlist.value is None):
                    if not isinstance(fromlist, (ast.List, ast.Tuple)):
                        return True
                    for elt in fromlist.elts:
                        if not isinstance(elt, ast.Constant) or not isinstance(elt.value, str) or _stem_matches(elt.value, stems):
                            return True
            elif loader in path_loaders:
                name_arg = node.args[0] if node.args and loader != "run_path" else None
                if isinstance(name_arg, ast.Constant) and isinstance(name_arg.value, str) and _stem_matches(name_arg.value, stems):
                    return True
                loc_arg = (
                    node.args[0] if loader == "run_path" and node.args
                    else (
                        node.args[1] if len(node.args) > 1
                        else next((kw.value for kw in node.keywords if kw.arg in {"location", "path", "path_name"}), None)
                    )
                )
                if loc_arg is None:
                    return True
                paths = _literal_paths_in_expr(loc_arg, assigned)
                if not paths or not any(p.endswith(".py") for p in paths):
                    return True
                if any(Path(p).stem in stems for p in paths):
                    return True
        elif (
            (
                (isinstance(node, ast.Attribute) and node.attr in _ALL_DYNAMIC_LOADERS)
                or (
                    isinstance(node, ast.Name)
                    and isinstance(node.ctx, ast.Load)
                    and node.id in module_loaders | path_loaders
                )
            )
            and node not in call_funcs
            and node not in assign_values
        ):
            return True
    return False


def _runnable_classes(tree: ast.Module) -> list[ast.ClassDef]:
    """Return direct, undecorated unittest TestCase subclasses with tests; other shapes are not certain to run."""
    modules, classes = _unittest_testcase_bindings(tree)
    return [node for node in tree.body if isinstance(node, ast.ClassDef)
            and not node.decorator_list and not node.keywords
            and _is_direct_unittest_testcase(node, modules, classes) and _test_method_spans(node)]


def _referenced_outside(tree: ast.Module, cls: ast.ClassDef) -> bool:
    """Return True when cls.name appears anywhere in the module outside cls itself."""
    return any(
        isinstance(node, ast.Name) and node.id == cls.name
        for stmt in tree.body
        if stmt is not cls
        for node in ast.walk(stmt)
    )


def _has_in_class_dynamic_dispatch(cls: ast.ClassDef) -> bool:
    """Return True when cls uses dynamic body statements or reflection on self/cls."""
    for member in cls.body:
        if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
            receivers = {cls.name}
            if member.args.posonlyargs:
                receivers.add(member.args.posonlyargs[0].arg)
            elif member.args.args:
                receivers.add(member.args.args[0].arg)
            for node in ast.walk(member):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {
                    "getattr", "setattr", "delattr", "vars", "dir",
                }:
                    if node.args and isinstance(node.args[0], ast.Name) and node.args[0].id in receivers:
                        return True
                elif (
                    isinstance(node, ast.Attribute)
                    and node.attr in {"__dict__", "__getattribute__", "__getattr__"}
                    and isinstance(node.value, ast.Name)
                    and node.value.id in receivers
                ):
                    return True
        else:
            for node in ast.walk(member):
                if isinstance(node, ast.Call):
                    fn = node.func
                    call_name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
                    if call_name in _DYNAMIC_MODULE_CALLS:
                        return True
    return False


def _method_referenced_outside(
    tree: ast.Module, cls: ast.ClassDef, method: ast.FunctionDef | ast.AsyncFunctionDef,
) -> bool:
    """Return True when method.name is referenced by another member of cls or by attribute elsewhere."""
    for stmt in tree.body:
        if stmt is cls:
            for member in cls.body:
                if member is method:
                    continue
                if any(
                    (isinstance(node, ast.Attribute) and node.attr == method.name)
                    or (isinstance(node, ast.Name) and node.id == method.name)
                    for node in ast.walk(member)
                ):
                    return True
        elif any(isinstance(node, ast.Attribute) and node.attr == method.name for node in ast.walk(stmt)):
            return True
    return False


def _isolated_test_spans(tree: ast.Module) -> list[tuple[int, int, str]]:
    """Return spans of tests in unreferenced runnable classes with no external/in-class consumers."""
    return [
        (method.lineno, method.end_lineno, f"{node.name}.{method.name}")
        for node in _runnable_classes(tree)
        if not _referenced_outside(tree, node) and not _has_in_class_dynamic_dispatch(node)
        for method in _test_methods(node)
        if not _method_referenced_outside(tree, node, method)
    ]


def _unique_tests(tree: ast.Module) -> set[str]:
    names = Counter(name for _, _, name in _isolated_test_spans(tree))
    return {name for name, definitions in names.items() if definitions == 1}


def _tests_owning_lines(tree: ast.Module, lines: set[int]) -> set[str] | None:
    """Return the tests containing every line, or None when a line is shared code."""
    spans = _isolated_test_spans(tree)
    owners: set[str] = set()
    for lineno in lines:
        matched = {name for start, end, name in spans if start <= lineno <= end}
        if not matched:
            return None
        owners |= matched
    return owners


def _affected_tests(source: Path, base: str, head: str, rel_path: str, head_tree: ast.Module) -> set[str]:
    """Return the tests containing every changed line; empty when that is not certain.

    A test header added or removed can move shared code into or out of a test,
    so only tests defined exactly once in both versions count.
    """
    changed = _changed_lines_in_file(source, base, head, rel_path)
    if changed is None:
        return set()
    try:
        base_source = invoke_bytes(["git", "--no-pager", "show", f"{base}:{rel_path}"], source, 30)
        base_tree = ast.parse(base_source, filename=rel_path)
    except (GateError, SyntaxError, ValueError):
        return set()
    removed, added = changed
    edited_in_base = _tests_owning_lines(base_tree, removed)
    edited_in_head = _tests_owning_lines(head_tree, added)
    if edited_in_base is None or edited_in_head is None:
        return set()
    affected = edited_in_base | edited_in_head
    return affected if affected <= _unique_tests(base_tree) & _unique_tests(head_tree) else set()


def _select_unittest_patterns(source: Path, base: str, head: str, rel_path: str) -> list[str] | None:
    """Return `-k` patterns for the affected case(s), or None when a match is not certain.

    A pattern that matches no test exits successfully on Python versions before
    3.12, so a module without direct runnable unittest classes, or with
    load_tests/star imports/dynamic reflection or class hooks that can alter
    runtime test identities, is never narrowed.
    """
    try:
        tree = ast.parse((source / rel_path).read_text(encoding="utf-8"), filename=rel_path)
    except (OSError, SyntaxError, UnicodeDecodeError):
        return None
    if _has_load_tests_or_star_import(tree) or _has_dynamic_class(tree):
        return None
    runnable = _runnable_classes(tree)
    if not runnable or _has_dynamic_module_state(tree, {node.name for node in runnable}):
        return None
    module = Path(rel_path).stem
    affected = _affected_tests(source, base, head, rel_path, tree)
    return [f"*{module}.{name}" for name in sorted(affected)] or [f"*{module}.*"]


def select_check_argv(name: str, argv: list[str], state: dict[str, Any], source: Path) -> list[str]:
    """Narrow the protected unittest discovery command when base..head impact is bounded.

    Fail closed to the protected full-pipeline argv whenever base/head are absent,
    the diff touches anything outside tests/test_*.py, or selection is uncertain.
    """
    if name != "tests" or not _is_unittest_discover_tests(argv):
        return argv
    base = state.get("base")
    head = state.get("head")
    if not isinstance(base, str) or not isinstance(head, str) or not base or not head:
        return argv
    try:
        diff_out = git(source, "diff", "--no-renames", "--name-only", f"{base}..{head}")
    except GateError:
        return argv
    changed_files = [line.strip() for line in diff_out.splitlines() if line.strip()]
    if not changed_files:
        return argv
    if any(not re.fullmatch(r"tests/test_[A-Za-z0-9_]+\.py", p) for p in changed_files):
        return argv
    tests_init = source / "tests" / "__init__.py"
    if tests_init.exists():
        try:
            init_tree = ast.parse(tests_init.read_text(encoding="utf-8"), filename=str(tests_init))
        except (OSError, SyntaxError, UnicodeDecodeError):
            return argv
        if _has_load_tests_or_star_import(init_tree):
            return argv
    for importer in sorted((source / "tests").rglob("*.py")):
        if _imports_any(importer, {Path(p).stem for p in changed_files if source / p != importer}):
            return argv
    patterns: list[str] = []
    for rel_path in changed_files:
        selected = _select_unittest_patterns(source, base, head, rel_path)
        if not selected:
            return argv
        patterns.extend(selected)
    return [*argv, *(part for pattern in patterns for part in ("-k", pattern))]


def run_checks(state: dict[str, Any], timeout: int) -> list[str]:
    """Execute trusted check commands without inheriting credential-bearing host env."""
    safe_names = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "TZ", "CI", "SYSTEMROOT", "SystemRoot", "WINDIR")
    with tempfile.TemporaryDirectory(prefix="agent-toolkit-check-home-") as home:
        env = {name: os.environ[name] for name in safe_names if name in os.environ}
        env["HOME"] = home
        env["XDG_CONFIG_HOME"] = home
        env["XDG_CACHE_HOME"] = home
        # Use a fresh local clone, without copying ignored files, index flags,
        # local configuration or hooks from the author's checkout. This is
        # source isolation, not a sandbox for executing untrusted code.
        with tempfile.TemporaryDirectory(prefix="agent-toolkit-check-source-") as directory:
            source = Path(directory) / "source"
            invoke(["git", "-c", "core.hooksPath=/dev/null", "clone", "--no-local",
                    "--no-checkout", "--", str(state["repo"]), str(source)],
                   Path(directory), timeout, env=env)
            invoke(["git", "-c", "core.hooksPath=/dev/null", "checkout", "--detach",
                    state["head"]], source, timeout, env=env)
            if commit(source, "HEAD") != state["head"]:
                raise GateError("isolated checks source does not match proposed head")
            completed = []
            for name, argv in state["checks"].items():
                require_safe_index(source)
                if commit(source, "HEAD") != state["head"] or git(source, "status", "--porcelain=v1", "--untracked-files=no"):
                    raise GateError("isolated tracked source changed before checks")
                effective_argv = select_check_argv(name, argv, state, source)
                invoke(effective_argv, source, timeout, env=env)
                completed.append(name)
            require_safe_index(source)
            if commit(source, "HEAD") != state["head"] or git(source, "status", "--porcelain=v1", "--untracked-files=no"):
                raise GateError("isolated tracked source changed during checks")
    return completed


def protected_prior_loader(policy: dict[str, Any], repo: Path) -> Callable[[str], dict[str, Any]]:
    """Resolve original signed prior records from protected host state, not the patch."""
    registry = policy.get("continuity_records", {})
    source_basis = policy.get("source_basis_sha256")
    active: set[str] = set()
    def load(ref: str) -> dict[str, Any]:
        if not sha256(ref) or not isinstance(registry, dict) or ref not in registry:
            raise GateError("cross-round continuity is not verified; full current review required")
        if ref in active or len(active) >= 16:
            raise GateError("cyclic or excessive Review evidence chain; full current review required")
        entry = registry[ref]
        if (not isinstance(entry, dict) or not all(isinstance(entry.get(k), str)
                and Path(entry[k]).is_absolute() for k in ("evidence", "signature"))):
            raise GateError("invalid protected prior record reference")
        active.add(ref)
        try:
            payload = read_bytes(external_path(Path(entry["evidence"]), repo, "prior evidence"))
            signature = read_bytes(external_path(Path(entry["signature"]), repo, "prior signature"))
            record = parse_json(payload)
            if digest(record) != ref:
                raise GateError("protected prior evidence receipt mismatch")
            reviewer = record.get("reviewer")
            if not isinstance(reviewer, str) or reviewer not in policy["reviewers"]:
                raise GateError("prior reviewer is not approved by trusted policy")
            verify_signature(payload, signature, reviewer, policy["allowed_signers_file"], repo)
            target = record.get("target")
            if not isinstance(target, dict):
                raise GateError("prior review target missing")
            base, head = target.get("base_sha"), target.get("head_sha")
            if not all(isinstance(x, str) and re.fullmatch(r"[0-9a-f]{40}", x) for x in (base, head)):
                raise GateError("prior review requires exact commit identities")
            verify_evidence(record, base=base, head=head, actual=changed_paths(repo, base, head),
                repository=policy["github_repository"], reviewers=policy["reviewers"], repo=repo,
                source_basis_sha256=source_basis, prior_loader=load)
            return record
        except ContinuityError as exc:
            raise GateError(str(exc)) from exc
        finally:
            active.remove(ref)
    return load


def _prepare_guard(
    repo: Path, base_ref: str, head_ref: str, evidence_path: Path,
    signature_path: Path, trust_policy_path: Path,
    *, remote: str = "origin", timeout: int = 300,
    authorize: Callable[[dict[str, Any]], None] | None = None,
) -> tuple[dict[str, Any], Callable[[], None]]:
    """Return the receipt and a closure bound to the original trusted inputs."""
    state = require_checkout(repo, base_ref, head_ref, trust_policy_path, remote)
    repo, policy, base, head = state["repo"], state["policy"], state["base"], state["head"]
    actual = changed_paths(repo, base, head)
    evidence_bytes = read_bytes(evidence_path)
    signature_bytes = read_bytes(signature_path)
    evidence = parse_json(evidence_bytes)
    def verify_record() -> str:
        return verify_evidence(
            evidence, base=base, head=head, actual=actual,
            repository=policy["github_repository"], reviewers=policy["reviewers"], repo=repo,
            source_basis_sha256=policy.get("source_basis_sha256"),
            prior_loader=protected_prior_loader(policy, repo),
        )
    reviewer = verify_record()
    verify_signature(evidence_bytes, signature_bytes, reviewer, policy["allowed_signers_file"], repo)
    completed = run_checks(state, timeout)
    def revalidate() -> None:
        recheck_checkout(state, base_ref, head_ref, remote, trust_policy_path)
        # Compare exact bytes against the original snapshots, never accept
        # substituted evidence, signatures, or trust inputs on a later pass.
        if evidence_bytes != read_bytes(evidence_path) or signature_bytes != read_bytes(signature_path):
            raise GateError("review evidence or signature changed during verification")
        # Unchanged bytes do not prove current signer authorization: OpenSSH
        # valid-before may expire during checks or trusted host callbacks.
        verify_signature(evidence_bytes, signature_bytes, reviewer, policy["allowed_signers_file"], repo)
        verify_record()  # Revalidate the protected prior chain, including signer expiry.

    revalidate()
    receipt = {
        "repository": policy["github_repository"], "reviewer": reviewer,
        "base_sha": base, "head_sha": head, "changed_files": sorted(actual),
        "checks_passed": completed, "signed_review_verified": True,
    }
    if authorize is not None:
        # Trusted host integration only; not a CLI flag or replacement for
        # signed Review. Check the approved plan after potentially long checks.
        authorize(dict(receipt))
        revalidate()
    return receipt, revalidate


def guard(
    repo: Path, base_ref: str, head_ref: str, evidence_path: Path,
    signature_path: Path, trust_policy_path: Path,
    *, remote: str = "origin", timeout: int = 300,
    authorize: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Non-mutating preflight; its receipt is not a durable publication grant."""
    receipt, _ = _prepare_guard(repo, base_ref, head_ref, evidence_path,
                                signature_path, trust_policy_path, remote=remote,
                                timeout=timeout, authorize=authorize)
    return receipt


def verify_created_pr(
    created_url: str, expected: dict[str, Any], base_ref: str, head_ref: str,
    title: str, draft: bool, repo: Path, timeout: int,
) -> dict[str, Any]:
    repo_name = expected["repository"]
    match = re.fullmatch(r"https://github\.com/([^/]+)/([^/]+)/pull/([0-9]+)", created_url.strip())
    if not match or f"{match.group(1)}/{match.group(2)}" != repo_name:
        raise GateError("created PR URL does not identify the trusted repository")
    number = int(match.group(3))
    raw = invoke(["gh", "api", f"repos/{repo_name}/pulls/{number}"], repo, timeout)
    try:
        pr = json.loads(raw)
        base, head = pr["base"], pr["head"]
        if (pr["number"] != number or pr["html_url"] != created_url.strip()
                or pr["state"] != "open" or pr["draft"] is not draft
                or pr["title"] != title
                or base["sha"] != expected["base_sha"] or head["sha"] != expected["head_sha"]
                or base["ref"] != base_ref or head["ref"] != head_ref
                or base["repo"]["full_name"] != repo_name
                or head["repo"]["full_name"] != repo_name):
            raise GateError("created PR remote identity, revision or state differs from intended values")
    except (ValueError, TypeError, KeyError) as exc:
        raise GateError("created PR response is invalid or incomplete") from exc
    return {"created_pr_url": created_url.strip(), "pr_number": number, "remote_verified": True}


def _publish_verified(
    info: dict[str, Any], repo: Path, base_ref: str, head_ref: str,
    title: str, body_file: Path, draft: bool, remote: str, timeout: int,
    *, revalidate: Callable[[], None],
) -> dict[str, Any]:
    """Internal publication step; requires the original guard's revalidation closure."""
    repo = repo.resolve()
    require_safe_index(repo)
    if (commit(repo, "HEAD") != info["head_sha"]
            or commit(repo, base_ref) != info["base_sha"]
            or commit(repo, head_ref) != info["head_sha"]
            or git(repo, "status", "--porcelain=v1", "--untracked-files=all")):
        raise GateError("repository changed before publication")
    remote_head(repo, remote, base_ref, info["base_sha"], "base")
    remote_head(repo, remote, head_ref, info["head_sha"], "head")
    cmd = ["gh", "pr", "create", "--repo", info["repository"],
           "--base", base_ref, "--head", head_ref,
           "--title", title, "--body-file", str(body_file.resolve())]
    if draft:
        cmd.append("--draft")
    # Last pre-effect check, after ref queries and all host authorization
    # callbacks. Keep denial outside the uncertain-creation exception handler.
    revalidate()
    try:
        created_url = invoke(cmd, repo, timeout)
    except GateError as exc:
        return {"status": "creation_failed_or_unknown", "reason": str(exc)}
    try:
        observed = verify_created_pr(created_url, info, base_ref, head_ref, title,
                                     draft, repo, timeout)
    except GateError as exc:
        return {"status": "created_unverified", "created_pr_url": created_url,
                "reason": str(exc)}
    return {"status": "passed", **info, **observed}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True, help="local and remote branch name")
    ap.add_argument("--evidence", type=Path)
    ap.add_argument("--signature", type=Path)
    ap.add_argument("--trust-policy", type=Path, required=True,
                    help="deployment-protected policy outside target repository")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--create", action="store_true", help="explicitly authorize gh pr create")
    ap.add_argument("--title")
    ap.add_argument("--body-file", type=Path)
    ap.add_argument("--draft", action="store_true")
    args = ap.parse_args(argv)
    if args.timeout < 1 or args.timeout > 3600:
        ap.error("timeout must be between 1 and 3600 seconds")
    if args.create and (not args.title or args.body_file is None):
        ap.error("--create requires --title and --body-file")
    try:
        if args.evidence is None or args.signature is None:
            raise GateError("all PRs including Draft require --evidence and --signature")
        info, revalidate = _prepare_guard(
            args.repo, args.base, args.head, args.evidence, args.signature,
            args.trust_policy, remote=args.remote, timeout=args.timeout)
    except GateError as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}))
        return 2
    if args.create:
        try:
            outcome = _publish_verified(info, args.repo, args.base, args.head,
                                        args.title, args.body_file, args.draft,
                                        args.remote, args.timeout, revalidate=revalidate)
        except GateError as exc:
            print(json.dumps({"status": "blocked", "reason": str(exc)}))
            return 2
        print(json.dumps(outcome, sort_keys=True))
        return 0 if outcome["status"] == "passed" else 3
    print(json.dumps({"status": "passed", **info}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
