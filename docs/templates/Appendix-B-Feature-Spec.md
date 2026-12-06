# Appendix B — Feature Spec: {{SPEC_ID}} — {{TITLE}}

| Field | Value |
| :--- | :--- |
| **Spec ID / title \*** | `{{SPEC_ID}} — {{TITLE}}` |
| **Status \*** | `Draft` |
| **Version \*** | `1.0` |
| **Intake ID \*** | `INT-###` |
| **Author / product owner \*** | `Author: [Name/Agent]; Product owner: [Name]` |
| **Problem and goal \*** | `[One paragraph: the problem and the outcome true when shipped]` |
| **Users / actors \*** | `[Primary users and affected systems/teams]` |
| **Scope \*** | `[Explicit list of what is included]` |
| **Non-scope \*** | `[Explicit list of exclusions to prevent scope creep]` |
| **User flow \*** | `[1. Main flow steps -> Alternate & error flows]` |
| **Functional requirements \*** | `FR1: ...` |
| **Acceptance criteria \*** | `AC1: ... (See Appendix C)` |
| **Edge and negative cases \*** | `[Invalid inputs, expiry, concurrency, dependency failures]` |
| **Non-functional requirements** | `[Performance, latency, accessibility, compliance]` |
| **Threat Model & Data Flow Boundary \*** | `[Trust boundaries, sensitive data flows, abuse cases — mandatory Tier 1/2]` |
| **Security Fitness Functions** | `[SEC-FF-## invariants enforced before Gate 2]` |
| **Dependencies** | `[Upstream/downstream services and state]` |
| **Feature area \*** | `[area slug → docs/behaviour/<area>.md]` |
| **ADRs touched \*** | `ADR-0001` |
| **Interface Contracts** | `[List contract file paths, e.g. contracts/api.openapi.yaml — versioned OpenAPI / AsyncAPI / GraphQL / Avro schemas]` |
| **Context Manifest & Token Budget \*** | `[Target file globs, ADRs, contracts | Max token ceiling]` |
| **Domain Overlay Profile** | `[None / Data-Pipeline / DORA-Resilience / Vendor-Drop]` |
| **Max Agent Retry Budget \*** | `[2 cycles (Tier 1) | 3 cycles (Tier 2/3)]` |
| **GRC Addendum ID** | `GRC-{{SPEC_ID}}` |
| **Test plan \*** | `TP-{{SPEC_ID}}` |
| **Rollout notes** | `[Feature flag name, TTL date, migration notes]` |
| **Amendment history \*** | `1.0 — {{DATE}} — Initial draft` |
