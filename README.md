# Closed-Loop Spec-Driven Development (CL-SDD v1.4)

**An Agent-Native, Enterprise-Ready Software Development & Release Framework**

> *Spec is the contract. Verification is independent. Testing is continuous. Decisions are recorded. Done means demonstrated.*

In agentic software engineering, code generation speed is effectively infinite—making **human judgment, independent verification, and evidence-based acceptance** the true bottlenecks. A team that generates ten features and verifies two has not shipped ten features; it has accumulated **eight unverified liabilities**.

📘 **Read the full framework:** [`docs/framework/closed-loop-spec-driven-development-framework-v1.4.md`](docs/framework/closed-loop-spec-driven-development-framework-v1.4.md) · What changed: [`CHANGELOG.md`](CHANGELOG.md)

**CL-SDD** closes the loop from intake to production observation at a batch size of one, pairing AI generation speed with a `cl-sdd` command-line tool that checks the core rules locally and in CI, plus enterprise governance and runtime-security reference controls (mapped to the OWASP Top 10 for Agentic Applications 2026) for teams that need them.

---

## Quickstart: Two Ways to Adopt CL-SDD

### Option A: Start a New Project (GitHub Template / Clone)
1. Click **"Use this template"** (or clone this repository):
   ```bash
   git clone https://github.com/AkshayBothra/cl-sdd-framework.git my-project
   cd my-project
   ```
