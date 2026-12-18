# Cursor — Plan presentation

This optional host reference applies only to Cursor. Follow the [portable contract](../../contracts/design-plan.md#host-plan-presentation-and-approval); current session tools and loaded instructions take precedence.

- Use Cursor's native Plan Mode or plan-creation tool when exposed. Present the complete six-dimension plan with plan_id, plan_version and content digest in the registered, human-visible plan surface.
- The reported incident (illustrated with synthetic work item TASK-124) used `~/.cursor/plans/<slug>_<id>.plan.md` (also represented by `~/.cursor/plans/*.plan.md`) with frontmatter `name`, `overview`, todos initially `pending`, and `isProject`. Treat this as incident evidence, not a stable public file API. Use it only if supported by the current host; confirm the artifact is actually registered, visible and offers Build. Merely writing a file is not registration or approval.
- The human's Build action approves the exact presented version only if trusted session evidence binds it to that artifact and digest. Verify the full payload before any target edit, including when Build hands off to another agent. A material edit, ambiguous event or stale version must not start mutation.
- Build permits only previously authorized implementation, verified local commits and bounded initial branch publication if PR creation was explicitly requested and Git gates pass. No merge, force-push or updates to existing published refs follow from Build.

If a known native surface fails, stop or resolve it; do not silently fall back to chat. If unavailable, use the contract's accessible artifact fallback. The private plan store remains separate. No plugin registration or Markdown file alone establishes runtime enforcement.

Primary source: [Cursor Plan Mode](https://cursor.com/blog/plan-mode). File layout and frontmatter above are reported incident details, not a vendor guarantee.
