# ADR-0002 — Enforce the core rules with the `cl-sdd` CLI (CL-SDD v1.4)

* **Status:** Accepted
* **Date:** 2026-12-06
* **Deciders:** Framework maintainer
* **Relates to:** ADR-0001 (adopts CL-SDD; this ADR records how its core rules are checked from v1.4 on)

## Context
Up to v1.3 the framework described blind verification, traceability and signed gates, but this repository enforced only a spec ID in pull-request titles and the test-suite runs. A rule that nothing checks decays into a suggestion, and a reader cannot tell which rules are real.

## Decision
The core rules are checked by `cl-sdd`, a command-line tool in `tools/cl_sdd/` that uses only the Python standard library and reads `cl-sdd.config.toml`:
1. **Free, deterministic checks run in CI on every pull request** through `cl-sdd ci`: spec ID, traceability (`trace`), Gate 3 binding of the verification manifest to the current deliverable hash, the spike guard, and rule-pack sync. The behaviour-doc check is a warning.
2. **Agent verification runs locally and is opt-in** through `cl-sdd verify [--black-box]`, because it costs model usage. CI does not run agents; it checks the committed manifest instead.
3. **Agents run through a vendor-neutral adapter** (a command template in config). Only the Claude Code adapter ships.
4. **Gate status is read from GitHub records** (`cl-sdd gates`), per the profile in config. Anything the records cannot prove is reported as pending.
5. **Agent rule packs have one source**, `rules/cl-sdd-rules.md`; `CLAUDE.md`, `AGENTS.md` and `.cursor/rules/cl-sdd.mdc` are generated from it.

The framework document (Section 8.3) lists what the tooling checks and, explicitly, what it does not.

## Alternatives Considered
* **Run the verifier agent in GitHub Actions on every pull request:** Rejected for now — every PR would cost money and need an API-key secret, which slows pilots. Adopters can add it.
* **Keep enforcement as prose and checklists:** Rejected — it is the gap this ADR closes.

## Consequences
* **Positive:** The rules that matter most (P1, P3, P6) have checks that fail loudly; a verdict cannot be reused after the code changes; adopters install nothing beyond Python 3.12.
* **Negative:** Verification depends on someone running `cl-sdd verify` locally. Human judgement at Gates 1, 4 and 5, policy scanners and Section 14 infrastructure remain outside the tooling. Test tagging, the spike guard and mutation testing read Python only.
* **Follow-up:** further adapters (other vendors) and non-Python test discovery.
