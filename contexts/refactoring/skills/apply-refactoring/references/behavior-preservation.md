# Behavior Preservation and Legacy Displacement — Conditional Reference

Use for material structural, preparatory or legacy work. Apply the Refactoring Rule and the authorized outer Implementation lifecycle.

## Preservation boundary

Determine actual callers and affected consumers, current accepted requirements and characterization targets. Record representative baseline coverage and its limits before structural edits; the outer Implementation lifecycle selects or obtains authorized tests using Testing's criteria. Preserve observed behavior without elevating known defects to accepted semantics. Preserve where applicable:

- preconditions, postconditions, invariants and substitution guarantees;
- return values, exceptions, data writes, event/API/schema contracts, ordering and timing guarantees;
- transactional integrity, concurrent behavior, retry/idempotency rules and recovery;
- external effects, including duplicate payment, message or notification prevention.

Current behavior may include defects. Capture it as observed without silently declaring it correct business policy; separate an explicitly authorized fix from structural work.

## Legacy and migration choices

Use Feathers-style seams and characterization when coupling prevents controlled testing. For larger replacements, select strategy with Design: Branch by Abstraction for internal implementation substitution, Parallel Change for API/schema compatibility, Strangler Fig for incremental capability displacement. Differential/shadow comparison must suppress irreversible external effects; routing rollback alone does not reverse durable data.

Foundations: Fowler (*Refactoring*, 2018), Feathers (*Working Effectively with Legacy Code*, 2004), Meyer (Design by Contract), Ousterhout (*A Philosophy of Software Design*, 2021), Kerievsky (*Refactoring to Patterns*, 2004).