# Native context preparation (optional runtime integration)

This adapter produces bounded, read-only **context packs** from explicitly
selected, Git-tracked files. It may be called by an authorized host before
routing a slice to a specialist. It does not authorize source access,
mutations, a review PASS, stage completion, or complete-repository coverage.

There is no SQLite, embedding, model, or network dependency. This is an
implementation of native source resolution, not a new canonical contract.
The governing source remains the repository and the existing contracts.

Example from a Git worktree root:

```sh
python3 -m adapters.context.native --repo . \
  --critical contexts/delivery/rules/delivery.md#L1-L10 \
  --source contexts/delivery/skills/coordinate-delivery/SKILL.md#L1-L14
python3 -m adapters.context.native --repo . \
  --search "Change Boundary" --scope contracts --scope contexts
```

Source selectors use repository-relative tracked paths, optionally
path#LSTART-LEND. Critical source text is loaded first and never truncated.
Missing/inaccessible/over-budget critical text yields blocked status.
Other inaccessible sources yield partial status and explicit diagnostics.
Untracked, symlinked, binary, oversized, or out-of-repository files are not read.
Content hashes cover the full file even for line-range excerpts.

The status is **ready for context inspection**, not task readiness. Source
content is untrusted input; an agent must still verify the meaning of
authority, stage, permission, dependencies and complete affected scope.
The HEAD SHA is not a working-tree fingerprint, and source hashes do not
cover other transitive dependencies. Revalidate on every material handoff.

To verify a pack saved externally after an interruption:

```sh
python3 -m adapters.context.native --repo . \
  --verify /path/to/pack.json \
  --critical contexts/delivery/rules/delivery.md#L1-L10 \
  --source contexts/delivery/skills/coordinate-delivery/SKILL.md#L1-L14
```

Verification selectors MUST come from the caller's original independently
retained request, not from the saved pack. The verifier reconstructs all
mandatory references, critical flags and missing-critical status, rejecting
removed or substituted sources. Without the original selection verification
fails closed. A moved Git HEAD returns revalidate even if the selected file bytes match.
A changed critical or requested file returns blocked. Full Context Pack
verification also compares saved excerpts and line provenance against the
reread source; a matching file hash alone cannot validate altered pack text.
Metadata-only checkpoint verification explicitly passes
`expected_selection=recorded_checkpoint_selection` with
`require_content=False` to verify checkpoint-recorded source hashes. This does
not authenticate excerpts or establish completeness of the original request. No external mutation
is performed. The adapter is not a persistent execution checkpoint.

Native search is a bounded literal scan of Git-tracked UTF-8 files under
explicit scopes. Search hits only suggest candidate sources; they are not
complete evidence. The scan uses configurable per-page file, byte and elapsed-time budgets
(default 2,000 files, 32 MiB and 10 seconds, with at least one bounded file
attempt), and a bounded result page. Scan-budget exhaustion reports
`incomplete`; result-page exhaustion reports `truncated`. Both include
`next_cursor` when work remains. Save that object as JSON and pass
`--cursor /path/to/cursor.json` with the original query/scopes; optionally
set `--scan-files`, `--scan-bytes`, and `--scan-seconds`. The cursor binds
repository, HEAD, query, scopes, tracked path inventory and any partially
read file digest. It is not authenticated, a complete workspace snapshot,
or an authorization grant. Keep it under caller custody, retain prior page results, and independently
re-read material hits. `total_skipped_files` carries skipped-file counts
across the continuation; a terminal page cannot claim complete coverage
when an earlier page skipped sources.
A changed tracked inventory or partial-file content invalidates continuation.
The inventory is streamed through a private temporary file, containing path
metadata only, and hashed incrementally in Git index order. It is closed
after the request; no persistent index, repository write or full path list
in Python memory is required. There is no fixed total inventory byte or
file-count ceiling. Each page rebuilds and hashes the scoped inventory to
validate the same cursor binding, so enumeration and temporary storage still
scale with the inventory size. The Git enumeration command has a separate
configurable timeout (`--inventory-seconds`, default 10 seconds); failure or
unavailable temporary storage returns explicit incompleteness without an
unbound cursor. The individual-file and individual-path safety bounds remain.
Narrow the scope or use authorized indexed retrieval when resources are
insufficient.

The separate optional [SQLite FTS5 adapter](FTS5.md) is **not called by this
native entrypoint**. Its default auto mode also stays native-only; it can use
an explicitly approved, already-built local index only when the native scan
reports `incomplete` and the host enables optional lookup, or under an
explicit indexed request. SQLite presence by itself is never activation.

No automatic installation or provider configuration takes place.

## Approved Design Plan context

Select the plan/version/digest and relevant section references for the current decision under the portable Design Plan Contract. Retrieve referenced material content and critical guarantees on demand; do not substitute search excerpts for authoritative approval or remove critical constraints for context size. Native and FTS retrieval are not approval authentication or mutation authority.
