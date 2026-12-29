# Cloudflare Security Audit — approved local guidance

The upstream MIT-licensed [Cloudflare security-audit-skill](https://github.com/cloudflare/security-audit-skill) is bundled by default in `.agents/skills/security-audit/` (a single canonical copy). `skills-lock.json` pins the reviewed upstream commit and the Skills CLI v2 content hash. The upstream license is preserved at `third_party/licenses/cloudflare-security-audit.LICENSE`.

## Distribution and maintenance

- Cursor and Claude plugin manifests both expose `./.agents/skills`. Do not copy another `SKILL.md` into their own skill directories.
- The files are committed: a clone or plugin installation includes the skill without network requests, Node, Skills CLI, or Git submodules at review time.
- To update, review the upstream diff, use `npx skills add cloudflare/security-audit-skill@<approved-commit> --skill security-audit -a cursor -a claude-code -y` in a disposable workspace, then copy the approved canonical files and generated lock, preserving the license. Do not commit generated host links.
- A separate installation may be specified using `--security-audit-root` only when its full contents match the pinned approved hash.

## Read-only integration

`python3 adapters/security-audit/resolve.py --changed-file src/auth/session.py` verifies the local skill and returns applicability hints with status available, unavailable, rejected, or disabled. It does not execute validators, scripts, subagents, installations, network requests, or reviews.

Selection can also use **explicit, allowlisted security topics** supplied by an authorized Security, Design or Review consumer after examining material risks and trust boundaries; for example:
```sh
python3 adapters/security-audit/resolve.py --changed-file src/billing/charge.ts --security-topic business-integrity
python3 adapters/review/run_review.py --repo . --base-branch main --risk-profile R3 --concern security --risk-rationale "$RISK_REASON" --no-isolated-subagents --capability-evidence "$CAPABILITY_EVIDENCE" --security-topic business-integrity --prepare-only --out /tmp/review-context.json
```
The topics `authorization`, `identity`, `business-integrity`, `external-callback`, `privacy`, `secrets-delivery`, `agent-boundary`, `resource-exhaustion`, `client-side`, `memory-safety`, and `mobile-ipc` are **bounded reference hints**. Unrecognized topics are ignored with a diagnostic; they are never treated as authority. The file/concern heuristics remain active, and neither selection path establishes complete security coverage. The caller still owns the actual change-risk assessment. These options are optional and do not alter review scope or the Code Review Lead's verdict.

`adapters/review/prepare_context.py` embeds this result in `optional_helpers.security_audit` after Git inventory preparation. The Security Reviewer reads selected references as **guidance only**; native findings must be independently source-verified. The Code Review Lead retains the single verdict. Failure or irrelevance of this helper does not reduce native coverage.

### Design consumer (guidance only)

During material security design, apply `contexts/design/skills/design-solution/references/security-design.md`. The same resolver supports concept-stage designs without changed files or a frozen Review context. For example, from the trusted installed EngCraft root (not an arbitrary target checkout):

```sh
python3 adapters/security-audit/resolve.py --security-topic authorization --security-topic business-integrity
```

Use only the verified root and relevant `selected_references` when the resolver returns `status=available`, `mode=guidance`. Topics are selected from material assets, threat paths and design decisions; file hints are optional. Record applicable source identity, references, constraints and intended verification in the existing Design Evidence handoff. Do not interpret `review_performed=false` as an incomplete Design or a successful review. On disabled, rejected, unavailable or inaccessible guidance, retain applicable native Design obligations and explicitly report any material evidence gap; do not install, fetch or load an unverified substitute. If native evidence suffices, the missing helper alone does not block readiness.

The upstream full audit workflow requires separate explicit authorization and is not automatically invoked by ordinary Design or Review. Guidance use does not authorize audit phases, vendor script execution, target execution, creation of audit artifacts or delegation outside the owning context.

For material secrets/history analysis, the explicit `secrets-delivery` topic also selects pinned `ATTACK-CLASSES.md`; use only relevant sections and safe evidence inspection. `resource-exhaustion` selects availability guidance. No automatic full audit, history fetch, scanner or target execution follows selection.

## Validation

Run `python3 -m unittest tests.test_security_audit_adapter -v` (or only the affected test cases within it), `python3 scripts/engcraft_lint.py`, and `python3 scripts/claude_plugin_lint.py` locally; CI runs the full `python3 -m unittest discover -s tests -v` suite. These checks verify static packaging and local integrity; they do not establish actual host activation or the security value of model-generated investigations. Real Cursor and Claude plugin pilots remain necessary.

### Cross-context Security consumer (guidance only)

Use the [Security knowledge index](../../contexts/security/skills/assess-security/references/security-knowledge.md) for authorized scoped read-only assessment and threat modeling. The same pinned resolver and allowlisted topics apply; no new external audit execution or adapter is introduced. Review continues to use its frozen prepared context and own independent evidence lifecycle.
