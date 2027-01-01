# EngCraft — Repository instructions

These instructions apply to agents maintaining this repository, not to agents in repositories that consume EngCraft.

## Find the owning source

- For changes to agent decisions, delegation or recovery, apply [progressive autonomy](ARCHITECTURE.md#progressive-autonomy) to the affected paths, including direct entry and resume.
- Identify the affected context and inspect the actual scope before editing. Distinguish observed facts, assumptions and unresolved questions.
- For ownership, dependency or composition changes, consult the relevant sections of [ARCHITECTURE.md](ARCHITECTURE.md). For editorial changes, consult the contribution guidance in [CONTRIBUTING.md](CONTRIBUTING.md).
- Read the affected canonical artifacts and their applicable dependencies; respect each owner's authority. Do not require a full repository or architecture-document read for every task.
- Keep policy, procedure, invocation, specialist responsibility and evidence semantics in their respective Rule, Skill, Command, Agent and Contract. Preserve material guarantees across handoffs and direct entry points.
- Update [the canonical inventory](docs/artifact-inventory.md), applicable references, manifests and tests when changing public capabilities. Keep adapters optional and preserve unrelated edits. Do not silently change upstream requirements, contract semantics, or authorization.

## Verify the change

From the repository root, run structural lint and only the smallest necessary affected test cases (individual test cases before whole files or suites; broaden only when impact cannot be bounded or a closed invalidation trigger fires):

```sh
python3 scripts/engcraft_lint.py
python3 -m unittest discover -s tests -p '<test_module>.py' -k '<TestClass>.<test_case>' -v
```

Run the applicable catalog and integration checks listed in the [CI workflow](.github/workflows/engcraft-validation.yml); the full `python3 -m unittest discover -s tests -v` suite is mandatory in CI rather than as a default local step. For assessment claims, use [evaluation principles](evals/README.md). Distinguish structural validation, behavior observed in a host, and runtime enforcement. Report what actually ran and what remains unverified (including checks left to CI).

Inspect the final diff for unintended scope, broken references, duplicate authority and stale evidence.

## Authorization and Git

Use the applicable Design, Implementation, Git and [pull request rules](contexts/git/rules/pull-request.md) for planned changes and repository operations. Preserve required approval and verification gates. Editing, committing, pushing, remote PR creation, merging, releasing and deploying are distinct operations; do not infer broader authority from a narrower request.
