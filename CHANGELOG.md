# Changelog

All notable changes to the CL-SDD framework and its tooling. The framework document is versioned like a spec: amended deliberately, never silently.

## 1.4 — 2026-12-06

v1.3 described blind verification, traceability and signed gates, but the repository enforced only a spec ID in pull-request titles and the test-suite runs. v1.4 adds tooling that checks the core rules, says plainly what it does not check, and fixes claims that went further than the evidence.

### Breaking: configuration moved from YAML to TOML

- `cl-sdd.config.yaml` is replaced by **`cl-sdd.config.toml`**, read with Python's standard `tomllib` (no hand-written YAML parser). `scripts/run-suite.sh`, the installer and CI read the TOML file.
- The config change alone is not the whole upgrade: v1.3's `scripts/run-suite.sh`, `scripts/new-spec.sh` and workflow read the YAML file, so follow every step below or CI breaks.

### Upgrading from v1.3

The installer **never overwrites an existing file**, so re-running it on a v1.3 repository adds the new files but leaves the v1.3 versions of changed files in place. Upgrade by hand, on a branch named `chore/adopt-cl-sdd` (the adoption route in `cl-sdd ci`; it must not change the deliverable):

1. **Replace** these files with the v1.4 copies (they read the YAML config in v1.3): `scripts/run-suite.sh`, `scripts/new-spec.sh`, `.github/workflows/cl-sdd-gates.yml`. Re-apply any local edits you had made to them.
2. **Copy** the new files: `tools/cl_sdd/` (the whole package, without `__pycache__`), `scripts/cl-sdd`, `rules/cl-sdd-rules.md`, `docs/behaviour/` and `docs/templates/Appendix-P-Spike.md`. Running the installer does this for files you do not have yet.
3. **Config:** create `cl-sdd.config.toml` from the copy in this repository and carry your values across: `framework.version`, `project_name`, `default_risk_tier`; the `governance` settings; `test_bed.fast_command`, `integration_command`, `e2e_command`; the `security` settings. New sections: `framework.profile`, `[verify].deliverable` (repo-relative paths; `.`, absolute paths and `..` are rejected), `[app]`, `[agents.*]`, `[adapters]`, `[mutate]`. Then delete `cl-sdd.config.yaml`; nothing reads it any more.
4. **Rule packs:** `CLAUDE.md`, `AGENTS.md` and `.cursor/rules/cl-sdd.mdc` are now generated from `rules/cl-sdd-rules.md`. A file you already have, without the GENERATED header line, is *unmanaged*: `sync-rules` never overwrites it and `cl-sdd ci` warns (does not fail) about it, as it does for a missing one. To migrate a file: move your custom content into `rules/cl-sdd-rules.md`, delete the file, and run `./scripts/cl-sdd sync-rules`.
5. Run `./scripts/cl-sdd sync-rules --check` and `./scripts/cl-sdd ci --pr-text "chore/adopt-cl-sdd" --base origin/main` locally before pushing.

### Tooling: the `cl-sdd` CLI (new)

A Python package in `tools/cl_sdd/` (standard library only, Python 3.12+), run as `scripts/cl-sdd <command>`. Written for Windows (Git Bash, PowerShell) and `ubuntu-latest`; a `tool-tests` CI job runs its test suite.

- `trace SPEC-###` — matches acceptance criteria to tests tagged `SPEC-###-AC#`; fails on an untested criterion, a tag for an undefined criterion, or a spec with no criteria; `--write` saves the Appendix H.1 matrix.
- `verify SPEC-### [--black-box] [--keep-workspace]` — runs the verifier agent in an allowlisted temporary workspace (spec Appendices B/C/D, listed contracts, referenced ADRs; deliverable and tests in white-box mode only), runs the fast and integration suites, requires a `Verdict:` line, and writes `specs/<ID>/verification/manifest.json` binding the verdict to the deliverable hash, prompt hash, adapter, model, cost and suite exit codes. A failing suite forces Fail; pytest's exit 5 (no tests collected) is recorded as 5, does not force Fail and is not counted as a pass (a runner that uses exit 5 for real failures would be misread). Black-box mode starts the app from `[app].start` and gives the verifier only a base URL. Line endings are normalised so Windows and Linux checkouts hash the same.
- Agent adapters — vendor-neutral command templates in config; only `claude-code` ships.
- `mutate SPEC-###` — seeded-defect catch rate for the spec's Python code, with baseline and canary runs; a measurement, not a gate.
- `sync-rules [--check]` — generates `CLAUDE.md`, `AGENTS.md` and `.cursor/rules/cl-sdd.mdc` from the single source `rules/cl-sdd-rules.md`. Only files carrying the GENERATED header line are managed; an existing file without it (hand-merged rules) is unmanaged and never overwritten. `--check` exits 1 only for out-of-date managed files and notes missing or unmanaged ones; in `ci` those are warnings.
- `gates SPEC-###` — gate status from GitHub pull requests, reviews and deployments, per profile; anything unprovable is `pending`. Gates 2 and 3 consider only merged PRs that name the spec ID in their title or branch.
- `ci --pr-text … --base …` — the CI checks: spec ID (or a `chore/adopt-cl-sdd` adoption PR, which may not change the deliverable), trace, Gate 3 verify-binding, spike guard, rules sync, and a behaviour-doc warning. Replaces the bash spec-ID step in `.github/workflows/cl-sdd-gates.yml`.
- `new-spec` — port of `scripts/new-spec.sh` (now a thin wrapper), plus `--type spike`. IDs need at least three digits (`SPEC-001`, `SEC-HOTFIX-001`, `SPIKE-001`), as everywhere else in the CLI; it must be run from the repository root.
- `scripts/run-suite.sh`: a suite command exiting 5 (no tests collected) prints a notice and exits 0 — not a pass; any other non-zero exit fails.
- Verification manifests are not signed. CI proves the committed manifest matches the code, not that `cl-sdd verify` ran; Section 8.3 says so, rule 2 of `rules/cl-sdd-rules.md` forbids writing `specs/*/verification/` during BUILD, and `CODEOWNERS` has a template line for it.
- The workflow's `tool-tests` job skips with a notice when `tools/tests/` is absent (adopter repositories).
- Installer ships the CLI, `rules/`, the TOML config and `docs/behaviour/`, and never overwrites adopter files, including generated rule files.

