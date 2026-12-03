# Security Design — Conditional Reference

Use for material security decisions, not as a universal checklist or another review gate. `contexts/design/rules/design.md` owns the policy; `contracts/design-evidence.md` owns the handoff.

## Threat-to-control traceability

* Identify the accepted asset/property, actors, privilege and trust boundaries, data/control flows and reachable entry points. Include service identities, asynchronous processing, dependency and supply-chain boundaries when material. Select a lightweight threat model (e.g. STRIDE as a discovery heuristic) only if it helps uncover actionable threats; preserve counterevidence and existing controls.
* Derive controls from the threatened property and supported policy: scoped authorization at the authoritative boundary, validation and safe output, least privilege, secure default/failure behavior, replay protection, credential/key lifecycle and complementary controls where relevant. Consider revoked authority, partial failures, concurrency and changed trust assumptions; individually plausible controls may not protect the integrated path.
* Assess control assumptions, trade-offs, bypass/failure paths and residual risk. Do not invent user entitlement, regulatory obligations or assurance level. Use [output contracts and data protection](output-contracts-and-data-protection.md) for disclosure and privacy. Use project-approved versions of applicable standards (e.g. OWASP ASVS) as sources, not blanket requirements.
* Record obligation-to-control and intended verification references, authority and missing evidence in Design Evidence. Include allowed and prohibited actions, adversarial/failure scenarios and interaction checks where material. Testing owns executed evidence; Review owns independent falsification. A design proposal or threat-model diagram does not prove enforcement.
