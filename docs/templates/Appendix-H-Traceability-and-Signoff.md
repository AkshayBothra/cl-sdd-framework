# Appendix H — Traceability Matrix & Gate Sign-Off Log ({{SPEC_ID}})

## H.1 Traceability Matrix (All 6 Cells Required Before Gate 3)

| Criterion | Test(s) | Code / Change | Verification Result | ADR(s) | Regulatory Control ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `{{SPEC_ID}} AC1` | `[Test IDs]` | `[Commit / PR]` | `[Pass/Fail + VR ID]` | `ADR-0001` | `[Control ID or N/A]` |

## H.2 Gate Sign-Off Log (Never Sign Retroactively)

H.2 is a generated view: run `cl-sdd gates {{SPEC_ID}}` for the current gate status; sign-offs below are recorded, never back-dated.

| Spec / Release | Gate | Decision | Signer | Date | Evidence Reference | Immutable Attestation Hash |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `{{SPEC_ID}}` | `Gate 1 — Spec` | `Pending` | `[Product Owner]` | `{{DATE}}` | `Spec v1.0; App. C` | `[OIDC / SLSA Digest]` |
| `{{SPEC_ID}}` | `Gate 2 — Build` | `Pending` | `[Tech Reviewer]` | `{{DATE}}` | `PR #; fast + integration suites` | `[OIDC / SLSA Digest]` |
| `{{SPEC_ID}}` | `Gate 3 — Verify` | `Pending` | `[Tech Reviewer]` | `{{DATE}}` | `VR-{{SPEC_ID}}` | `[OIDC / SLSA Digest]` |
| `{{SPEC_ID}}` | `Gate 4 — Accept` | `Pending` | `[Product Owner]` | `{{DATE}}` | `Live acceptance` | `[OIDC / SLSA Digest]` |
| `REL-{{DATE}}` | `Gate 5 — Release` | `Pending` | `[Product Owner]` | `{{DATE}}` | `App. I; CAB Bundle` | `[OIDC / SLSA Digest]` |
