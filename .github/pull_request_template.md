## Summary

<!-- What does this pull request change, and why? One spec = one pull request. -->

## Linked spec / issue

<!-- The issue number and the SPEC-### a maintainer attached to it. -->
<!-- Gate 2: put chore/adopt-cl-sdd in the PR title (see CONTRIBUTING.md). -->

## Type of change

- [ ] Framework documentation (`docs/framework/`)
- [ ] Template (Appendix A–P)
- [ ] `cl-sdd` tool (`tools/cl_sdd/`, `prompts/`)
- [ ] Script (`scripts/`)
- [ ] CI workflow (`.github/workflows/`)
- [ ] Agent rules (`rules/cl-sdd-rules.md`, regenerated with `cl-sdd sync-rules`) / commands (`.claude/`)
- [ ] Example (`examples/`)
- [ ] Chore / repository hygiene

## Testing

<!-- What did you run, and what was the result? For example: `python -m pytest tools/tests -q` — pass. -->

## Checklist

- [ ] This PR implements one spec only, and the spec is linked above
- [ ] Framework doc and templates were updated together where the change affects both
- [ ] Checks were run (tool tests, `cl-sdd sync-rules --check`, fast / integration / e2e as relevant)
- [ ] No secrets, real credentials, or real personal data are included
- [ ] Template field names and `{{placeholders}}` are unchanged, unless the spec says otherwise
- [ ] I understand my contribution is licensed under the repository's dual license (CC BY 4.0 for prose, Apache 2.0 for everything else — see NOTICE)
