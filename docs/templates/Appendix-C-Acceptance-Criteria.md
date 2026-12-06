# Appendix C — Acceptance Criteria Checklist ({{SPEC_ID}})

## C.1 Quality Bar (Every Criterion Must Pass All 6)
- [ ] **Observable:** Describes behaviour someone can see, measure, or query.
- [ ] **Pass/fail:** A blind verifier can mark pass or fail without guesswork.
- [ ] **Single behaviour:** Tests one thing (split compound "and" criteria).
- [ ] **No solution language:** States *what* must be true, not *how* to implement it.
- [ ] **No vague qualifiers:** No unquantified "fast", "easy", "secure", or "robust".
- [ ] **Includes failure case:** Specifies behaviour on invalid input, expiry, or failure.

## C.2 Per-Criterion Record

Criterion IDs are `AC1…`; tests tag them as `{{SPEC_ID}}-AC1` (e.g. in a test name, docstring or comment) so `cl-sdd trace` can find them.

| Criterion ID \* | Criterion Statement (Given / When / Then) \* | Criterion Type \* | Testable? (Y/N) \* | Test(s) Covering It \* | Verified Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AC1` | `Given [...], When [...], Then [...]` | `Deterministic` | `Y` | `[UNIT/INT/E2E ID]` | `[Pending Gate 3]` |