2. Edit `cl-sdd.config.toml` with your project name, `profile` (see [Profiles](#profiles)), risk tier defaults, test commands and `[verify].deliverable` paths, and replace the placeholder teams in `CODEOWNERS`.
3. Scaffold your first feature spec:
   ```bash
   ./scripts/new-spec.sh SPEC-001 "User Authentication" --tier 2 --type feature
   ```

### Option B: Drop Into an Existing Repository (Brownfield / In-Place)
Run the included installer script against any existing local repository. It copies the `cl-sdd` tool (`tools/cl_sdd/`, `scripts/cl-sdd`), `cl-sdd.config.toml`, the rule source (`rules/`) and the agent rule packs generated from it (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/`), the CI workflow, templates, and helper scripts. **It never overwrites a file that already exists** (it lists any it skipped so you can merge them by hand). An existing `CLAUDE.md` / `AGENTS.md` / Cursor rule without the GENERATED header is *unmanaged*: `sync-rules` leaves it alone and CI only warns; to hand it over, move your content into `rules/cl-sdd-rules.md`, delete the file and run `./scripts/cl-sdd sync-rules`. Upgrading from v1.3? Follow [CHANGELOG.md](CHANGELOG.md) "Upgrading from v1.3" — some v1.3 files must be replaced by hand.
```bash
./scripts/install-cl-sdd.sh /path/to/your-existing-repo
```

---

## The Closed Loop & Five Non-Skippable Gates

```text
  ┌─────────────────────────────────────────────────────────────────────────┐
  │                                                                         ▼
INTAKE ──▶ SPEC ──▶ BUILD ──▶ VERIFY ──▶ ACCEPT ──▶ RELEASE ──▶ OBSERVE ────┘
            │         │         │          │          │
         [Gate 1]  [Gate 2]  [Gate 3]   [Gate 4]   [Gate 5]
         Spec      Build     Verify     Accept     Release
         (PO)     (TechRev) (TechRev)    (PO)       (PO)
```

| Gate | Accountable Signer | Core Question Answered |
| :--- | :--- | :--- |
| **Gate 1 — Spec** | Product Owner (+ InfoSec for Tier 1) | Is the spec complete, bounded, and testable enough that a builder who never speaks to the author can implement it? |
| **Gate 2 — Build** | Tech Reviewer | Is the diff complete against the spec, backed by green fast and integration suites, Security Fitness Functions, and zero unapproved scope? |
| **Gate 3 — Verify** | Tech Reviewer (on Blind Verifier evidence) | Did an **independent, blind Verifier** prove every acceptance criterion and run adversarial tests with zero Sev-1/2 defects? |
| **Gate 4 — Accept** | Product Owner | Did the Product Owner personally exercise the live feature in a realistic environment against every criterion? |
| **Gate 5 — Release** | Product Owner (+ Compliance for Tier 1) | Is the E2E suite green, rollback rehearsed, monitoring live, flag TTL set, and the automated CAB bundle archived? |

---

## Profiles

The core never changes: principles P1–P7, the loop, a blind verifier, the cumulative test bed, and three levels of done. The profile, set in `cl-sdd.config.toml`, decides the ceremony around it (framework Section 0):

| Profile | For | Gates and signers |
| :--- | :--- | :--- |
| `solo-lite` | One person working with agents | The owner signs every human gate; Gates 2 and 3 are one combined check. The verifier is still a separate, blind agent session. |
| `team` | A product team | All five gates. Product owner signs 1, 4, 5; a tech reviewer who is not the author signs 2 and 3. |
| `regulated` | Regulated or high-blast-radius work | As `team`, calibrated by risk tier, with Tier 1 co-signers, Appendix O and the Section 14 reference controls you provide. |
| `exploratory` | Answering a question before writing a spec | Spikes only: no gates, nothing ships, the output is a spec or a recorded "no". |
| `oss` | Open-source projects | Maintainer acts as product owner; Gate 4 is maintainer acceptance; Gate 5 is the release tag. |

---

## Tooling: the `cl-sdd` CLI

Python 3.12+ standard library only — nothing to `pip install`. Run it from the repository root:

```bash
./scripts/cl-sdd --version          # 1.4 (on Windows: bash scripts/cl-sdd ...)
./scripts/cl-sdd trace SPEC-001
```

| Command | What it does | Runs |
| :--- | :--- | :--- |
| `trace SPEC-###` | Fails if any acceptance criterion has no test tagged `SPEC-###-AC#`; `--write` saves the traceability matrix. | Locally and in CI (through `ci`) |
| `verify SPEC-### [--black-box]` | Runs the verifier agent in an allowlisted workspace without the builder's reasoning, runs the fast and integration suites, and writes a manifest binding the verdict to a hash of the code. A failing suite forces Fail; pytest's exit 5 (no tests collected) is recorded as 5, does not force Fail and is not counted as a pass (a runner that uses exit 5 for real failures would be misread). `--black-box` withholds the source and tests the running app. | Locally, opt-in (uses model credits) |
| `ci --pr-text ... --base ...` | The CI checks: spec ID, trace, verdict bound to the current code, spike guard, rule-pack sync, behaviour-doc warning. | CI, every pull request |
| `gates SPEC-###` | Gate status from GitHub pull requests, reviews and deployments; anything unprovable shows as pending. | Locally (needs `gh`) |
| `mutate SPEC-###` | Seeds small defects into the spec's Python code and reports how many the tests catch. A measurement, not a gate. | Locally, optional |
| `sync-rules [--check]` | Regenerates `CLAUDE.md`, `AGENTS.md` and the Cursor rules from `rules/cl-sdd-rules.md`; files without the GENERATED header are left alone (unmanaged). | Locally; `--check` in CI |
| `new-spec` | Scaffolds a spec folder, or a spike with `--type spike`. | Locally |

**Install:** new projects get it with the template; existing repositories get it from `./scripts/install-cl-sdd.sh` (above).

**Contributing to this repository.** Its `cl-sdd.config.toml` is the adopter template (`deliverable = ["src"]`, and there is no `src/`), so pull requests to the framework itself use `chore/adopt-cl-sdd` in the title or branch (the adoption route). Gate 3 is not applied to the framework's own tool code; `tools/cl_sdd/` is covered by `tools/tests/` in the workflow's `tool-tests` job. See [CONTRIBUTING.md](CONTRIBUTING.md).

### What CI enforces, and what stays local

`cl-sdd-gates.yml` runs on every pull request to `main` and nightly:

* **Gate 2 job:** `cl-sdd ci` — fails a PR with no `SPEC-###` / `SEC-HOTFIX-###` ID, an untested acceptance criterion, a changed deliverable without a Pass verification manifest for the current code, production code importing `spikes`, or stale rule packs; warns when a behaviour doc was not updated or harness files changed. Then runs the fast suite.
* **Gate 3 job:** runs the integration suite in a fresh job with no persisted credentials. Policy-as-Code and AgBOM checks are a **placeholder step**: wire in your own SAST, secrets, SBOM and digest tools.
* **Nightly:** runs the E2E suite.
* **Tool tests:** the CLI's own test suite (`tools/tests/`); skipped with a notice in adopter repositories, where the installer does not copy it.

**Local, not CI:** the verifier agent (`cl-sdd verify`) runs on your machine because it costs model usage; CI checks that the committed manifest matches the code — the manifest is not signed, so it does not prove `verify` ran; protect `specs/*/verification/` with CODEOWNERS and review. **Not enforced by any tool:** the quality of human judgement at Gates 1, 4 and 5, whether reviewers read what they approve, acceptance sampling, and the Section 14 infrastructure controls. The framework's Section 8.3 lists every limit.

Each suite runs its `test_bed` command from `cl-sdd.config.toml` and is skipped while its folder is empty; a suite command that exits 5 (no tests collected) prints a notice and does not fail — it is not a pass. *Tier 1–3* always means **risk tier**; test suites are always called **fast**, **integration** and **E2E**.

---

## Repository Structure

```text
├── CHANGELOG.md                       # What changed in each version
├── cl-sdd.config.toml                 # Project configuration: profile, test commands, agents (read by cl-sdd)
├── rules/cl-sdd-rules.md              # Single source for the three agent rule packs below
├── AGENTS.md                          # Tool-agnostic agent contract (generated)
├── CLAUDE.md                          # Claude Code rule pack (generated)
├── .cursor/rules/cl-sdd.mdc           # Cursor IDE rule pack (generated)
├── .claude/commands/                  # Stage slash commands (/cl-sdd-spec, build, verify, contain)
├── .github/workflows/cl-sdd-gates.yml # CI checks for Gates 2, 3 and 5 (see below)
├── docs/
│   ├── framework/                     # The CL-SDD v1.4 framework document (.md, plus .docx)
│   ├── adr/                           # Living Architecture Decision Records
│   ├── behaviour/                     # Living behaviour docs, one per feature area
│   └── templates/                     # Copy-ready Markdown templates (Appendices A–P)
├── examples/
│   └── SPEC-018-password-reset/       # Worked end-to-end reference example
├── tools/cl_sdd/                      # The cl-sdd CLI (Python standard library) and tools/tests/
├── scripts/
│   ├── cl-sdd                         # CLI launcher
│   ├── install-cl-sdd.sh              # Drop-in installer for existing repositories
│   ├── build-docx.py                  # Regenerates the framework .docx from the .md master
│   ├── new-spec.sh                    # One-command spec & GRC folder generator
│   └── run-suite.sh                   # Runs a test suite (fast / integration / e2e) using the command in cl-sdd.config.toml
├── specs/                             # Active & completed specs (one folder per SPEC-###)
├── spikes/                            # Time-boxed spikes (created on demand; never imported by production code)
└── tests/
    ├── fast/                          # Unit & fast integration tests (every commit)
    ├── integration/                   # Contract & cross-component tests (Gate 3)
    └── e2e/                           # Full E2E regression & fitness functions (Gate 5)
```

---

## Core Principles (P1–P7)

* **P1 — The spec is the contract:** Work not in an approved spec does not get built. Changes require a Spec Amendment (`Appendix K`).
* **P2 — Code is cheap; human judgment is scarce:** Humans own priorities, spec approval, acceptance, and release. Agents execute build, test, and verification.
* **P3 — Verification is independent:** The Builder never verifies its own work. The Verifier executes in a separate session/sandbox with builder reasoning, prompts, and logs stripped.
* **P4 — Testing is continuous, not a phase:** Every feature adds tests, every enhancement extends them, and every bug earns a permanent regression test.
* **P5 — Decisions are living records:** Architectural decisions live in `docs/adr/` and are binding until superseded—never silent drift.
* **P6 — Evidence over assertion:** *Done* means demonstrated via test logs, verification reports, and traceability links—never *"it should work."*
* **P7 — Small batches, always releasable:** One spec = one releasable unit (`Story done` is inventory; only `Release done` counts as shipped value).

---

## Enterprise & Security Reference Controls

Section 14 of the framework describes controls for regulated and enterprise workloads. They are **reference controls, adopted per profile**: the `cl-sdd` tool does not implement them, and the infrastructure they describe is yours to provide.

* **Risk-Tiered Governance (`Tier 1–3`):** Dynamically calibrates human sign-off rigor, audit retention, and retry circuit breakers (`2` cycles for Tier 1; `3` for Tiers 2–3).
* **Greenfield vs. Brownfield Segregation:** Legacy modules without test coverage must execute a **Legacy Characterization Spec** first to lock baseline behavior into the test bed before any functional change spec can enter `BUILD`.
* **Runtime Security Containment:** Default-deny egress, zero-context ephemeral credentials (`SPIFFE/WIF`), SHA-256 **AgBOM** tool pinning, Security Fitness Functions, and a containment-first zero-day hotfix workflow (`/cl-sdd-contain`). Mapped to OWASP Top 10 for Agentic Applications 2026 entries ASI01, ASI04, ASI05 and ASI06 (and ASI03 in part); the other entries need controls of their own.
* **Zero-Downtime Migrations & Flag Hygiene:** Mandates **Expand-and-Contract** three-spec database migrations and 30-day feature-flag TTLs with scheduled `Cleanup Specs`.
* **Agile & CapEx Transition:** Replaces story points/velocity with flow capacity metrics. Gate timestamps can support `ASC 350-40` capitalisation evidence; confirm treatment with your auditors.

---

## License & Attribution

Created by **Akshay Bothra**. Dual-licensed (see [`NOTICE`](NOTICE)):

* **Framework prose** (`docs/framework/`, this `README.md`): [CC BY 4.0](LICENSE-docs). Share and adapt freely, including commercially, with credit to Akshay Bothra and a note of any changes.
* **Everything else** (templates, scripts, CI workflows, agent rule packs, config): [Apache License 2.0](LICENSE).
