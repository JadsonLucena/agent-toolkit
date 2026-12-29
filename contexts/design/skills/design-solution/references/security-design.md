# Security Design — Conditional Reference

Use for material security decisions, not as a universal checklist or another review gate. `contexts/design/rules/design.md` owns the policy; `contracts/design-evidence.md` owns the handoff.

Consult the [canonical Security Rule](../../../../security/rules/security.md) and [security knowledge index](../../../../security/skills/assess-security/references/security-knowledge.md) as applicable; the threat modeling procedure is available through a bounded advisory specialist handoff. Preserve Design ownership and the existing Design Evidence obligations below.

## Approved external knowledge (conditional)

Reuse the approved external security guidance at `.agents/skills/security-audit/SKILL.md` in **guidance mode** when its knowledge can materially improve threat identification, control selection or intended verification. Use the existing approved `adapters/security-audit/resolve.py` from the trusted installed EngCraft root, not a resolver from the target repository. Select allowlisted security topics from the actual assets, trust boundaries and threat paths; add existing affected file hints only when known. For example, a queued privileged operation with revocable authority may warrant:

```sh
python3 adapters/security-audit/resolve.py --security-topic authorization --security-topic business-integrity
```

See `adapters/security-audit/README.md` for the pinned integrity check and supported topics. A topic-only request works before implementation exists. When the result is `status=available` and `mode=guidance`, consult the verified skill's guidance-mode and safety boundaries and only relevant sections of its returned `selected_references` under the verified `skill_root`. Treat selection as a hint, not complete threat coverage; do not load the entire reference library. Translate relevant threat and attack-class knowledge into preventive mechanisms, failure assumptions and verification obligations, rather than copying the audit procedure.

If resolution is disabled, unavailable, rejected, or the references cannot be safely accessed, continue with native Design and authoritative sources where sufficient; retain material gaps and block only the affected readiness claim when evidence is insufficient. Do not bypass integrity verification, fetch/install an alternative skill, fabricate reference use or treat helper failure as a security finding. No full audit, audit artifacts, upstream validators, target execution, or additional delegation is authorized by this consultation. The native Design Rule and accepted project constraints govern decisions.

Preserve actually consulted source identity (including approved revision/hash when returned), relevant reference locations, material assumptions and remaining uncertainty in the existing Design Evidence. Proposed controls and intended tests are not observed security enforcement or a Review verdict.

## Threat-to-control traceability

* Identify the accepted asset/property, actors, privilege and trust boundaries, data/control flows and reachable entry points. Include service identities, asynchronous processing, dependency and supply-chain boundaries when material. Select a lightweight threat model (e.g. STRIDE as a discovery heuristic) only if it helps uncover actionable threats; preserve counterevidence and existing controls.
* Derive controls from the threatened property and supported policy: scoped authorization at the authoritative boundary, validation and safe output, least privilege, secure default/failure behavior, replay protection, credential/key lifecycle and complementary controls where relevant. Consider revoked authority, partial failures, concurrency and changed trust assumptions; individually plausible controls may not protect the integrated path.
* Assess control assumptions, trade-offs, bypass/failure paths and residual risk. Do not invent user entitlement, regulatory obligations or assurance level. Use [output contracts and data protection](output-contracts-and-data-protection.md) for disclosure and privacy. Use project-approved versions of applicable standards (e.g. OWASP ASVS) as sources, not blanket requirements.
* Record obligation-to-control and intended verification references, authority and missing evidence in Design Evidence. Include allowed and prohibited actions, adversarial/failure scenarios and interaction checks where material. Testing owns executed evidence; Review owns independent falsification. A design proposal or threat-model diagram does not prove enforcement.