### Framework document

- Renamed to `docs/framework/closed-loop-spec-driven-development-framework-v1.4.md` (and `.docx`); all references updated. `docs/adr/0001-adopt-cl-sdd-v1.3.md` keeps its name as a historical record.
- **New Section 0 "Core and profiles":** the core (P1–P7, the loop, the blind verifier, the cumulative test bed, three levels of done) and five profiles — `solo-lite`, `team`, `regulated`, `exploratory`, `oss` — with the gates, signers, appendices, tooling and Section 14 controls each uses.
- **Spike track:** new Section 3.2, work type `Spike` in Section 14.3 and Appendix A, and new Appendix P (Spike Record) in the document and `docs/templates/Appendix-P-Spike.md`. `cl-sdd ci` fails production Python code that imports from `spikes/`.
- **Acceptance at agent speed (Section 4.4):** aim for at most seven criteria per spec; the verifier's acceptance script; a sampling rule (Tier 3 criteria, and Tier 2 criteria marked `Deterministic`, with a passing referee or adversarial test, may be accepted by sampling at least one in three per spec; never Tier 1). The sample is chosen before reading the per-criterion results, or at random, and how it was chosen is recorded with the Gate 4 decision. Gate 4 pass criteria updated to match.
- **Living behaviour docs:** new Section 7.4, `docs/behaviour/README.md`, a Gate 4 evidence line and an Appendix G.2 checklist item.
- **Enforcement:** new Section 8.3 — which rule each `cl-sdd` command checks and where it runs, the GitHub gate mapping for team/regulated/oss and for solo-lite, and an explicit list of what the tooling does not enforce.
- **Verifier check (Section 5.1, rule 6):** mutation catch rate, black-box mode for Tier 1, and same-vendor blind spots (cross-vendor verification recommended for Tier 1).
- **Claim accuracy:**
  - Section 14.5: the CapEx sentence now says gate timestamps "can support ASC 350-40 capitalisation evidence … confirm treatment with your auditors", instead of claiming to satisfy the standard.
  - Section 14 introduction, the at-a-glance tables and the README: Section 14 is a set of reference controls, adopted per profile, that the tooling does not implement.
  - Section 12.3: the verifier no longer "runs in CI"; it runs through `cl-sdd verify` and CI checks its binding.
  - OWASP agentic labels checked against the published **OWASP Top 10 for Agentic Applications 2026** — source: <https://genai.owasp.org/top-10-for-agentic-applications-2026/> (cross-checked with the OWASP GenAI announcement <https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/>), retrieved 2026-12-06. The list: ASI01 Agent Goal Hijack, ASI02 Tool Misuse and Exploitation, ASI03 Identity and Privilege Abuse, ASI04 Agentic Supply Chain Vulnerabilities, ASI05 Unexpected Code Execution (RCE), ASI06 Memory & Context Poisoning, ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human-Agent Trust Exploitation, ASI10 Rogue Agents. Changes:
    - 14.7 A.2 "OWASP ASI05" — correct; title added.
    - 14.7 A.3 "OWASP ASI01, ASI04, ASI06" — correct; titles added.
    - 14.7 control table "Agentic Runtime & Tools (OWASP ASI01–ASI10)" → "(OWASP ASI01, ASI04, ASI05, ASI06)": the listed mechanisms do not address the whole list. A note now says which entries the section does not cover.
    - Appendix O example "OWASP-ASI05/ASI06 … → Sandbox/AgBOM" → "OWASP-ASI05 … → Sandbox; OWASP-ASI04 → AgBOM": AgBOM pinning is a supply-chain control (ASI04), not memory and context poisoning (ASI06).
    - `rules/cl-sdd-rules.md` (and the generated `CLAUDE.md`, `AGENTS.md`, Cursor rules) heading "OWASP ASI01–ASI10" → "OWASP Top 10 for Agentic Applications 2026", with per-rule IDs where a rule addresses an entry (ASI03, ASI04, ASI01/ASI06) and a note that the rules do not cover the whole list.
    - README: "OWASP ASI01–ASI10" claims replaced with the entries actually addressed.
- Version strings 1.3 → 1.4 in the title block, cover table, README, config and rule packs.
- `docs/adr/0002-enforce-with-cl-sdd-cli.md` records the decision to enforce the core rules with the CLI.
- `scripts/build-docx.py` points at the v1.4 files, strips inline-code backticks, and matches template column widths by table header instead of by position, so inserted tables no longer shift the widths of later ones.

## 1.3 — 2026-12-05

First public release: framework guide, enterprise governance, runtime security and lifecycle addendum (Section 14.1–14.8), template pack (Appendices A–O), agent rule packs, CI workflow and installer.
