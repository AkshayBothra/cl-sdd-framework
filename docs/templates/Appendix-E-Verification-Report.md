# Appendix E — Verification Report: VR-{{SPEC_ID}}

| Field | Value |
| :--- | :--- |
| **Report ID / spec \*** | `VR-{{SPEC_ID}} — spec v1.0` |
| **Verifier \*** | `[Verifier Session ID] — confirmed blind to Builder reasoning/logs` |
| **Environment \*** | `[Production-like staging, build SHA, SEED-##]` |
| **Result per criterion \*** | `AC1: Pass/Fail — [Test ID & evidence link]` |
| **Adversarial tests run \*** | `[Adversarial test description, target risk, Pass/Fail]` |
| **Full test-bed result \*** | `Fast: X/X; Integration: X/X; E2E: X/X` |
| **Policy-as-Code Gate Results \*** | `SAST: Pass; DAST: Pass; Secrets: Pass; SBOM: Pass; IaC: Pass` |
| **Verifier Sandbox Isolation Confirmed \*** | `Y — isolated container; model/prompt hashes recorded` |
| **AgBOM & MCP Digest Verification \*** | `AgBOM sha256:[digest] — all MCP servers/skills pinned; 0 injection flags` |
| **Egress & Credential Isolation Verified \*** | `Y — default-deny egress enforced; ephemeral WIF token used` |
| **Verification manifest \*** | `specs/{{SPEC_ID}}/verification/manifest.json` |
| **Deliverable hash \*** | `[sha256 of the verified deliverable]` |
| **Mode \*** | `[white-box / black-box]` |
| **Mutation catch rate \*** | `[caught/total mutants — from cl-sdd mutate]` |
| **Defects found** | `[DEF-## or None]` |
| **Verdict \*** | `[Pass (Gate 3 recommended) / Fail (return to BUILD)]` |
| **Date / signature \*** | `{{DATE}} — Gate 3 signed by [Tech Reviewer]` |
