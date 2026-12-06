# Appendix O — Enterprise Governance, Risk & Compliance (GRC) Addendum: GRC-{{SPEC_ID}}

| Field | Value |
| :--- | :--- |
| **GRC Record ID / Spec \*** | `GRC-{{SPEC_ID}}` (links to `{{SPEC_ID}} v1.0`) |
| **Risk Tier \*** | `{{RISK_TIER}}` |
| **Work Classification \*** | `{{WORK_TYPE}}` |
| **Data & Regulatory Scope \*** | `[Public / Internal / PII / PCI / PHI; SOC 2, PCI-DSS, HIPAA, DORA, EU AI Act]` |
| **Regulatory Control Mapping** | `[Control IDs (SOC2, PCI, OWASP Top 10 for Agentic Applications 2026 ASI01–ASI10, NIST SP 800-53 AC-6/SC-7/SI-4, SLSA L3) -> AC#]` |
| **Interface Contracts Touched** | `[Versioned OpenAPI / AsyncAPI / Schema artifacts]` |
| **Fitness Functions Enforced** | `[FF-## and SEC-FF-## checks executed in test bed]` |
| **Policy-as-Code Gate Results \*** | `SAST: Pass; DAST: Pass; Secrets: Pass; SBOM/License: Pass; IaC: Pass` |
| **Agent Provenance & Isolation \*** | `Builder: [model + prompt sha + sandbox]; Verifier: [model + prompt sha + blind sandbox]; Cycles: X of Y max` |
| **AgBOM & Sandbox Containment Digest \*** | `AgBOM sha256:[digest] | MicroVM + default-deny egress verified` |
| **CapEx / OpEx Accounting Boundary** | `[Cost Center] | CapEx Start (Gate 1): [ISO-8601] | In-Service (Gate 5): [ISO-8601]` |
| **Cryptographic Provenance Bundle \*** | `sha256:[SLSA/OIDC attestation digest stored in WORM bucket]` |
| **Compliance / Risk Signer & Date** | `Gate 1: [InfoSec/Compliance Lead] — {{DATE}} | Gate 5: [Name] — {{DATE}}` |
