# Solution design modeling

Choose views to answer a material stakeholder concern, not to fill a template. Architectural design allocates responsibilities across components, ownership, interfaces, dependencies, deployment and significant quality constraints. Detailed design refines interactions, contracts, algorithms, state, data structures and failure behavior inside the affected boundary. Use existing architecture and the lowest sufficient level. Keep logical domain, physical persistence and API representations distinct.

| Concern | Candidate representation |
|---|---|
| Scope, ownership, dependencies | Context/container/component view, C4 or UML component diagram |
| Internal collaboration and contracts | Class/interface view, structured description |
| Ordering, retries, exceptions and concurrency | Sequence or activity diagram, explicit timing/transaction boundaries |
| Lifecycle and invariants | State machine with events, guards, terminal/invalid transitions and side effects |
| Data identity, integrity and relationships | ERD/MER, schema or constraint description |
| Public interfaces and consumers | OpenAPI/AsyncAPI or project-native contracts |
| Algorithms, branching, policy realization | Pseudocode or decision table |
| Trust and data flow | Data flow diagram, trust boundaries and threat analysis |

Apply the shared [representation and retrieval principles](../../../../../ARCHITECTURE.md#minimal-living-documentation). Use prose for simple decisions and Mermaid where it can faithfully express the relevant model; prefer a diagram to a list when relations, guards or alternative paths are material. Complement it with text for obligations the diagram cannot express; preserve native notation when required. Do not require every representation, duplicate canonical specs, or treat a diagram as proof. Relate each view to the concern, source revision and decision. Check consistency between views, including data ownership, state transitions, authorization, transaction boundaries and failure handling. A happy-path sequence alone is insufficient for material concurrency or irreversible effects.

Preserve material obligation -> decision -> mechanism/responsibility -> verification linkage; account for both uncovered obligations and unsupported complexity. Refer to authoritative long-lived design descriptions or identify maintenance needs without editing them under read-only authority.

Background: SWEBOK v4 (Software Architecture and Software Design); ISO/IEC/IEEE 42010:2022 (architecture description and views); OMG UML 2.5.1. These inform selection, not mandatory notation or formal standards compliance.
