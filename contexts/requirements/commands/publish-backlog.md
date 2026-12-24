---
name: publish-backlog
description: "Preview and publish a ready backlog or work-item artifact/PR associations or acceptance checklists to an external tracker after scope reconciliation and explicit batch approval."
---

# Publish Backlog

## Intent

Prepare a concise pre-publication review for a ready backlog or scoped work-item artifact/PR association or acceptance-checklist handoff and, only after explicit approval of that exact semantic batch, publish the approved operations to an external tracker.

## Invocation

Apply the [model preference](../../../contracts/execution-preference.md) at the root: ask only when a verified applicable native control lacks valid choice, offering session scope only when supported. When no applicable control is verified, keep settings without invented consent. Reuse a verified chat-session choice when applicable; a verified child handoff inherits valid choice or no-override path without re-prompting while valid. This preference does not authorize operations.

Invocation authorizes preparation of the publication preview. It does **not** grant standing permission to mutate the tracker.

A mutation may proceed only after the user or authorized decision-maker explicitly approves the presented Change Publication Preview. That approval covers only the presented semantic mutation batch. A later material change to scope, content, hierarchy, affected items, comments, state transitions, cancellation, deletion, or target requires a new preview and approval.

## Uses

* Rule: `contexts/requirements/rules/requirements.md`
* Rule: `contexts/requirements/rules/backlog.md`
* Rule: `contexts/requirements/rules/publication.md`
* Agent: `contexts/requirements/agents/backlog-planner.md`
* Skill: `contexts/requirements/skills/backlog-publication/SKILL.md`
* Contract: `contracts/requirements.md`
* Contract: `contracts/work-item.md`
* Contract: `contracts/backlog-publication.md`

## Inputs

* Ready backlog/work items and source traceability (including an applicable planning projection under the Work Item Contract), or a scoped artifact/PR association-only or acceptance-checklist handoff under the Backlog Publication Contract.
* Original and Current Change Boundary when available.
* Material scope decisions and discovery classifications.
* Target external tracker/project and existing item state when updating.
* Intended tracker mutation operations and representations under the Backlog Publication Contract, including artifact associations and acceptance-checklist operations when applicable.
* Applicable tracker hierarchy, item taxonomy, and representation conventions.

## Output

Return the Change Publication Preview and authorization state. After an explicitly approved mutation, return verified external effects and identifiers, including material association outcomes and excluded, failed or uncertain effects.

The preview is concise and aggregate-first: objective, boundary delta, work breakdown, delivery/coordination footprint, external mutation summary, then approval. Complete item payloads are shown only when requested or necessary for a safe decision.

## Boundary

* Do not mutate the tracker before the presented batch is explicitly approved.
* Do not reuse authorization from `create-backlog`, `backlog-refinement`, `plan-change`, an earlier publication batch, or a generic request to manage the same issue.
* Do not silently publish material scope that has not survived Original-to-Current Change Boundary reconciliation.
* Do not turn serialization-only provider mechanics into new requirements or unnecessary approval prompts.
* Do not retry an ambiguous external effect until the actual tracker state is reconciled.
* Do not mutate repositories, implementation code, Git state, deployment state, or unrelated external systems.
