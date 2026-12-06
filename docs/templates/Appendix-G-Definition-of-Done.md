# Appendix G — Definition of Done Checklists ({{SPEC_ID}})

## G.1 Story Done (Inventory — Not Yet Shipped Value)
- [ ] Every acceptance criterion is implemented and mapped in `Appendix H.1`.
- [ ] Builder tests for every criterion are committed to the test bed; Tier 1 and Tier 2 suites are green.
- [ ] Independent verification passed (`Gate 3`) with evidence attached per criterion.
- [ ] No open severity-1 or severity-2 defect against this spec.
- [ ] Any deviation from the spec was handled by an approved amendment (`Appendix K`).
- [ ] Policy-as-Code scans (`SAST`, `DAST`, `Secrets`, `SBOM`, `IaC`), Security Fitness Functions, and `AgBOM` digest verification passed (Tier 1/2).

## G.2 Feature Done
- [ ] All `G.1` items complete.
- [ ] Product owner accepted the real feature live against every criterion (`Gate 4` signed).
- [ ] User-facing documentation updated.
- [ ] Changelog entry drafted (`Appendix N`).
- [ ] Referenced ADRs confirmed current; any new significant decision recorded as an ADR.

## G.3 Release Done (Counts as Shipped Value)
- [ ] All `G.2` items complete for every spec in the release.
- [ ] Release gate passed and signed (`Gate 5`) before go-live; full Tier 3 E2E regression suite green.
- [ ] Rollback tested; monitoring and alerts live; staged rollout completed per agreed criteria.
- [ ] Observation window completed; `Appendix L` closed with no unresolved severity-1/2 issue.
- [ ] Anything surfaced in observation converted into backlog entries, bug specs, or amendments.
- [ ] Automated CAB Evidence Bundle archived (Tier 1/2) and Feature-Flag TTL / Cleanup Spec scheduled (if flagged).
