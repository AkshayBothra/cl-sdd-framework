# Contributing to CL-SDD

Thank you for helping improve the Closed-Loop Spec-Driven Development framework. This repository is the home of CL-SDD v1.4: the framework guide, the copy-ready templates (Appendices A–P), the `cl-sdd` tool (`tools/cl_sdd/`), the agent rule source and the rule packs generated from it, the CI gates, and the helper scripts. Contributions of every size are welcome, from a typo fix to a new template.

Please read the framework first: [`docs/framework/closed-loop-spec-driven-development-framework-v1.4.md`](docs/framework/closed-loop-spec-driven-development-framework-v1.4.md).

## Ways to contribute

- **Report a bug** — something in the framework, templates, scripts, or CI does not work as documented. Use the bug report template.
- **Propose a framework change** — a new or changed rule, gate, template, or workflow. Use the feature request template.
- **Improve the docs** — clearer wording, better examples, a worked example. Docs-only changes are very welcome.
- **Add a worked example** — a completed spec run end to end through all five gates, with filled artifacts, in `examples/`.
- **Fix a typo or broken link** — small, fast, appreciated.

## Ground rules — the spec-first rule

CL-SDD practices what it preaches. The framework's first principle (P1) is *the spec is the contract*, and it applies to this repository too:

- **Framework, template, script, CI, or command changes start with an issue.** Describe the change there; a maintainer will attach a `SPEC-###` (or point you at an existing one). One spec = one pull request. Do not invent a spec number yourself.
- **How the CI checks this repository.** Gate 2 (`cl-sdd ci`, see `.github/workflows/cl-sdd-gates.yml`) fails any pull request whose title or branch names neither a `SPEC-###`/`SEC-HOTFIX-###` that has a `specs/<ID>/` folder in the repository nor `chore/adopt-cl-sdd`. This repository's own specs are not kept in `specs/` yet, so **put `chore/adopt-cl-sdd` in your PR title** and name the issue's `SPEC-###` in the PR description. The framework's tool code is tested by the `CL-SDD tool tests` job, not by Gate 3 (see the README, "Contributing to this repository").
- **Keep templates copy-ready.** Do not rename template fields or change placeholder conventions (`{{PLACEHOLDER}}`) without a spec that says so — downstream teams copy these verbatim.
- **Never commit secrets, real credentials, or real personal data** — in code, fixtures, logs, or examples. Use synthetic seed data only. This is a framework rule (agent rule 1, OWASP ASI03), not just good manners.
- **Do not weaken tests or assertions** without an approved spec amendment (Appendix K).
- **Do not hand-edit `CLAUDE.md`, `AGENTS.md` or `.cursor/rules/cl-sdd.mdc`.** They are generated: edit `rules/cl-sdd-rules.md`, then run `./scripts/cl-sdd sync-rules`.

## Pull request process

1. Fork the repository and branch from `main`. Use a short descriptive branch name, for example `contributing-guide`.
2. Make focused changes — one spec, one pull request. If a change touches both the framework doc and a template, update both together.
3. Run the checks before submitting: `python -m pytest tools/tests -q` if you touched `tools/`, `./scripts/cl-sdd sync-rules --check` if you touched `rules/`, and `./scripts/run-suite.sh fast` (then `integration` and `e2e` where relevant; suites with no test files yet are skipped, not failed). The tool needs Python 3.12 or later.
4. Fill in the pull request template, including the linked spec or issue and what you tested.
5. CI must pass (the tool tests and Gates 2, 3, and 5). A maintainer will review. Framework releases record human sign-off in the Traceability Matrix & Gate Sign-Off Log (Appendix H) — that part is not automated and not something contributors need to do.

## Style

- Markdown, with clear headings and short paragraphs. Keep the framework's voice: direct, prescriptive, no filler.
- Keep the core and profiles (Section 0), adoption (Section 12) and the enterprise addendum (Section 14) consistent with each other — a change to one usually needs a matching note in the others.
- Use American English spelling, matching the existing docs.

## License

By contributing, you agree that your contribution is licensed under the same dual license as the repository (see [`NOTICE`](NOTICE)):

- Framework prose (`docs/framework/`, `README.md`, this file): **CC BY 4.0** — credit to Akshay Bothra, with a note of any changes.
- Everything else (templates, scripts, CI workflows, agent rule packs, config): **Apache License 2.0**.

## Code of Conduct

Be respectful and constructive — see [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). The maintainer enforces it.

## Questions

Not sure whether something is a bug, a proposal, or a question? Open an issue and say so. That is always the right first step.
