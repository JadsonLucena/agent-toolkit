"""Optional private plan store. A trusted caller, not this store, authenticates authority.

JSON is an adapter encoding, not the portable contract. No mutation permissions
are inferred; a host must check live sources/workspace and guard its tools.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat as stat_module
from contextlib import contextmanager

SECTIONS = {"change_definition", "solution_design", "execution_planning",
            "quality_planning", "operational_safety", "governance"}
INTENTION_FIELDS = {"id", "objective", "observable_change", "scope",
                    "out_of_scope", "verification", "reversal_boundary",
                    "depends_on", "valid_intermediate_state", "repository_ref"}
PR_FIELDS = {"id", "repository_ref", "objective", "boundary", "head_ref",
             "base_ref", "intention_refs", "depends_on", "verification",
             "safe_merge_state"}


class PlanError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise PlanError(message)


def _string(value):
    return isinstance(value, str) and bool(value.strip())


def _sha(value):
    return isinstance(value, str) and len(value) in (40, 64) and all(
        c in "0123456789abcdef" for c in value)


def canonical(plan):
    try:
        data = json.dumps(plan, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise PlanError("invalid JSON plan") from exc
    _require(len(data) <= 1024 * 1024, "plan exceeds bounded size")
    return data


def digest(plan):
    return hashlib.sha256(canonical(plan)).hexdigest()


def _graph(items, fields):
    _require(isinstance(items, list), "expected list")
    graph = {}
    for item in items:
        _require(isinstance(item, dict) and fields <= item.keys(),
                 "incomplete planning item")
        identifier = item["id"]
        _require(_string(identifier) and identifier not in graph, "duplicate/invalid id")
        deps = item["depends_on"]
        _require(isinstance(deps, list) and all(_string(d) for d in deps),
                 "invalid dependencies")
        graph[identifier] = set(deps)
    remaining = set(graph)
    while remaining:
        ready = {k for k in remaining if graph[k] <= set(graph) - remaining}
        _require(bool(ready), "unknown or cyclic dependency")
        remaining -= ready
    return graph


def _strings(value, *, nonempty=False):
    return (isinstance(value, list) and (bool(value) or not nonempty)
            and all(_string(v) for v in value))


def _validate_sections(sections):
    """Validate portable structural minimums, not technical adequacy."""
    change = sections["change_definition"]
    _require(_string(change.get("objective"))
             and _strings(change.get("in_scope"), nonempty=True)
             and _strings(change.get("out_of_scope"))
             and _strings(change.get("acceptance"), nonempty=True)
             and _strings(change.get("source_refs"))
             and (bool(change["source_refs"]) or _string(change.get("source_limitations"))),
             "incomplete change definition")
    design = sections["solution_design"]
    _require(_strings(design.get("constraints"))
             and (_strings(design.get("decision_refs"), nonempty=True)
                  or _string(design.get("no_new_design_reason"))),
             "missing design references or no-new-design rationale")
    _require(_string(sections["execution_planning"].get("strategy")),
             "missing implementation strategy")
    quality = sections["quality_planning"]
    _require(_strings(quality.get("verification"), nonempty=True)
             and _strings(quality.get("definition_of_done"), nonempty=True),
             "incomplete quality planning")
    safety = sections["operational_safety"]
    _require(_strings(safety.get("considerations"), nonempty=True)
             or _string(safety.get("not_applicable")), "incomplete operational safety")
    governance = sections["governance"]
    _require(_string(governance.get("authority"))
             and _string(governance.get("change_control"))
             and _strings(governance.get("provenance"), nonempty=True)
             and _strings(governance.get("limitations")), "incomplete governance")


def validate(plan):
    _require(isinstance(plan, dict), "plan must be an object")
    _require(set(plan) == {"schema_version", "plan_id", "plan_version",
                           "slice_ref", "repositories", "sections"},
             "invalid plan fields")
    _require(type(plan["schema_version"]) is int and plan["schema_version"] == 1,
             "unsupported schema")
    _require(_string(plan["plan_id"]) and _string(plan["slice_ref"])
             and type(plan["plan_version"]) is int and plan["plan_version"] > 0,
             "invalid plan identity")
    repos = plan["repositories"]
    _require(isinstance(repos, list) and bool(repos), "repositories required")
    names = set()
    for repo in repos:
        _require(isinstance(repo, dict) and _string(repo.get("repository_ref"))
                 and _sha(repo.get("baseline_sha"))
                 and _string(repo.get("initial_workspace_ref")), "invalid repository")
        name = repo["repository_ref"]
        _require(name not in names, "duplicate repository")
        names.add(name)
    sections = plan["sections"]
    _require(isinstance(sections, dict) and set(sections) == SECTIONS
             and all(isinstance(v, dict) and v for v in sections.values()),
             "six nonempty sections required")
    _validate_sections(sections)
    execution = sections["execution_planning"]
    intentions = execution.get("intentions")
    prs = execution.get("pull_requests")
    ig = _graph(intentions, INTENTION_FIELDS)
    pg = _graph(prs, PR_FIELDS)
    _require(bool(ig), "at least one intention required")
    by_id = {i["id"]: i for i in intentions}
    carried = execution.get("carried_intentions", [])
    _require(isinstance(carried, list), "invalid carried intentions")
    carried_ids = set()
    for entry in carried:
        _require(isinstance(entry, dict)
                 and set(entry) == {"intention_ref", "source_version", "source_digest",
                                    "source_evidence_ref", "commit_sha"}
                 and _string(entry["intention_ref"]) and entry["intention_ref"] in ig
                 and entry["intention_ref"] not in carried_ids
                 and type(entry["source_version"]) is int
                 and 0 < entry["source_version"] < plan["plan_version"]
                 and _sha(entry["commit_sha"])
                 and isinstance(entry["source_digest"], str)
                 and len(entry["source_digest"]) == 64 and _sha(entry["source_digest"])
                 and _string(entry["source_evidence_ref"]),
                 "invalid carry-forward declaration")
        carried_ids.add(entry["intention_ref"])
    membership = {}
    head_refs = set()
    for i in intentions:
        _require(i["repository_ref"] in names, "unknown intention repository")
        for field in ("objective", "observable_change", "reversal_boundary",
                      "valid_intermediate_state"):
            _require(_string(i[field]), "empty intention field: " + field)
        for field in ("scope", "out_of_scope", "verification"):
            _require(isinstance(i[field], list) and all(_string(s) for s in i[field]),
                     "invalid intention field: " + field)
        _require(bool(i["scope"]) and bool(i["verification"]), "scope and checks required")
    for pr in prs:
        _require(pr["repository_ref"] in names, "unknown PR repository")
        for field in ("objective", "boundary", "head_ref", "base_ref", "safe_merge_state"):
            _require(_string(pr[field]), "empty PR field: " + field)
        _require(pr["head_ref"] != pr["base_ref"], "same PR head/base")
        ref = (pr["repository_ref"], pr["head_ref"])
        _require(ref not in head_refs, "duplicate planned PR head")
        head_refs.add(ref)
        conditional = pr.get("conditional_base_refs", [])
        _require(_strings(conditional)
                 and len(set(conditional)) == len(conditional)
                 and pr["head_ref"] not in conditional and pr["base_ref"] not in conditional,
                 "invalid conditional PR base")
        if conditional:
            conditions = pr.get("conditional_base_conditions")
            _require(isinstance(conditions, dict) and set(conditions) == set(conditional)
                     and all(_string(v) for v in conditions.values()),
                     "conditional PR base needs approved conditions")
        _require(isinstance(pr["verification"], list) and bool(pr["verification"])
                 and all(_string(v) for v in pr["verification"]), "missing PR checks")
        ids = pr["intention_refs"]
        _require(isinstance(ids, list) and bool(ids) and all(_string(i) for i in ids),
                 "missing PR intentions")
        for i in ids:
            _require(i in ig and i not in membership, "invalid PR intention mapping")
            _require(by_id[i]["repository_ref"] == pr["repository_ref"],
                     "cross-repository PR intention")
            membership[i] = pr["id"]
    if pg:
        _require(set(membership) == set(ig), "unassigned intentions")
        _require(not execution.get("no_pr_reason"), "contradictory PR strategy")
        for pr in prs:
            frontier = list(pg[pr["id"]])
            ancestors = set()
            while frontier:
                dep = frontier.pop()
                if dep not in ancestors:
                    ancestors.add(dep)
                    frontier.extend(pg[dep])
            for other in prs:
                if (other["repository_ref"] == pr["repository_ref"]
                        and other["head_ref"] == pr["base_ref"]):
                    _require(other["id"] in ancestors, "undeclared stacked PR base dependency")
        for i, deps in ig.items():
            allowed = {membership[i]}
            frontier = [membership[i]]
            while frontier:
                for dep in pg[frontier.pop()] - allowed:
                    allowed.add(dep)
                    frontier.append(dep)
            _require(all(membership[d] in allowed for d in deps),
                     "missing cross-PR dependency")
    else:
        _require(_string(execution.get("no_pr_reason")), "no-PR rationale required")
    return digest(plan)


class PlanStore:
    """Private SQLite adapter; no approval is trusted without an external verifier."""

    def __init__(self, path, repositories):
        path = Path(path)
        _require(path.is_absolute() and path.parent.is_dir(), "explicit private directory required")
        _require(path.parent.resolve() == path.parent and not path.is_symlink(),
                 "symlink/alias not allowed")
        _require(path.parent.stat().st_uid == os.getuid()
                 and path.parent.stat().st_mode & 0o077 == 0, "directory must be private")
        _require(all(not path.is_relative_to(Path(r).resolve()) for r in repositories),
                 "store must be outside source repositories")
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            stat = os.fstat(fd)
            _require(stat.st_uid == os.getuid() and stat.st_mode & 0o077 == 0
                     and stat_module.S_ISREG(stat.st_mode) and stat.st_nlink == 1,
                     "store must be owner-only")
        finally:
            os.close(fd)
        self.db = sqlite3.connect(path, isolation_level=None)
        try:
            self.db.execute("PRAGMA foreign_keys=ON")
            self._initialize()
        except BaseException:
            self.db.close()
            raise

    def _initialize(self):
        schema = (
            """CREATE TABLE plans (
                id TEXT, version INTEGER, digest TEXT NOT NULL, payload TEXT NOT NULL,
                PRIMARY KEY (id, version))""",
            """CREATE TABLE events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT, version INTEGER,
                kind TEXT NOT NULL, evidence TEXT NOT NULL,
                FOREIGN KEY (id, version) REFERENCES plans(id, version))""",
        )
        application_id = 0x4154504C  # ATPL

        def objects(db):
            return dict(db.execute("SELECT name, sql FROM sqlite_master "
                                   "WHERE name NOT LIKE 'sqlite_%'"))

        expected_db = sqlite3.connect(":memory:")
        try:
            for statement in schema:
                expected_db.execute(statement)
            expected = objects(expected_db)
        finally:
            expected_db.close()
        with self._transaction():
            app = self.db.execute("PRAGMA application_id").fetchone()[0]
            version = self.db.execute("PRAGMA user_version").fetchone()[0]
            actual = objects(self.db)
            if not actual and app == 0 and version == 0:
                for statement in schema:
                    self.db.execute(statement)
                self.db.execute("PRAGMA application_id=1096044620")
                self.db.execute("PRAGMA user_version=1")
            else:
                _require(app == application_id and version == 1 and actual == expected,
                         "incompatible plan database; use a separate private store")

    def close(self):
        self.db.close()

    @contextmanager
    def _transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self.db.rollback()
            raise
        else:
            self.db.commit()

    def propose(self, plan):
        d = validate(plan)
        key = (plan["plan_id"], plan["plan_version"])
        with self._transaction():
            latest = self.db.execute("SELECT MAX(version) FROM plans WHERE id=?",
                                     (key[0],)).fetchone()[0] or 0
            _require(key[1] == latest + 1, "version conflict")
            self.db.execute("INSERT INTO plans VALUES (?,?,?,?)",
                            (*key, d, canonical(plan).decode("utf-8")))
        return d

    def load(self, plan_id, version):
        row = self.db.execute("SELECT digest,payload FROM plans WHERE id=? AND version=?",
                              (plan_id, version)).fetchone()
        _require(row is not None, "plan not found")
        plan = json.loads(row[1])
        _require(plan.get("plan_id") == plan_id and plan.get("plan_version") == version
                 and validate(plan) == row[0], "plan integrity failure")
        return plan, row[0]

    def events(self, plan_id, version):
        return [(kind, json.loads(evidence)) for kind, evidence in self.db.execute(
            "SELECT kind,evidence FROM events WHERE id=? AND version=? ORDER BY seq",
            (plan_id, version))]

    def _append(self, plan_id, version, kind, evidence):
        self.db.execute("INSERT INTO events(id,version,kind,evidence) VALUES (?,?,?,?)",
                        (plan_id, version, kind, canonical(evidence).decode("utf-8")))

    def record_decision(self, plan_id, version, event, verify):
        """verify(event) must authenticate channel, actor and chronological presentation."""
        with self._transaction():
            _, d = self.load(plan_id, version)
            _require(isinstance(event, dict) and event.get("plan_id") == plan_id
                     and event.get("version") == version and event.get("digest") == d
                     and event.get("decision") in ("approved", "rejected", "revoked")
                     and _string(event.get("presentation_ref"))
                     and _string(event.get("approval_ref")) and _string(event.get("authority"))
                     and verify(event) is True, "unverified authority/presentation")
            decisions = [e for kind, e in self.events(plan_id, version) if kind == "decision"]
            previous = decisions[-1]["decision"] if decisions else None
            _require((previous is None and event["decision"] in ("approved", "rejected"))
                     or (previous == "approved" and event["decision"] == "revoked"),
                     "invalid or replayed approval transition; revise the plan")
            _require(all(e["approval_ref"] != event["approval_ref"] for e in decisions),
                     "replayed decision evidence")
            self._append(plan_id, version, "decision", event)

    def require_approved(self, plan_id, version, verify):
        plan, d = self.load(plan_id, version)
        latest = self.db.execute("SELECT MAX(version) FROM plans WHERE id=?",
                                 (plan_id,)).fetchone()[0]
        _require(latest == version, "superseded version")
        decisions = [e for kind, e in self.events(plan_id, version) if kind == "decision"]
        _require(bool(decisions), "approval missing")
        event = decisions[-1]
        _require(event.get("decision") == "approved" and event.get("digest") == d
                 and event.get("plan_id") == plan_id and event.get("version") == version
                 and verify(event) is True, "approval invalid/revoked")
        return plan, d

    def record_observation(self, plan_id, version, kind, evidence, verify):
        """Append authenticated observed evidence, not an authorization or replay."""
        _require(kind in ("start", "verification", "commit", "carry-forward", "pr", "deviation", "blocked"),
                 "unknown observation")
        with self._transaction():
            _, d = self.load(plan_id, version)
            _require(isinstance(evidence, dict) and evidence.get("plan_id") == plan_id
                     and evidence.get("version") == version and evidence.get("digest") == d
                     and _string(evidence.get("evidence_ref")) and verify(evidence) is True,
                     "unverified observation")
            self._append(plan_id, version, kind, evidence)
