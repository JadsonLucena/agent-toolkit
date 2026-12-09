# Claude Code — Plan presentation

This optional host reference applies only to Claude Code. Follow the [portable contract](../../contracts/design-plan.md#host-plan-presentation-and-approval); current session tools and loaded instructions take precedence.

Use the native Plan mode and its exposed plan proposal/approval mechanism when available. Present the full six-dimension plan with plan_id, plan_version and content digest in the human-visible proposal. Use the host's human approval of that proposal to proceed only when trusted session evidence binds the event to the exact artifact and digest. Reconcile identity and payload after leaving Plan mode or resuming in another session. Merely exiting a mode, granting a tool permission or writing a plan does not prove approval.

If native presentation fails or approval binding is missing, apply the contract's stop/reconciliation requirements; only absence of the native surface permits the accessible Markdown fallback. No fixed storage path or undocumented tool is assumed. Approval does not broaden Git or remote-operation permissions.

Primary source: [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works). Availability varies by session and host version; the toolkit does not claim native event interception.
