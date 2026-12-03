# Quality attribute scenarios

For material nonfunctional constraints or quality risks, move from labels to falsifiable scenarios: identify source of stimulus, stimulus, environment, affected artifact/boundary, expected response and observable response criterion. Trace the scenario to authoritative requirement/constraint or risk, proposed mechanism, competing qualities and planned evidence. Distinguish an accepted target from a proposed technical criterion; never invent an SLO, capacity estimate or security guarantee.

Example (illustrative, not project policy): a supported no-duplicate-charge constraint faces concurrent delivery of the same payment attempt. The affected service and authoritative state boundary must ensure at most one effective charge for the same attempt, including uncertain provider outcomes; propose an idempotency identity, atomic claim and provider reconciliation as applicable. Examine the race and partial failure rather than assuming a local unique index prevents all remote effects. Derive concurrent replay and recovery verification obligations; Testing owns executable evidence.

Assess trade-offs: latency vs consistency, resilience vs resource consumption, availability vs data integrity, simplicity vs evolvability. Use actual constraints, measurement or a supported bounded investigation when needed. Mark missing response thresholds, assumptions and unresolved material risks; stop affected decisions when the missing evidence can change safety or feasibility. Do not require ATAM workshops or numerical measures for trivial work.

Background: SEI Architecture Tradeoff Analysis Method (ATAM) and quality attribute scenario practice; ISO/IEC 25010 quality model. Select only relevant attributes and evidence.
