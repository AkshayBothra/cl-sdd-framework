# Closed-Loop Spec-Driven Development (CL-SDD v1.3)

**An Agent-Native, Enterprise-Ready Software Development & Release Framework**

> *Spec is the contract. Verification is independent. Testing is continuous. Decisions are recorded. Done means demonstrated.*

In agentic software engineering, code generation speed is effectively infinite—making **human judgment, independent verification, and evidence-based acceptance** the true bottlenecks. A team that generates ten features and verifies two has not shipped ten features; it has accumulated **eight unverified liabilities**.

📘 **Read the full framework:** [`docs/framework/closed-loop-spec-driven-development-framework-v1.3.md`](docs/framework/closed-loop-spec-driven-development-framework-v1.3.md)

**CL-SDD** closes the loop from intake to production observation at a batch size of one, pairing AI generation speed with enterprise governance, runtime security containment (`OWASP ASI01–ASI10`), and zero-downtime lifecycle controls.

---

## Quickstart: Two Ways to Adopt CL-SDD

### Option A: Start a New Project (GitHub Template / Clone)
1. Click **"Use this template"** (or clone this repository):
   ```bash
   git clone https://github.com/AkshayBothra/cl-sdd-framework.git my-project
   cd my-project
   ```
2. Edit `cl-sdd.config.yaml` with your project name, risk tier defaults, and test commands, and replace the placeholder teams in `CODEOWNERS`.
3. Scaffold your first feature spec:
   ```bash
   ./scripts/new-spec.sh SPEC-001 "User Authentication" --tier 2 --type feature
   ```

### Option B: Drop Into an Existing Repository (Brownfield / In-Place)
Run the included installer script against any existing local repository. It copies the agent rule packs (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/`), CI workflows, templates, and helper scripts. **It never overwrites a file that already exists** (it lists any it skipped so you can merge them by hand):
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

## Repository Structure

```text
├── cl-sdd.config.yaml                 # Centralized project & governance configuration
├── AGENTS.md                          # Tool-agnostic agent contract (Codex, Windsurf, Copilot)
├── CLAUDE.md                          # Claude Code rule pack (P1–P7 + OWASP ASI01–ASI10)
├── .cursor/rules/cl-sdd.mdc           # Cursor IDE rule pack
├── .claude/commands/                  # Stage slash commands (/cl-sdd-spec, build, verify, contain)
├── .github/workflows/cl-sdd-gates.yml # CI checks for Gates 2, 3 and 5 (see below)
├── docs/
│   ├── framework/                     # Complete CL-SDD v1.3 Enterprise Edition (.md, plus .docx)
│   ├── adr/                           # Living Architecture Decision Records
│   └── templates/                     # Copy-ready Markdown templates (Appendices A–O)
├── examples/
│   └── SPEC-018-password-reset/       # Worked end-to-end reference example
├── scripts/
│   ├── install-cl-sdd.sh              # Drop-in installer for existing repositories
│   ├── build-docx.py                  # Regenerates the framework .docx from the .md master
│   ├── new-spec.sh                    # One-command spec & GRC folder generator
│   └── run-suite.sh                   # Runs a test suite (fast / integration / e2e) using the command in cl-sdd.config.yaml
├── specs/                             # Active & completed specs (one folder per SPEC-###)
└── tests/
    ├── fast/                          # Unit & fast integration tests (every commit)
    ├── integration/                   # Contract & cross-component tests (Gate 3)
    └── e2e/                           # Full E2E regression & fitness functions (Gate 5)
```

### What CI enforces today

`cl-sdd-gates.yml` runs on every pull request to `main` and nightly:

* **Gate 2:** fails a PR whose title or branch carries no `SPEC-###` / `SEC-HOTFIX-###` ID, warns when harness files change, and runs the fast suite.
* **Gate 3:** runs the integration suite in a fresh job with no persisted credentials. Policy-as-Code and AgBOM checks are a **placeholder step**: wire in your own SAST, secrets, SBOM and digest tools.
* **Gate 5 / nightly:** runs the E2E suite.

Each suite runs its `test_bed` command from `cl-sdd.config.yaml` and is skipped while its folder is empty. *Tier 1–3* always means **risk tier**; test suites are always called **fast**, **integration** and **E2E**. Human sign-offs (Gates 1, 4, 5) live in `Appendix H` and are not automated.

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

## Enterprise & Security Capabilities (v1.3)

* **Risk-Tiered Governance (`Tier 1–3`):** Dynamically calibrates human sign-off rigor, audit retention, and retry circuit breakers (`2` cycles for Tier 1; `3` for Tiers 2–3).
* **Greenfield vs. Brownfield Segregation:** Legacy modules without test coverage must execute a **Legacy Characterization Spec** first to lock baseline behavior into the test bed before any functional change spec can enter `BUILD`.
* **Runtime Security Containment (`OWASP ASI01–ASI10`):** Enforces default-deny egress, zero-context ephemeral credentials (`SPIFFE/WIF`), SHA-256 **AgBOM** tool pinning, Security Fitness Functions, and a containment-first zero-day hotfix workflow (`/cl-sdd-contain`).
* **Zero-Downtime Migrations & Flag Hygiene:** Mandates **Expand-and-Contract** three-spec database migrations and 30-day feature-flag TTLs with automated `Cleanup Specs`.
* **Agile & CapEx Transition:** Replaces story points/velocity with flow capacity metrics and maps `ASC 350-40` CapEx/OpEx boundaries directly to immutable Gate 1 and Gate 5 timestamps.

---

## License & Attribution

Created by **Akshay Bothra**. Dual-licensed (see [`NOTICE`](NOTICE)):

* **Framework prose** (`docs/framework/`, this `README.md`): [CC BY 4.0](LICENSE-docs). Share and adapt freely, including commercially, with credit to Akshay Bothra and a note of any changes.
* **Everything else** (templates, scripts, CI workflows, agent rule packs, config): [Apache License 2.0](LICENSE).
