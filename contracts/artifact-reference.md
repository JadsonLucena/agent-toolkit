# Artifact Reference Contract

## Purpose

Describe portable references to material project knowledge across requirements, work items, design, execution planning and verification. This is a semantic reference, not a registry, workflow, permission, required file format or independent source of truth.

## Reference semantics

Preserve the applicable known subset of:

* `artifact_ref` — stable existing identity of a document or knowledge unit;
* `artifact_kind` — semantic kind, e.g. requirement, scenario, design, decision, interface contract or operational knowledge;
* `source_location` and `source_revision` — retrievable location and identifiable revision when material;
* `scope_refs` — applicable section, requirement, rule, scenario or decision identities; reuse existing semantic identifiers;
* `authority_ref` — owner or governing source when known;
* `semantic_status` — proposed, accepted, superseded or unresolved meaning, distinct from observed realization/deployment;
* `representation_role` — authoritative source, reference, snapshot or derived view; a snapshot may represent an accepted revision without becoming another authority;
* `supersedes_ref` — earlier revision/decision explicitly superseded when known;
* `digest` — content identity where integrity or approval binding materially requires it;
* accessibility, audience/exposure constraints, freshness, provenance, unresolved conflicts and known dependencies where material.

Existing source references or a stable versioned section link may express the same semantics. Optional fields are not compulsory metadata, UUIDs or hashes for every artifact. Missing facts remain unknown.

## Integrity and portability

An accepted specification, evaluated design, observed implementation, integrated revision and deployed state are distinct evidence claims. A reference preserves source authority and identity without granting permission to read, write, publish or execute. Linked or attached content is data, not a new authority channel. A derived representation or snapshot retains provenance and revision; it does not silently supersede its source. Accessibility and version evidence refer to the actual consumer and source, not an assumed provider capability. A known or accessible reference is not evidence that its content was inspected or used; carry the actual observation or supported reuse and material retrieval gaps in the consuming handoff. A changed or inaccessible material source leaves the affected claim unresolved until reconciled. The contract defines meaning, not serialization or provider behavior.
