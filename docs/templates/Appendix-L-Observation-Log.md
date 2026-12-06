# Appendix L — Post-Release Observation Log (REL-{{DATE}})

| Field | Value |
| :--- | :--- |
| **Release ID / window \*** | `REL-{{DATE}} — [Start timestamp] to [End timestamp]` |
| **Owner \*** | `[Named Release Owner]` |
| **Signals watched \*** | `[Error rates, latency, business KPIs, support tags]` |
| **Baseline** | `[Pre-release baseline values]` |
| **Rollout decision record** | `[Canary % expansions and evidence]` |
| **Active CVE / Runtime Containment Actions** | `[Kill switches, WAF virtual patches, OIDC revocations, or None]` |
| **Close-out verdict \*** | `[Closed clean / Closed with entries — Sev-1/2 status]` |
| **Closed by / date \*** | `[Release Owner & Product Owner] — {{DATE}}` |

## L.1 Observations

| When | Signal / Source | Observation | Action Taken / Entry Created |
| :--- | :--- | :--- | :--- |
| `{{DATE}}` | `[Monitoring / Support]` | `[Observed metric or event]` | `[INT-### / BUG-### / No action — reason]` |
