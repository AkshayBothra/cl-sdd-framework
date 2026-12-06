# Appendix I — Release Readiness Checklist (REL-{{DATE}})

| Field | Value |
| :--- | :--- |
| **Release ID / contents \*** | `REL-{{DATE}} — {{SPEC_ID}}` |
| **Release window \*** | `[Agreed release window]` |
| **Feature flags** | `[Flag name — default off; owner; mandatory TTL date]` |
| **Tier 3 run reference \*** | `[Green Tier 3 E2E suite run ID]` |
| **CAB Evidence Bundle \*** | `[CAB-REL-{{DATE}} — sha256 digest]` |
| **Rollback rehearsal evidence \*** | `[Staging rehearsal date, method, and recovery time]` |
| **Gate 5 signer / date \*** | `[Product Owner] — {{DATE}}` |

## Pre-Release Verification Checklist
- [ ] Full E2E regression suite (Tier 3) green.
- [ ] All included specs have Gates 1–4 signed in `Appendix H`.
- [ ] Rollback plan written AND rehearsed (flag-off, previous-version redeploy, Expand-and-Contract check).
- [ ] Data migration (if any) tested on production-like data with lock-time check passed.
- [ ] Monitoring and alerts live and test-fired.
- [ ] Staged rollout plan set (first slice, expansion criteria, abort criteria, owner).
- [ ] Changelog / release notes drafted (`Appendix N`).
- [ ] User communication sent or scheduled (if behaviour changes).
- [ ] Observation window scheduled with a named owner (`Appendix L` opened).
- [ ] Known issues listed with severities — zero open Sev-1/2 defects.
- [ ] Automated CAB Evidence Bundle generated and archived (Tier 1/2 releases — `Appendix O`).
