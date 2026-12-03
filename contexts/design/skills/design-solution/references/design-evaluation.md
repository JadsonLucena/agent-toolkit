# Proportionate design evaluation

Synthesis proposes a solution; evaluation attempts to disprove its adequacy; human approval authorizes a later execution baseline. None substitutes for the others. For a local reversible change, a concise source-backed check of relevant behavior and compatibility is sufficient. For material choices, examine alternative designs, feasibility, obligations, mechanisms, static/dynamic consistency, counterexamples and failure/recovery scenarios.

1. Freeze the proposed technical decision and relevant authoritative baseline for the evaluation; identify material concerns and plausible disconfirming conditions.
2. Inspect applicable existing architecture/code, consumer contracts, source constraints, data/state invariants, failure modes and quality scenarios. Trace obligations to mechanisms and checks; look for gaps, unsupported assumptions or unnecessary components. Analyze risky interleavings and intermediate migration states where relevant.
3. Record actual source observations, contrary evidence and reasoning. If an experiment or prototype is necessary, identify its scope, acceptance criterion and required authority; do not execute unauthorized writes or claim an unexecuted probe succeeded.
4. Disposition: supported for this bounded slice, needs revision, needs clarification or blocked. Distinguish residual nonblocking uncertainty from material unknowns; return technical issues to Design and business ambiguities to Requirements. Re-evaluate changed decisions under a bounded evidence-driven loop.
5. A separate observed critique may be requested for consequential or hard-to-reverse choices under the existing design critique pilot. Preserve original proposal and separate findings; do not infer independence from role labels or claim a Code Review verdict. No mandatory additional reviewer for low-risk work.

Background: SEI ATAM (scenarios, risks and trade-offs), SWEBOK Software Design quality analysis and evaluation, and NASA Software Engineering Handbook design guidance. This is lightweight contextual guidance, not a claim of formal conformance.
