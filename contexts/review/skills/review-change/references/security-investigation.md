# Security Investigation — Conditional Review Reference

Use for a security-relevant changed behavior or reachable dependent surface. This is a **native, provider-neutral falsification aid**, not a mandatory checklist, new gate, or standalone audit. The Security Reviewer owns adversarial investigation; `contexts/review/rules/code-review.md` owns risk, findings, and verdict policy. Investigate only categories supported by the frozen change, its affected consumers, and plausible exposure.

## Shared investigation method

Actually load and apply [the canonical Security investigation reference](../../../../security/skills/investigate-vulnerability/references/investigation-method.md) for the applicable threat paths and counterevidence. The shared procedure is knowledge consultation, not invocation of the Security Engineer or its standalone assessment. Preserve Review's frozen target, scope, read-only boundary, independent investigation and existing specialist evidence. Treat a missing pattern or unverified external control as a hypothesis, not a confirmed finding.

## Reference selection and scope

- For applicable **web/API assurance**, consult [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/tree/v5.0.0) by **version and specific requirement ID** where the requirement applies. ASVS is a verification reference, not an automatic universal merge gate or mandatory L3 assessment.
- Use [OWASP Secure Code Review](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html) for investigation practice, [OWASP API Security Top 10:2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) for relevant API abuse classes, and [MITRE CWE](https://cwe.mitre.org/) to classify a demonstrated weakness. The OWASP Top 10 is not a complete test checklist.
- [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) informs lifecycle governance; it does not itself demonstrate that a code-level security property is satisfied.
- A project's accepted requirements, threat model, configuration, and deployed control evidence may be necessary. Preserve source authority; never invent a requirement, external mitigation, compliance certification, or threat model.
- External `optional_helpers.security_audit` references are **additional advisory context only**. Absence or irrelevance cannot skip this native investigation. Never execute the external skill's full audit from Code Review.

## Decision and reporting

Use the shared severity, likelihood, confidence, `confirmed/supported/unverified/refuted`, blocker and source-falsification policy. When a material high-impact precondition remains inaccessible, document it for the Lead rather than asserting a confirmed vulnerability or a clean security assessment. No individual specialist issues PASS/FAIL.
