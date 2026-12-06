# Appendix D — Test Plan: TP-{{SPEC_ID}}

Tagging rule: every test covering a criterion carries the tag `{{SPEC_ID}}-AC#` (name, docstring or comment); `cl-sdd trace {{SPEC_ID}}` fails on untagged criteria.

| Field | Value |
| :--- | :--- |
| **Test plan ID / spec \*** | `TP-{{SPEC_ID}}` (links to `{{SPEC_ID}}`) |
| **Feature area \*** | `[Product / Domain Area]` |
| **Criteria covered \*** | `AC1–AC#` |
| **Unit tests \*** | `[UNIT-## — behaviour & boundary values — AC#]` |
| **Integration tests \*** | `[INT-## — components & contracts — AC#]` |
| **E2E tests \*** | `[E2E-## — full user journey on seeded data — AC#]` |
| **Edge cases \*** | `[Concurrency, empty/max states, interrupted flows — AC#]` |
| **Negative cases \*** | `[Invalid inputs, authz failures, dependency timeouts — AC#]` |
| **Adversarial tests (verifier)** | `[Leave blank for Blind Verifier at VERIFY]` |
| **Test data \*** | `[Synthetic seed dataset SEED-## and reset command]` |
| **Environments / suites \*** | `Unit -> fast suite; Integration -> integration suite; E2E -> E2E suite` |
| **Entry into the bed \*** | `[Date & suite path committed]` |
