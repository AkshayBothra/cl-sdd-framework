# Contributing to CL-SDD

Thank you for helping improve the Closed-Loop Spec-Driven Development framework. This repository is the home of CL-SDD v1.3: the framework guide, the copy-ready templates (Appendices A–O), the agent rule packs, the CI gates, and the helper scripts. Contributions of every size are welcome, from a typo fix to a new template.

Please read the framework first: [`docs/framework/closed-loop-spec-driven-development-framework-v1.3.md`](docs/framework/closed-loop-spec-driven-development-framework-v1.3.md).

## Ways to contribute

- **Report a bug** — something in the framework, templates, scripts, or CI does not work as documented. Use the bug report template.
- **Propose a framework change** — a new or changed rule, gate, template, or workflow. Use the feature request template.
- **Improve the docs** — clearer wording, better examples, a worked example. Docs-only changes are very welcome.
- **Add a worked example** — a completed spec run end to end through all five gates, with filled artifacts, in `examples/`.
- **Fix a typo or broken link** — small, fast, appreciated.

## Ground rules — the spec-first rule

CL-SDD practices what it preaches. The framework's first principle (P1) is *the spec is the contract*, and it applies to this repository too:

- **Framework, template, script, CI, or command changes need a `SPEC-###`.** Open an issue first describing the change; a maintainer will attach a `SPEC-###` (or point you at an existing one). One spec = one pull request.
- **The CI enforces this.** Gate 2 fails any pull request whose title or branch does not reference a `SPEC-###` or `SEC-HOTFIX-###` (see `.github/workflows/cl-sdd-gates.yml`). So even a typo fix needs a `SPEC-###` in the PR title or branch name — ask for one in the issue and a maintainer will provide it. Do not invent a spec number yourself.
- **Keep templates copy-ready.** Do not rename template fields or change placeholder conventions (`{{PLACEHOLDER}}`) without a spec that says so — downstream teams copy these verbatim.
- **Never commit secrets, real credentials, or real personal data** — in code, fixtures, logs, or examples. Use synthetic seed data only. This is a framework rule (P-framework, OWASP ASI), not just good manners.
- **Do not weaken tests or assertions** without an approved spec amendment (Appendix K).

## Pull request process

1. Fork the repository and branch from `main`. Name the branch `SPEC-###-short-name`, for example `SPEC-042-contributing-guide`.
2. Make focused changes — one spec, one pull request. If a change touches both the framework doc and a template, update both together.
3. Run the test suites before submitting: `./scripts/run-suite.sh fast`, then `integration` and `e2e` where relevant. (Suites with no test files yet are skipped, not failed.)
4. Fill in the pull request template, including the linked spec or issue and what you tested.
5. CI must pass (Gates 2, 3, and 5). A maintainer will review. Framework releases record human sign-off in the Traceability Matrix & Gate Sign-Off Log (Appendix H) — that part is not automated and not something contributors need to do.

## Style

- Markdown, with clear headings and short paragraphs. Keep the framework's voice: direct, prescriptive, no filler.
- Keep the enterprise addendum (Section 14) and the minimum-viable core (Section 12) consistent with each other — a change to one usually needs a matching note in the other.
- Use American English spelling, matching the existing docs.

## License

By contributing, you agree that your contribution is licensed under the same dual license as the repository (see [`NOTICE`](NOTICE)):

- Framework prose (`docs/framework/`, `README.md`, this file): **CC BY 4.0** — credit to Akshay Bothra, with a note of any changes.
- Everything else (templates, scripts, CI workflows, agent rule packs, config): **Apache License 2.0**.

## Code of Conduct

Be respectful and constructive — see [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). The maintainer enforces it.

## Questions

Not sure whether something is a bug, a proposal, or a question? Open an issue and say so. That is always the right first step.
