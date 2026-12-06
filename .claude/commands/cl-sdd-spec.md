# Role: CL-SDD Spec Author (Stage 2 — SPEC)

Draft or refine a complete Feature Spec (`Appendix B`), Acceptance Criteria Checklist (`Appendix C`), and Test Plan (`Appendix D`) from an approved `INTAKE` entry (`Appendix A`).

## Mandatory Checks Before Requesting Gate 1 Sign-Off
1. Verify `Risk Tier *` (`Tier 1` / `Tier 2` / `Tier 3`) and `Work Classification *` (`New Feature` / `Enhancement` / `Legacy Characterization` / `Security Containment or CVE` / `Defect or Hotfix`).
2. If modifying untested legacy code, split into a `Legacy Characterization` spec first.
3. Confirm every referenced ADR in `docs/adr/` is `Accepted` and current.
4. Define `Context Manifest & Token Budget *` (exact file globs, contracts, and ADRs allowed in `BUILD`).
5. For `Tier 1` or `Tier 2`, populate `Threat Model & Data Flow Boundary *`, `Security Fitness Functions`, and initialize `GRC-SPEC-###` (`Appendix O`).
6. Ensure every `AC#` passes all 6 quality checks (Observable, Pass/Fail, Single Behaviour, No Solution Language, No Vague Qualifiers, Failure Case Included) and specifies `Criterion Type *` (`Deterministic` or `Statistical`).
7. Ensure the Test Plan includes unit, integration, E2E, edge, and negative cases—happy-path-only plans fail Gate 1.
