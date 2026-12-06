# Closed-Loop Spec-Driven Development (CL-SDD)

**An Agent-Native Development and Release Framework**

*Spec is the contract. Verification is independent. Testing is continuous. Decisions are recorded. Done means demonstrated.*

By **Akshay Bothra** · Version 1.4 · Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Source: [github.com/AkshayBothra/cl-sdd-framework](https://github.com/AkshayBothra/cl-sdd-framework)

|  |  |
|---|---|
| Purpose | Give any team building with AI agents a systematic development and release process with a closing loop and proper sign-off — so product readiness is established by evidence, not assumed. |
| Who this is for | Product owners, tech leads, and agent operators adopting spec-driven development for any kind of software work: product features, platforms, internal tools, integrations, and data work. |
| How to use it | Pick a profile (Section 0), adopt the non-negotiable core first (Section 12), pilot one feature end to end, then expand. Treat Section 14 as reference controls for regulated and enterprise workloads, adopted per profile. Copy the templates in Appendices A–P into your repo and tracker and fill them in per feature. The `cl-sdd` command-line tool checks the core rules locally and in CI (Section 8.3). |
| Version | 1.4 — Core and profiles (Section 0), spike track, acceptance at agent speed, living behaviour docs, tool enforcement (Section 8.3), enterprise reference controls (Section 14.1–14.8), and template pack (Appendices A–P). Changes are listed in CHANGELOG.md in the source repository. Review and version this document itself like a spec: amend it deliberately, never silently. |

> **The problem in one sentence:** In spec-driven agent development, code arrives faster than confidence — specs go in and code comes out, but without verification, acceptance, and observation closing the loop, nobody can say whether the product is actually ready. CL-SDD closes that loop.

## Contents

- [How CL-SDD fits together — at a glance](#how-cl-sdd-fits-together--at-a-glance)
- [0  Core and profiles](#0--core-and-profiles)
  - [0.1  The core — the same in every profile](#01--the-core--the-same-in-every-profile)
  - [0.2  Profiles](#02--profiles)
- [1  Why Agile and traditional SDLC fail for agent development](#1--why-agile-and-traditional-sdlc-fail-for-agent-development)
  - [1.1  Agile optimises for coordination; agents need contracts](#11--agile-optimises-for-coordination-agents-need-contracts)
  - [1.2  Velocity is meaningless when generation is near-instant](#12--velocity-is-meaningless-when-generation-is-near-instant)
  - [1.3  A two-week feedback loop is too slow — and too coarse](#13--a-two-week-feedback-loop-is-too-slow--and-too-coarse)
  - [1.4  Technical debt accrues at generation speed](#14--technical-debt-accrues-at-generation-speed)
  - [1.5  Traditional SDLC fails in the opposite direction](#15--traditional-sdlc-fails-in-the-opposite-direction)
- [2  Principles — the rules of the framework](#2--principles--the-rules-of-the-framework)
- [3  The loop](#3--the-loop)
  - [3.1  Loop rules](#31--loop-rules)
  - [3.2  Spike track — exploring before a spec exists](#32--spike-track--exploring-before-a-spec-exists)
- [4  The five gates — sign-off, none skippable](#4--the-five-gates--sign-off-none-skippable)
  - [4.1  Gate 1 — Spec gate](#41--gate-1--spec-gate)
  - [4.2  Gate 2 — Build gate](#42--gate-2--build-gate)
  - [4.3  Gate 3 — Verification gate](#43--gate-3--verification-gate)
  - [4.4  Gate 4 — Acceptance gate](#44--gate-4--acceptance-gate)
  - [4.5  Gate 5 — Release gate](#45--gate-5--release-gate)
- [5  Roles and separation of duties](#5--roles-and-separation-of-duties)
  - [5.1  Separation-of-duties rules (explicit, non-negotiable)](#51--separation-of-duties-rules-explicit-non-negotiable)
- [6  Testing as a continuous bed — not a phase](#6--testing-as-a-continuous-bed--not-a-phase)
  - [6.1  Every spec carries its test plan](#61--every-spec-carries-its-test-plan)
  - [6.2  Who writes which tests](#62--who-writes-which-tests)
  - [6.3  The bed is cumulative — the growth rules](#63--the-bed-is-cumulative--the-growth-rules)
  - [6.4  Split the bed into three suites so it can actually run](#64--split-the-bed-into-three-suites-so-it-can-actually-run)
  - [6.5  Coverage is tracked per feature area, not as one number](#65--coverage-is-tracked-per-feature-area-not-as-one-number)
  - [6.6  Flaky tests: quarantine, never ignore](#66--flaky-tests-quarantine-never-ignore)
  - [6.7  Test data and environments](#67--test-data-and-environments)
- [7  Architecture Decision Records and design decisions](#7--architecture-decision-records-and-design-decisions)
  - [7.1  The ADR rules](#71--the-adr-rules)
  - [7.2  Specs and ADRs stay consistent — in both directions](#72--specs-and-adrs-stay-consistent--in-both-directions)
  - [7.3  ADR review cadence](#73--adr-review-cadence)
  - [7.4  Living behaviour docs — the current-state picture](#74--living-behaviour-docs--the-current-state-picture)
- [8  Traceability and Definition of Done](#8--traceability-and-definition-of-done)
  - [8.1  Traceability — the closing mechanism](#81--traceability--the-closing-mechanism)
  - [8.2  Definition of Done — three levels](#82--definition-of-done--three-levels)
  - [8.3  Enforcement — what the tooling checks, and what it does not](#83--enforcement--what-the-tooling-checks-and-what-it-does-not)
- [9  Release process](#9--release-process)
  - [9.1  Hotfixes](#91--hotfixes)
  - [9.2  Stateful Schema & Zero-Downtime Migrations (Expand-and-Contract)](#92--stateful-schema--zero-downtime-migrations-expand-and-contract)
- [10  Ceremonies — async-first replacements](#10--ceremonies--async-first-replacements)
- [11  Metrics for loop health](#11--metrics-for-loop-health)
- [12  Adoption](#12--adoption)
  - [12.1  Minimum viable adoption — the non-negotiable core](#121--minimum-viable-adoption--the-non-negotiable-core)
  - [12.2  Full adoption adds](#122--full-adoption-adds)
  - [12.3  How it scales](#123--how-it-scales)
  - [12.4  The pilot path](#124--the-pilot-path)
- [13  Anti-patterns and failure modes](#13--anti-patterns-and-failure-modes)
- [14  Enterprise Governance, Risk-Tiering & Agile Transition](#14--enterprise-governance-risk-tiering--agile-transition)
  - [14.1  Risk-Tiered Governance (Dynamic Gate Calibration)](#141--risk-tiered-governance-dynamic-gate-calibration)
  - [14.2  Policy-as-Code & Regulatory Control Mapping](#142--policy-as-code--regulatory-control-mapping)
  - [14.3  Enterprise Context, Contracts & Brownfield Ingestion](#143--enterprise-context-contracts--brownfield-ingestion)
  - [14.4  Agent Control Plane, Isolation & FinOps Guardrails](#144--agent-control-plane-isolation--finops-guardrails)
  - [14.5  Transitioning from Traditional Agile (Roles, PMO & Accounting)](#145--transitioning-from-traditional-agile-roles-pmo--accounting)
  - [14.6  Multi-Squad Portfolio & Release Orchestration](#146--multi-squad-portfolio--release-orchestration)
  - [14.7  Security Controls & Vulnerability Containment](#147--security-controls--vulnerability-containment)
  - [14.8  Bounded Context Engineering, AI/Data Drift & Domain Profiles](#148--bounded-context-engineering-aidata-drift--domain-profiles)
- [Appendices — Templates](#appendices--templates)
- [Appendix A  Spec Intake / Backlog Entry](#appendix-a--spec-intake--backlog-entry)
- [Appendix B  Feature Spec Template](#appendix-b--feature-spec-template)
- [Appendix C  Acceptance Criteria Checklist](#appendix-c--acceptance-criteria-checklist)
  - [C.1  Quality check — every criterion must pass all six](#c1--quality-check--every-criterion-must-pass-all-six)
  - [C.2  Per-criterion record](#c2--per-criterion-record)
- [Appendix D  Test Plan Template](#appendix-d--test-plan-template)
- [Appendix E  Verification Report Template](#appendix-e--verification-report-template)
- [Appendix F  ADR Template](#appendix-f--adr-template)
- [Appendix G  Definition of Done Checklists](#appendix-g--definition-of-done-checklists)
  - [G.1  Story done](#g1--story-done)
  - [G.2  Feature done](#g2--feature-done)
  - [G.3  Release done](#g3--release-done)
- [Appendix H  Traceability Matrix and Gate Sign-off Log](#appendix-h--traceability-matrix-and-gate-sign-off-log)
  - [H.1  Traceability matrix (one row per acceptance criterion, per spec)](#h1--traceability-matrix-one-row-per-acceptance-criterion-per-spec)
  - [H.2  Gate sign-off log (one row per gate decision)](#h2--gate-sign-off-log-one-row-per-gate-decision)
- [Appendix I  Release Readiness Checklist](#appendix-i--release-readiness-checklist)
- [Appendix J  Bug and Regression Report Template](#appendix-j--bug-and-regression-report-template)
- [Appendix K  Spec Amendment Template](#appendix-k--spec-amendment-template)
- [Appendix L  Post-Release Observation Log](#appendix-l--post-release-observation-log)
  - [L.1  Observations (one row per observation)](#l1--observations-one-row-per-observation)
- [Appendix M  Loop Review (Retrospective) Template](#appendix-m--loop-review-retrospective-template)
- [Appendix N  Changelog / Release Notes Template](#appendix-n--changelog--release-notes-template)
- [Appendix O  Enterprise Governance, Risk & Compliance (GRC) Addendum Template](#appendix-o--enterprise-governance-risk--compliance-grc-addendum-template)
- [Appendix P  Spike Record](#appendix-p--spike-record)
- [Framework at a glance — the one-page summary](#framework-at-a-glance--the-one-page-summary)

*How to use the templates: each appendix is self-contained. Copy it, rename it with the feature or release ID, and fill every field. A blank field is an unfinished gate — not an optional extra. Fields marked \* are required for the relevant gate to pass.*

## How CL-SDD fits together — at a glance

| Layer | What it does | Where |
|---|---|---|
| Core and profiles | Fixes the rules every adopter keeps, and lets each team choose how much ceremony surrounds them. | Section 0 |
| Loop | Moves work from idea to observed production behaviour and back into new specs. | Section 3 |
| Gates | Stop work that is not ready. Five signed checkpoints; none can be skipped or signed retroactively. | Section 4 |
| Test bed | Accumulates every feature's tests into a growing E2E regression suite — the product's safety net. | Section 6 |
| ADRs | Keep design decisions explicit, current, and traceable to the specs that rely on them. | Section 7 |
| Traceability | Links every acceptance criterion to tests, code, and a verification result. No evidence, not done. | Section 8 |
| Tooling | The `cl-sdd` command checks traceability, runs the blind verifier, binds its verdict to the code, and reports gate status from GitHub records. | Section 8.3 |
| Metrics | Show where the loop leaks — spec gaps, verification escapes, flaky tests, stale ADRs. | Section 11 |
| Enterprise GRC | Reference controls, adopted per profile: risk-tiered gate rigor, Policy-as-Code, agent sandbox isolation, and the Agile role and CapEx mapping. | Section 14 & App. O |
| Runtime Security | Reference controls, adopted per profile: sandbox and egress isolation, AgBOM digest pinning, security invariants, and containment-first CVE loops. | Section 14.7 & App. E/L/O |
| Lifecycle & Drift | Enforces Expand-and-Contract DB migrations, feature-flag TTLs, bounded context manifests, and AI/data drift controls. | Sections 6.3, 9 & 14.8 |

## 0  Core and profiles

CL-SDD has a fixed core and a choice of profiles. The core is what makes the process CL-SDD; the profile decides how much ceremony surrounds the core for a given team. Choose one profile per repository and record it in `cl-sdd.config.toml` (for example `profile = "team"`); the `cl-sdd` tool reads it.

### 0.1  The core — the same in every profile

- **Principles P1–P7** (Section 2).
- **The loop:** INTAKE → SPEC → BUILD → VERIFY → ACCEPT → RELEASE → OBSERVE (Section 3).
- **A blind verifier:** the builder never verifies its own work, and the verifier sees the spec and the deliverable, not the builder's reasoning (Section 5.1).
- **The cumulative test bed** (Section 6).
- **Three levels of done:** story, feature, release (Section 8.2).

No delivery profile removes any of these. A profile changes who signs, how many gates are separate decisions, and which appendices and Section 14 controls apply. The exploratory profile is not a delivery profile: it produces specs, never shipped code.

### 0.2  Profiles

| Profile | Gates used | Human signers | Appendices required | Tooling | Section 14 controls |
|---|---|---|---|---|---|
| solo-lite — one person working with agents | Gate 1; Gates 2 and 3 as one combined check; Gate 4; Gate 5 | The owner signs every human gate. The verifier is still a separate, blind agent session. | B, C, D, E; an acceptance record; K for amendments; P for spikes | trace, verify, ci (in CI), gates (reports Gates 2 and 3 as one row), new-spec | None required. Adopt individual controls where the work needs them. |
| team — a product team with a product owner and a tech reviewer | All five gates | Product owner: Gates 1, 4 and 5. Tech reviewer, never the author: Gates 2 and 3. | B, C, D, E, H and K always; A and F–N as the work needs | All commands. ci blocks in CI; gates requires a non-author approval for Gates 2 and 3. | Optional. Risk tiering (14.1) is recommended. |
| regulated — regulated or high-blast-radius work | All five gates, calibrated by risk tier (14.1) | As team, plus InfoSec / Compliance co-signers for Tier 1 (14.1) | A–O; Appendix O for every Tier 1 and Tier 2 spec | As team, plus verify --black-box for Tier 1 and mutate as a regular check | Section 14 reference controls, selected per tier and provided by the adopter. The tooling does not implement them, and gates does not check co-signers. |
| exploratory — answering a question before committing to a spec | None | None. The person who ran the spike records its outcome. | P | new-spec --type spike; the ci spike guard | None |
| oss — an open-source project | All five gates | A maintainer acts as product owner. Gates 2 and 3: approval by a maintainer who is not the PR author. Gate 4: maintainer acceptance. Gate 5: the release tag. | B, C, D, E and H; K for amendments | As team. gates does not read release tags, so Gate 5 shows pending unless a production deployment is recorded on GitHub. | None required |

- **Solo-lite:** GitHub does not let anyone approve their own pull request, so Gates 2 and 3 become one check: `cl-sdd ci` green (traceability and a verification manifest with verdict Pass, bound to the code being merged) before the owner merges. Combining the gates does not combine the roles: builder and verifier remain separate agent sessions, and the verifier stays blind.
- **Team and regulated:** the profile tables in Section 4 and the tier table in Section 14.1 apply in full. Regulated differs from team in the Tier 1 co-signers, Appendix O and the Section 14 controls, not in the core.
- **Exploratory:** spikes only (Section 3.2). No gates, nothing ships, and the only output is a spec or a recorded "no".
- **OSS:** the maintainers are the product owner. Acceptance is a maintainer using the change; release is the tagged version.
- **Changing profile:** edit `profile` in `cl-sdd.config.toml`. The GitHub gate mapping in Section 8.3 follows it.

## 1  Why Agile and traditional SDLC fail for agent development

Agile and traditional SDLC were designed around a constraint that no longer holds: human writing speed. When code was slow and expensive to produce, the sensible response was to coordinate humans carefully, batch work into sprints, and check progress at ceremonies. Agent development inverts the constraint. Code is fast and cheap; judgment, verification, and the decision to ship are slow and scarce. A framework built for the old constraint does not merely fit badly — it measures the wrong things and closes the loop at the wrong time, or not at all.

### 1.1  Agile optimises for coordination; agents need contracts

Standups, estimation, sprint planning, and sprint commitment exist to synchronise people who hold context in their heads. Agents do not hold context that way. An agent works well when it is given a clear, complete, unambiguous contract — the spec — and badly when context lives in a meeting it did not attend or a decision nobody wrote down. Coordination ceremonies do not fix a weak spec; they only redistribute the ambiguity. In CL-SDD the coordination budget is spent where agents actually need it: on spec quality, acceptance criteria, and recorded decisions.

### 1.2  Velocity is meaningless when generation is near-instant

Story points, velocity, and burn-down charts measure how fast humans produce code. When a builder agent can produce a feature in hours, those measures go to infinity while product readiness stays flat. Throughput is now gated by review and verification capacity: how many specs can be verified independently, accepted by a product owner, and released safely per week. That — not output volume — is the number to manage. A team that generates ten features and verifies two has not shipped ten features; it has accumulated eight unverified liabilities.

### 1.3  A two-week feedback loop is too slow — and too coarse

The sprint review closes Agile's loop every two weeks. Agent work can complete a full cycle — spec, build, verify, fix, re-verify — in hours. Waiting a fortnight to discover a spec was wrong wastes the agent's main advantage, and reviewing a batch of ten changes at once makes it impossible to say which change caused which behaviour. CL-SDD replaces the periodic loop with continuous, lightweight gates: every spec closes its own loop, as soon as it is built, at a batch size of one.

### 1.4  Technical debt accrues at generation speed

Agents produce large volumes of plausible code quickly, including code that duplicates existing logic, contradicts earlier design decisions, or works for the stated case and fails at the edges. Human-paced development created debt slowly enough for refactoring and memory to keep up. Agent-paced development does not. Two counterweights are therefore structural, not optional, in CL-SDD:

- **The cumulative test bed (Section 6).** Every feature adds its tests to a permanent regression suite, so yesterday's behaviour is defended automatically when today's agent changes shared code.
- **Living ADRs (Section 7).** Every significant decision is recorded where the next agent — and the next human — will actually find it, so new work builds on the design instead of silently contradicting it.

### 1.5  Traditional SDLC fails in the opposite direction

Phase-gated SDLC (requirements → design → build → test → release) has the gates CL-SDD needs, but as sequential phases measured in weeks, with testing as a late phase and documents that freeze at sign-off. Agent work needs the same rigour at a completely different tempo: gates per feature, testing inside every stage, and specs and ADRs that are living documents amended deliberately as learning arrives. CL-SDD is best understood as SDLC's discipline, Agile's small batches, and neither's calendar.

> **What to keep from Agile:** small batches, prioritised backlog, regular reflection, and working software as the measure of progress. What to drop: estimation, velocity, sprint commitment as a promise mechanism, and status meetings. What to add: independent verification, per-feature gates, a cumulative test bed, and living decision records.

## 2  Principles — the rules of the framework

These seven principles are the framework's rules. When a situation is not covered by a procedure in this document, decide by the principles. When a local practice conflicts with a principle, the principle wins and the practice changes.

| # | Principle | What it means in practice |
|---|---|---|
| P1 | The spec is the contract | Everything derives from the spec: build scope, tests, verification, acceptance. Work not in a spec does not get built. Changes go through a spec amendment (Appendix K), never a side conversation. |
| P2 | Code is cheap; human judgment is scarce | Humans decide — priorities, spec approval, acceptance, release. Agents execute — build, test, verify, draft. Never spend scarce human time on work an agent can do, and never delegate a judgment call to an agent to save time. |
| P3 | Verification is independent | The builder never verifies its own work. The verifier holds only the spec and the deliverable, not the builder's reasoning, prompts, or intermediate steps. This applies to agent–agent and human–agent pairs equally. |
| P4 | Testing is continuous, not a phase | Tests are written during build, extended during verification, and accumulated permanently. There is no 'testing phase' to defer to and no 'we will add tests later'. |
| P5 | Decisions are living records | Significant decisions are ADRs in the repo, kept current. A decision that exists only in chat, a meeting, or someone's memory does not exist for the next builder. |
| P6 | Evidence over assertion | Done means demonstrated: a test run, a screenshot, a log, a verification report. 'It should work' and 'tests passed locally' are assertions, not evidence. |
| P7 | Small batches, always releasable | One spec is one releasable unit. The main branch is always in a releasable state. Large batches hide defects and make rollback a project instead of an action. |

> **Rule:** If you adopt nothing else, adopt P1, P3, and P6. A real contract, an independent check, and evidence-based done will catch most failures on their own — the rest of the framework makes them systematic.

## 3  The loop

Work moves through seven stages and returns. The first four stages are the forward path most teams already have. The closing loop — VERIFY, ACCEPT, and OBSERVE — is what traditional spec-driven work is missing, and it is the reason this framework exists. A loop that is not closed produces output; a closed loop produces readiness.

```text
INTAKE  →  SPEC  →  BUILD  →  VERIFY  →  ACCEPT  →  RELEASE  →  OBSERVE  →  back to INTAKE
```

| Stage | Inputs | Outputs | Owner | Exit criteria |
|---|---|---|---|---|
| 1. INTAKE | User need, bug report, metric signal, feedback, technical need | Prioritised backlog entry (Appendix A) with value, risk, and size class | Product owner | Entry is stated as a user outcome, ranked against the backlog, and accepted for spec work — or explicitly rejected / deferred with a reason. |
| 2. SPEC | Backlog entry; relevant ADRs; existing specs and test bed | Feature spec (Appendix B) with testable acceptance criteria and a test plan (Appendix D) | Spec author; approved by product owner | Gate 1 passed and signed. Every acceptance criterion is testable. Referenced ADRs are current. |
| 3. BUILD | Approved spec; ADRs; test bed | Working code; builder tests added to the test bed; draft traceability entries; spec amendments if needed | Builder agent; tech reviewer oversees | Gate 2 passed and signed. Every acceptance criterion is addressed by code and at least one test. |
| 4. VERIFY | Spec; deliverable; test bed — not the builder's reasoning | Verification report (Appendix E) with evidence per criterion and adversarial test results | Verifier agent (independent) | Gate 3 passed and signed, or defects returned to BUILD with reproduction evidence. No criterion left untested. |
| 5. ACCEPT | Verified feature in a realistic environment; acceptance criteria | Signed acceptance, or a specific list of gaps returned to SPEC or BUILD | Product owner | Gate 4 passed and signed. Product owner has used the real feature against every criterion — not reviewed a summary of it. |
| 6. RELEASE | Accepted feature; release readiness checklist; rollback plan | Production release behind a flag / staged rollout; changelog entry (Appendix N) | Release owner; signed by product owner | Gate 5 passed and signed before anything goes live. Rollback tested, monitoring live, comms sent. |
| 7. OBSERVE | Production metrics, errors, user feedback during the observation window | Observation log (Appendix L); new backlog entries, bug specs, or spec amendments | Release owner; product owner reviews | Observation window completed with no unresolved severity-1/2 issue, or issues converted into tracked backlog entries. Loop closes back to INTAKE. |

### 3.1  Loop rules

- **No stage skipping.** Work cannot jump from BUILD to RELEASE because it 'looks fine', and cannot skip OBSERVE because the release 'went smoothly'. Skipping a stage is how the loop re-opens.
- **Backward flow is normal and cheap.** VERIFY returning work to BUILD, or ACCEPT returning work to SPEC, is the loop working — not a failure to hide. Log the return; the metrics in Section 11 depend on it.
- **One spec, one loop.** A spec travels the loop as a unit. Do not bundle several specs into one verification or one acceptance; bundling is batching, and batching hides which spec failed.
- **Timebox the human stages.** Acceptance and gate sign-offs are the scarce resource (P2). Set an explicit service-level expectation — for example, acceptance within one working day of verification — and treat breaches as a loop-health problem, not a personal one.

> **The closing loop, precisely:** VERIFY proves the build matches the spec. ACCEPT proves the spec matches the need. OBSERVE proves both survived reality. All three are required; each catches a different class of failure, and none substitutes for another.

### 3.2  Spike track — exploring before a spec exists

Some questions cannot be specified before someone tries something: will this library handle our load, can this API do what we need. Forcing that work through the gates produces fake specs. Doing it outside the framework produces prototype code that quietly ships. A spike is the permitted middle path.

- **What it is:** a time-boxed experiment, two days at most, that answers one stated question. Work type `Spike` (Section 14.3), recorded on Appendix P.
- **Where it lives:** `spikes/SPIKE-###/`, created by `cl-sdd new-spec SPIKE-### "<question>" --type spike`.
- **No gates:** a spike is not a delivery, so it passes no gates and needs no verifier.
- **It never ships:** production code may not import from `spikes/`. `cl-sdd ci` fails the pull request if any Python file outside `spikes/` imports the `spikes` package. The check reads Python only; other languages need their own guard. To use what a spike learned, write a spec and build it again through the loop.
- **Its only output is a decision:** a spec raised (SPEC-###) or a recorded "no" with the reason, written on the Appendix P record by the person who decided.

## 4  The five gates — sign-off, none skippable

Gates are the loop's control points. A gate is not a meeting and not a status update: it is a decision, made by a named signer, on named evidence, recorded in the Gate Sign-off Log (Appendix H). Five rules apply to every gate:

**1.  Named signer.** Each gate has exactly one accountable signer (see the RACI tables). A gate signed by 'the team' is unsigned.

**2.  Evidence before signature.** The signer reviews the evidence listed for that gate. Signing on a verbal summary is rubber-stamping (Section 13).

**3.  No retroactive signing.** A gate is signed when the work passes it, not reconstructed afterwards for an audit.

**4.  No skipping, no merging.** Urgency changes priority, not process. A hotfix uses the same gates, faster — with a smaller spec, not no spec.

**5.  A failed gate returns work, with reasons.** The signer records what failed and what evidence would pass. Vague rejection ('not ready') is not a gate outcome.

### 4.1  Gate 1 — Spec gate

**Question it answers:** Is this spec complete, unambiguous, and testable enough that a builder who never speaks to the author could implement it correctly?

- **Evidence required:** the spec (Appendix B); completed Acceptance Criteria Checklist (Appendix C); test plan (Appendix D); list of ADRs the spec touches, each confirmed current.
- **Pass criteria:** every acceptance criterion is testable (a verifier could pass or fail it from observation); scope and non-scope are explicit; edge cases and error behaviour are specified, not left to the builder; dependencies and risks are named.
- **Automatic fail:** any acceptance criterion written as an aspiration ('fast', 'user-friendly', 'robust') with no observable test; any referenced ADR that is stale or contradicted without a superseding ADR.

| Activity | Product owner | Spec author | Builder | Verifier |
|---|---|---|---|---|
| Draft spec and criteria | C | R | C | C |
| Confirm ADRs current | A | R | I | I |
| Sign Gate 1 | A / R (signer) | C | I | I |

*RACI key: R = Responsible (does it), A = Accountable (signs / owns the decision), C = Consulted, I = Informed. The signer is always the Accountable party.*

### 4.2  Gate 2 — Build gate

**Question it answers:** Is the build complete against the spec — code and tests landed, every criterion addressed, nothing extra smuggled in?

- **Evidence required:** code change / pull request; builder test results from the test bed; draft traceability matrix showing each criterion mapped to code and tests; any spec amendments (Appendix K) raised during build, already approved.
- **Pass criteria:** every acceptance criterion is addressed; no out-of-scope behaviour added; new tests are committed to the test bed, not left local; code follows the ADRs the spec references.
- **Automatic fail:** a criterion with no test; an unapproved deviation from the spec discovered in the diff; tests disabled or skipped to make the run green.

| Activity | Tech reviewer | Builder agent | Spec author | Product owner |
|---|---|---|---|---|
| Implement + write tests | C | R | C | I |
| Review diff vs. spec | R | C | C | I |
| Sign Gate 2 | A / R (signer) | I | I | I |

### 4.3  Gate 3 — Verification gate

**Question it answers:** Does the deliverable actually satisfy the spec — demonstrated by an independent verifier who tried to break it?

- **Evidence required:** verification report (Appendix E) with a pass/fail result and evidence for every acceptance criterion; adversarial test results; full test-bed run output; defect list with reproductions for anything that failed.
- **Pass criteria:** every criterion verified with evidence; adversarial and negative cases exercised; no open severity-1 or severity-2 defect; regression suite green.
- **Automatic fail:** verification performed by the builder or by an agent that saw the builder's reasoning; any criterion marked 'assumed pass'; evidence replaced by a summary claim.

| Activity | Verifier agent | Builder agent | Tech reviewer | Product owner |
|---|---|---|---|---|
| Verify + adversarial tests | R | I | C | I |
| Fix verified defects | C | R | I | I |
| Sign Gate 3 | R (reports) | I | A / R (signer) | I |

*Note: the verifier produces the evidence; the tech reviewer signs the gate on that evidence. Where no separate tech reviewer exists (solo setup, Section 12), the product owner signs Gate 3 — but never the builder, human or agent.*

### 4.4  Gate 4 — Acceptance gate

**Question it answers:** Does the real feature, used by the product owner, do what the need actually required?

- **Evidence required:** the working feature in a production-like environment; the acceptance criteria list, worked through live; the Gate 3 verification report and its acceptance script; the updated behaviour doc for the spec's feature area (Section 7.4).
- **Pass criteria:** product owner has personally exercised every criterion, or the sample the sampling rule below allows; the feature solves the original intake problem, not merely the spec's letter; any gap is recorded as a spec amendment or a new backlog entry — not fixed informally on the spot.
- **Automatic fail:** acceptance by proxy (someone else tried it); acceptance of a demo, mock, or video instead of the real feature; acceptance skipped because 'tests passed' — tests prove the code works, acceptance proves the product works.

| Activity | Product owner | Verifier agent | Builder agent | Release owner |
|---|---|---|---|---|
| Acceptance demo (live feature) | C | R | I | I |
| Use feature vs. criteria | R | C | I | I |
| Sign Gate 4 | A / R (signer) | I | I | I |

**Acceptance at agent speed.** Agents can produce verified features faster than a product owner can accept them. Three rules keep Gate 4 real without making it the bottleneck:

- **Keep specs small.** Aim for seven acceptance criteria or fewer per spec. A spec with more is usually two specs (P7): split it at Gate 1.
- **Use the acceptance script.** `cl-sdd verify` asks the verifier for an acceptance script — numbered steps per criterion: setup, action, expected observable result — and copies it to `specs/SPEC-###/verification/acceptance-script.md`. The product owner follows it against the real feature; for a well-sized spec that takes minutes. The script tells the product owner what to check. It is not evidence that anything was checked.
- **Sampling rule.** A criterion is eligible for sampling if it belongs to a Tier 3 spec, or is a Tier 2 criterion marked Criterion Type `Deterministic` (Appendix C.2), and in either case is covered by a passing referee test (a held-out test written independently of the builder) or a passing verifier adversarial test recorded in the verification report. For the eligible criteria in a spec, the product owner may exercise a sample of at least one in three (and never fewer than one), chooses the sample before reading the per-criterion results, or at random (for example seeded by the deliverable hash), lists the sampled criteria in the acceptance record, and records with the Gate 4 decision how the sample was chosen. Criteria that are not eligible are always exercised. Tier 1 criteria are never sampled.

### 4.5  Gate 5 — Release gate

**Question it answers:** Can this go live safely, be watched properly, and be undone quickly if reality disagrees?

- **Evidence required:** completed Release Readiness Checklist (Appendix I); tested rollback plan (tested, not just written); migration test result if data changes; monitoring and alerting confirmed live; changelog entry (Appendix N); user communication drafted/sent where behaviour changes.
- **Pass criteria:** rollback has been rehearsed on a staging or equivalent environment; the full E2E regression suite is green; the observation window and its owner are scheduled before release, not after.
- **Automatic fail:** no rollback plan, or a rollback plan nobody has run; monitoring 'to be added after launch'; release attempted outside the agreed window without an explicit exception signed by the product owner.

| Activity | Release owner | Product owner | Tech reviewer | Verifier agent |
|---|---|---|---|---|
| Prepare release + rollback test | R | I | C | C |
| Confirm monitoring + comms | R | C | C | I |
| Sign Gate 5 | R (prepares) | A / R (signer) | C | I |

## 5  Roles and separation of duties

| Role | Who | Owns | Never does |
|---|---|---|---|
| Product owner | Human, always | Intake priorities; spec approval; acceptance; release decision. Sole signer of Gates 1, 4, and 5. | Delegate acceptance or release sign-off to an agent. |
| Spec author | Human or agent; always human-reviewed | Drafting the spec, acceptance criteria, and test plan from the intake entry and ADRs. | Approve their own spec — Gate 1 belongs to the product owner. |
| Builder agent | Agent (a human developer follows the same rules when building) | Implementing exactly what the spec says; writing builder tests; raising amendments when the spec is wrong or incomplete. | Verify its own work, mark its own work done, or silently deviate from the spec. |
| Verifier agent | Agent, independent of the builder | Checking the deliverable against the spec only; running the test bed; adding adversarial tests; producing evidence. | See the builder's prompts, reasoning, or intermediate steps; fix defects itself instead of reporting them. |
| Tech reviewer | Human | Gate 2 review (diff vs. spec) and Gate 3 sign-off on the verifier's evidence; ADR quality. | Review code they wrote for the same spec. |
| Release owner | Human (may be the product owner in small teams) | Release preparation, rollback rehearsal, rollout, observation window, observation log. | Release before Gate 5 is signed. |
| Human reviewer (backstop) | Human | Sampling agent work outside the flow — spot-checking verifications, reviewing metrics, auditing the test bed and ADR freshness. | Become a routine step in every loop; the backstop samples, the gates control. |

### 5.1  Separation-of-duties rules (explicit, non-negotiable)

**1.  Builder ≠ verifier.** The agent or person who built a spec never verifies it. Use a separate agent instance, a separate session, and a separate context containing only the spec and the deliverable.

**2.  Author ≠ approver.** Whoever drafts a spec does not sign Gate 1 for it.

**3.  Preparer ≠ release signer.** Whoever prepares a release does not alone authorise it; Gate 5 requires the product owner's signature.

**4.  Defect finder ≠ defect fixer (for verification defects).** The verifier reports; the builder fixes; the verifier re-verifies the fix. The verifier does not patch code and then pass its own patch.

**5.  One person may hold several roles — except conflicting pairs.** In a solo setup the same human may be product owner, spec author, tech reviewer, and release owner. The conflicting pairs above still hold, and the builder/verifier split must hold even when both are agents run by the same human: separate sessions, verifier blind to builder reasoning.

**6.  Check the verifier, too.** A blind verifier can still be a weak one.

- **Mutation catch rate:** `cl-sdd mutate SPEC-###` seeds small defects into the spec's Python code and reports what fraction the test bed — builder tests plus the verifier's adversarial tests — catches. A low or falling rate means the tests are not testing behaviour. It is a measurement, not a gate: track it per spec and act on the trend.
- **Black-box mode for Tier 1:** `cl-sdd verify --black-box` withholds the source code. The verifier tests the running application over HTTP against the spec and its contracts, so it cannot be anchored by how the code was written.
- **Same-vendor blind spots:** a verifier on the same model family as the builder tends to share its blind spots, however well the contexts are separated. For Tier 1, verify with a model from a different vendor where you can. The tooling is vendor-neutral by configuration — an adapter is a command template — but only the Claude Code adapter ships today, and cross-vendor verification has not been demonstrated with it.

> **Why the verifier is blind:** a verifier that can see how the builder solved the problem tends to verify the solution instead of the spec — re-checking the builder's logic rather than testing the required behaviour. Blindness is what makes verification independent rather than a second reading of the same assumptions.

## 6  Testing as a continuous bed — not a phase

Testing in CL-SDD is not a stage between BUILD and RELEASE. It is a permanent, growing asset — the test bed — that every stage contributes to and every stage depends on. Each feature arrives with its own tests, each enhancement extends the tests that already exist, and each bug fix permanently adds the test that would have caught the bug. Over time the bed becomes the product's E2E regression suite: an executable memory of every behaviour the product has ever promised. When an agent changes shared code at generation speed, the bed is what finds out — immediately — what broke.

### 6.1  Every spec carries its test plan

A spec is incomplete without its test plan (Appendix D), written at SPEC time and approved at Gate 1 — not invented during build. The test plan covers, for that feature:

- **Unit tests:** the smallest behaviours — functions, rules, calculations, transformations — including boundary values.
- **Integration tests:** the feature working with the components it touches — APIs, data stores, queues, external services (with test doubles where the real service is not deterministic).
- **End-to-end (E2E) tests:** the complete user journey the feature exists to serve, through the real interface, on seeded data.
- **Edge cases:** empty states, maximum sizes, concurrent use, interrupted flows, unusual but valid inputs.
- **Negative cases:** invalid inputs, missing permissions, failed dependencies, malformed data — and the exact error behaviour the spec requires for each.

> **Rule:** A test plan that only covers the happy path fails Gate 1. The negative and edge cases are where agent-built features most often diverge from the spec.

### 6.2  Who writes which tests

| Test type | Written by | When | Purpose |
|---|---|---|---|
| Spec-derived tests (unit, integration, E2E) | Builder agent | During BUILD, alongside the code | Prove the implementation satisfies each acceptance criterion. |
| Adversarial tests | Verifier agent | During VERIFY | Try to break the feature: inputs and sequences the builder did not consider, criteria interpreted strictly, abuse and misuse cases. |
| Regression tests for defects | Builder agent, verified by verifier | With every bug fix | Reproduce the bug first (test fails), fix, then keep the test forever (test passes). |
| Enhancement extensions | Builder agent | With every enhancement | Extend the existing tests for the changed behaviour; add new ones for new behaviour. Never fork a parallel test set for the same feature. |

### 6.3  The bed is cumulative — the growth rules

**1.  Add, never replace.** A new feature's tests join the suite permanently. Deleting a test requires a reason recorded in the change (behaviour intentionally removed, with the spec or ADR that removed it).

**2.  Enhancements extend.** When a feature changes, its existing tests are updated to the new specified behaviour and new tests are added for the delta. The suite always describes current intended behaviour.

**3.  Every bug earns a test.** No bug fix is complete until a regression test exists that failed before the fix and passes after it. A fix without that test will regress silently later — usually during an unrelated agent build.

**4.  The suite is the regression suite.** There is no separate 'regression testing' activity before a release. The bed, run in full, is the regression check — which is why it must stay green and fast enough to run in full (Section 6.4).

5\.  Retire obsolete tests cleanly. When a feature or flag is formally sunsetted via a Cleanup Spec (Section 9) and logged under Removed / deprecated in Appendix N, archive its obsolete tests in the same commit with the spec ID. Never leave dead-flag tests running indefinitely or delete tests silently without an Appendix N record.

### 6.4  Split the bed into three suites so it can actually run

| Suite | Contents | Runs | Target |
|---|---|---|---|
| Fast suite | Unit tests and fast integration tests | On every change / every commit or agent build | Minutes. A red fast suite stops the build; nothing proceeds on a red fast suite. |
| Integration suite | Cross-component and service integration tests | On every merge to the main branch and before verification | Tens of minutes. Must be green for Gate 3. |
| E2E suite (full regression) | All E2E journeys plus the full bed | Before every release (Gate 5) and on a scheduled nightly run | Green in full for release. Runtime is tracked as a metric; if it grows too slow to run, that is a loop-health defect to fix, not a reason to run it less. |

### 6.5  Coverage is tracked per feature area, not as one number

A single global coverage percentage hides exactly the gaps that matter. Track coverage per feature area — for each area: which acceptance criteria have tests, which E2E journeys exist, and when the area's tests last changed. Review the per-area view at the loop review (Section 10). An area with active development and flat test growth is accumulating untested behaviour, whatever the global number says.

### 6.6  Flaky tests: quarantine, never ignore

- A flaky test (fails intermittently without a code change) is quarantined immediately: tagged, removed from the gating run, and logged as a defect against the test bed itself.
- Quarantine is a state with an expiry, not a bin. Within one cycle (one release or one week, whichever is sooner) the owner makes a fix-or-delete decision: fix the test or the underlying non-determinism, or delete the test and record what behaviour is now uncovered.
- A quarantined test still runs in a non-gating job so its behaviour is visible. Silently ignored or permanently skipped tests are test-bed rot (Section 13).
- Track flake rate as a metric (Section 11). A rising flake rate means the bed is losing trust — and a bed nobody trusts gets bypassed, which re-opens the loop.

### 6.7  Test data and environments

- **Seeded and deterministic:** tests run on known seed data with known expected results. A test whose outcome depends on the time of day, live external data, or run order is a defect in the test.
- **Resettable:** every run can reset the environment to the seed state. Tests never depend on a previous test's leftovers.
- **Defined environments:** name the environments (for example: local, CI, staging/production-like, production) and state which suites run where. Verification (Gate 3) runs in a production-like environment; acceptance (Gate 4) uses the real feature in a realistic environment.
- **Secrets and personal data:** test data is synthetic. Real credentials and real personal data never enter the test bed.

> **Rule:** A feature is not done until its tests are in the bed and the full suite is green. Not 'tests written', not 'tests pass locally' — in the bed, in the shared run, green, with evidence attached to the traceability matrix.

## 7  Architecture Decision Records and design decisions

Agents build on whatever context they can find. If a design decision lives in a chat thread or a departed contributor's memory, the next builder will re-decide it — differently, and silently. ADRs make decisions findable, current, and binding: the design's equivalent of the spec's contract for behaviour.

### 7.1  The ADR rules

- **Location and format:** ADRs live in the repository under docs/adr/, numbered sequentially and dated (for example 0014-use-queue-for-notifications.md), using the ADR Template (Appendix F).
- **Required content:** context (the forces and constraints), the decision, alternatives considered and why they lost, and consequences (positive, negative, and follow-up work created).
- **Status lifecycle:** Proposed → Accepted → Superseded (by ADR-NNNN) or Deprecated. An accepted ADR is binding until it is superseded. ADRs are never edited in place to change a decision — a changed decision is a new ADR that supersedes the old one, preserving the history.
- **What earns an ADR:** any decision a future builder could plausibly contradict without knowing it existed — technology and library choices, data models, API contracts, integration patterns, security and tenancy models, performance trade-offs, and deliberate non-goals.

### 7.2  Specs and ADRs stay consistent — in both directions

- Every spec lists the ADRs it touches (relies on, extends, or is constrained by). Gate 1 checks that each referenced ADR is accepted and current.
- If a feature contradicts an ADR, there are exactly two legal moves: change the feature to fit the ADR, or supersede the ADR with a new ADR (with its own review) and then proceed. Silent drift — building against an ADR and updating nothing — is forbidden (Section 13).
- If a build discovers the spec itself is wrong, the fix is a spec amendment (Appendix K), approved before the deviating build proceeds — the spec is updated, not bypassed. The same applies to design decisions made during build: if the decision is significant, it becomes an ADR; if it changes specified behaviour, it becomes an amendment first.

### 7.3  ADR review cadence

Once per release, or monthly if releases are less frequent, the tech reviewer (or product owner in a solo setup) runs an ADR review:

**☐**   Every ADR marked Accepted still describes how the system actually works (spot-check against the code).

**☐**   ADRs contradicted by recent work are superseded properly, with the new ADR linked both ways.

**☐**   Stale ADRs (describing removed components or abandoned approaches) are marked Deprecated with a reason.

**☐**   Decisions made in the period that should have been ADRs are written up now — late is better than never.

**☐**   ADR freshness count is recorded for the metrics in Section 11.

### 7.4  Living behaviour docs — the current-state picture

Specs describe changes and ADRs describe decisions. Neither tells a new builder or a new team member how a feature area behaves today: after twenty specs have touched one area, the answer is spread across twenty folders and their amendments. A behaviour doc keeps that answer in one place.

- **One per feature area:** `docs/behaviour/<area>.md`, where `<area>` is the spec's Feature area field (Appendix B). Plain language: what the area does now, its rules and limits, and the spec IDs that established each behaviour. The repository's `docs/behaviour/README.md` gives a one-paragraph template.
- **Updated at Gate 4:** when the product owner accepts a spec, the area's behaviour doc is updated in the same change to describe the accepted behaviour. It states what is true, not what is planned.
- **Checked lightly:** `cl-sdd ci` warns, without failing, when a pull request changes the deliverable for a spec that names a feature area but does not touch that area's behaviour doc.
- **Not a substitute** for the spec, the test bed or the ADRs. If a behaviour doc and the tests disagree, find out which is wrong and fix it.

## 8  Traceability and Definition of Done

### 8.1  Traceability — the closing mechanism

Traceability is what turns 'we think it's done' into 'here is the proof, criterion by criterion'. Every acceptance criterion in every spec carries a row in the Traceability Matrix (Appendix H) linking:

| Link | What it proves |
|---|---|
| Criterion → Test(s) | The required behaviour is actually exercised, by named tests in the bed. |
| Criterion → Code | Where the behaviour is implemented (change / pull request / module). |
| Criterion → Verification result | An independent verifier passed or failed it, with evidence, on a date. |
| Criterion → ADR(s) | Which design decisions the implementation relies on. |

- Generate the matrix automatically where the tooling allows (from spec IDs, test metadata, and change links); maintain it manually where it does not. `cl-sdd trace SPEC-### --write` generates the criterion → test column into `specs/SPEC-###/traceability.md`; the other columns are still filled by hand. Auto-generated is better, but a maintained manual matrix beats an aspirational automated one that nobody checks.
- Criterion IDs are stable and never reused (for example SPEC-042-AC3). Tests and commits reference the IDs they serve.
- A criterion with an empty cell — no test, no code link, no verification result — is not done, whatever the builder reports. Gate 3 cannot pass with an incomplete row.

### 8.2  Definition of Done — three levels

'Done' without a level is how unverified work gets called finished. CL-SDD recognises exactly three levels, each with its own checklist (Appendix G):

| Level | Meaning | Signed off by |
|---|---|---|
| Story done | All acceptance criteria for the spec are implemented, tested in the bed, and independently verified with evidence attached. | Verifier evidence; tech reviewer at Gate 3 |
| Feature done | Story done, plus: product owner has accepted the real feature (Gate 4), documentation and changelog are updated, referenced ADRs are current. | Product owner at Gate 4 |
| Release done | Feature done, plus: Gate 5 passed, release observed in production for the defined observation window with no unresolved severity-1/2 issue, observation log completed. | Product owner / release owner after OBSERVE |

> **Rule:** Only 'release done' counts as shipped value in reporting. 'Story done' work is inventory, not progress — count it separately so a pile of built-but-unreleased features is visible, not hidden inside a progress number.

### 8.3  Enforcement — what the tooling checks, and what it does not

A rule nobody checks decays into a suggestion. CL-SDD ships a command-line tool, `cl-sdd` (Python standard library only, run as `scripts/cl-sdd <command>`), that turns part of the framework into checks. This section lists exactly which rules are checked, where, and what remains a human responsibility. A rule that is not in the first table is not enforced by the tooling.

| Rule | Command | What it checks | Where it runs |
|---|---|---|---|
| P1 — every change names a spec | `cl-sdd ci` (spec-id) | The PR title or branch carries a SPEC-### or SEC-HOTFIX-### ID and `specs/<ID>/` exists. A PR whose title or branch contains `chore/adopt-cl-sdd` skips this check but fails if it changes the deliverable. | CI, every pull request, blocking |
| P6 — every criterion has a test | `cl-sdd trace SPEC-###` (also run inside `ci`) | Every acceptance criterion has at least one test under `tests/` tagged `SPEC-###-AC#` (test name, marker, docstring or comment). Fails on a criterion with no test, a tag for a criterion the spec does not define, and a spec with no criteria. Reads Python test files only. `--write` saves the Appendix H.1 matrix. | Locally; in CI through `ci`, blocking |
| P3 — independent, blind verification | `cl-sdd verify SPEC-###` | Builds a temporary workspace from an allowlist: spec Appendices B, C and D, contracts listed in Appendix B, referenced ADRs, and in white-box mode the deliverable and `tests/`. Never copies `.git`, log files, PR text or builder notes. Runs the fast and integration suites in the repository, then the verifier agent through the configured adapter (only `claude-code` ships). The report must contain a `Verdict:` line. Writes `specs/<ID>/verification/manifest.json`: deliverable hash, hashes of every workspace file, prompt hash, adapter, model, cost, duration and suite exit codes. A failing configured suite forces the verdict to Fail even if the agent said Pass; `agent_verdict` keeps the agent's own answer. Exit code 5 (pytest: no tests collected) is recorded as 5 and neither forces Fail nor counts as a pass; a runner that uses exit 5 for real failures would be misread. | Locally, opt-in: it costs model usage. CI does not run agents. |
| P3 — Tier 1 black-box verification | `cl-sdd verify SPEC-### --black-box` | Copies no source. Starts the application from `[app].start`, waits for its health path, and gives the verifier the base URL (also in `CL_SDD_BASE_URL`). Adversarial tests are saved to `tests/e2e/adversarial/<ID>/` and skip when the URL is not set. The application's process tree is always stopped afterwards. | Locally, opt-in |
| Gate 3 — the verdict applies to this code | `cl-sdd ci` (verify-binding) | If the PR changes the deliverable (`[verify].deliverable`): a manifest exists, its verdict is Pass, and its deliverable hash equals the current code's. Code changed after verification fails the check. This proves the committed manifest is consistent with the code, not that `cl-sdd verify` produced it (see Not enforced). | CI, every pull request, blocking |
| Spikes never ship | `cl-sdd ci` (spike-guard) | No Python file outside `spikes/` imports `spikes`. | CI, every pull request, blocking |
| One source for agent rules | `cl-sdd sync-rules` (`--check` also runs inside `ci`) | `CLAUDE.md`, `AGENTS.md` and `.cursor/rules/cl-sdd.mdc` are generated from `rules/cl-sdd-rules.md`; the check fails if a generated file (one carrying the GENERATED header line) is out of date. A missing file, or an existing file without the header (unmanaged, e.g. rules hand-merged into your own `CLAUDE.md`), is never overwritten and only warns. | Locally; in CI through `ci`, blocking for stale generated files |
| Behaviour docs kept current | `cl-sdd ci` (behaviour-doc) | The PR changes the deliverable for a spec with a feature area but not `docs/behaviour/<area>.md`. | CI, warning only |
| P4 — the test bed stays green | `scripts/run-suite.sh` | Runs the fast suite (Gate 2 job) and the integration suite (Gate 3 job) on every pull request, and the E2E suite nightly. A suite with no test files, or whose command exits 5 (no tests collected), is reported and not failed — it is not a pass. | CI |
| Gate status from records | `cl-sdd gates SPEC-###` | Reads merged pull requests, reviews and production deployments through the GitHub CLI, plus the repository. Reports each gate as passed, pending or failed; anything it cannot prove is pending. | Locally (needs `gh` signed in) |
| Test-bed strength | `cl-sdd mutate SPEC-###` | Seeds small defects (flipped comparisons and boolean operators, a dropped `not`, an integer off by one, a guard's `raise` replaced by `pass`) into a copy of the spec's Python files and reports the share the tests catch. The unmutated baseline must pass, and a canary run proves the tests exercise the mutated copy. A measurement, not a gate: it exits 0 whatever the score. | Locally, optional |
| Scaffolding | `cl-sdd new-spec` | Creates a spec folder from the templates, or a spike folder with `--type spike`. | Locally |

**Gates mapped to GitHub records.** `cl-sdd gates` reads the profile from `cl-sdd.config.toml`. For team, regulated and oss:

| Gate | GitHub mechanism (configure on the repository) | Signer | What `cl-sdd gates` checks |
|---|---|---|---|
| 1 Spec | The PR that adds `specs/SPEC-###/` is merged, with required CODEOWNERS approval on `specs/` | Product owner | A merged PR to the default branch touched `specs/<ID>/Appendix-B*`. It does not check who approved. |
| 2 Build | Implementation PR: `cl-sdd ci` green and required approval from the tech reviewer | Tech reviewer | The latest merged PR that changed the deliverable and names the spec ID in its title or branch has an approving review from someone other than its author. |
| 3 Verify | The same PR: verification manifest present, deliverable hash matches, verdict Pass; tech reviewer approval | Tech reviewer | The manifest's hash equals the deliverable at that PR's merge commit, the verdict is Pass, and the PR has a non-author approval. |
| 4 Accept | Acceptance record `specs/SPEC-###/acceptance.md` committed through a PR the product owner approves | Product owner | The committed `acceptance.md` contains a `Decision: Accepted` line; the signer shown is the commit author. It does not check who approved the PR. |
| 5 Release | GitHub Environment `production` with a required reviewer | Product owner | The latest deployment to `production` has status success; it shows who created that status. It does not check the environment's protection rules. |

For solo-lite (GitHub does not allow approving your own pull request):

| Gate | GitHub mechanism (configure on the repository) | Signer | What `cl-sdd gates` checks |
|---|---|---|---|
| 1 Spec | The owner merges the spec PR | Owner | As for team. |
| 2+3 Build and Verify | One combined check: `cl-sdd ci` (traceability and the hash-bound verification manifest) green before the owner merges | Owner | The manifest's hash equals the deliverable at the merge commit and the verdict is Pass. No approval is required. |
| 4 Accept | `specs/SPEC-###/acceptance.md` committed by the owner, with the acceptance-script results | Owner | As for team. |
| 5 Release | GitHub Environment `production` with the owner as required reviewer | Owner | As for team. |

Limits of `gates`: it reads at most 200 merged pull requests, and if the history is longer, or a pull request lists 100 or more files, Gates 2 and 3 show pending because the latest implementation PR cannot be proved. Gates 2 and 3 are judged on the most recent merged PR that changed the deliverable and names the spec ID in its title or branch (the same ID matching `cl-sdd ci` uses); a PR for another spec never passes this spec's Gates 2 and 3. Gate 4 reads the committed `acceptance.md` at the local `HEAD`, so run `cl-sdd gates` on an up-to-date default branch. With this mapping the GitHub records are the sign-off record, and `cl-sdd gates` prints their current state; a hand-kept Appendix H.2 log is optional.

**Not enforced by the tooling.** Say this plainly to anyone piloting CL-SDD:

- **Human judgement at Gates 1, 4 and 5.** The tooling can show that a PR was merged or approved and that an acceptance record exists. It cannot show that the spec is good, that the product owner used the feature, or that the decision was sound.
- **That reviewers read what they approve.** An approval on a PR is recorded; reading the diff and the verification report is not.
- **Acceptance discipline.** The sampling rule in Section 4.4, and whether the acceptance script was actually followed, are not checked.
- **ADR conformance** beyond what the tests happen to check.
- **Policy-as-Code scanners.** The CI step for SAST, DAST, secrets, SBOM, IaC and AgBOM checks is a placeholder; wire in your own tools. The `[security]` and `[governance]` settings in `cl-sdd.config.toml` are declarations: no command reads them.
- **That `cl-sdd verify` actually ran.** The verification manifest is not signed. CI proves the committed manifest is consistent with the code (verdict Pass, matching deliverable hash), not that `cl-sdd verify` produced it: anyone with write access, including a builder agent, could write a Pass manifest with the right hash. CODEOWNERS on `specs/*/verification/` and human review of the manifest and report are the control.
- **Adoption pull requests.** A PR whose title or branch contains `chore/adopt-cl-sdd` skips the spec checks and may change specs, workflows, rules and the tool itself; it only may not change the deliverable. CODEOWNERS and branch protection are the control.
- **Blindness outside `cl-sdd verify`.** An agent run by hand, or in a session that has seen the build, is not blind by construction. Inside `verify`, the workspace limits what the verifier is given, not everything it could reach: the shipped adapter lets the agent run `python`, `pytest` and `curl`, so a verifier that ignored its instructions could read outside the workspace. The workspace is not an operating-system sandbox.
- **Same-vendor blind spots** (Section 5.1). Separate sessions of one model family are independent in context, not in training.
- **GitHub configuration.** CODEOWNERS, branch protection, required reviewers and the `production` environment are settings you make; the tooling reads their results but does not check that they are configured.
- **Languages other than Python** for test tagging, the spike guard and mutation testing.

## 9  Release process

**1.  One spec = one releasable unit.** Releases may group several release-ready specs for operational convenience, but each spec in the release has passed its own Gates 1–4 individually. Grouping never merges verification or acceptance.

2\.  Feature flags by default with mandatory TTL. New behaviour ships behind a flag so release (deploying code) and exposure (users seeing it) are separate decisions. Every flag carries a mandatory TTL / Sunset Date at Gate 5; once 100% rollout stabilizes past the observation window, a Cleanup Spec is queued to remove the dead toggle branch and obsolete tests.

**3.  Fixed release window.** Releases happen in an agreed window (for example, a set day/time each week, or daily at a set hour). A predictable window makes Gate 5 a routine instead of a negotiation, and keeps observation windows staffed. Exceptions require the product owner's explicit sign-off.

**4.  Staged / canary rollout.** Expose to a small slice first (internal users, a percentage, one segment), watch the agreed signals, then expand. Define the expansion criteria and the abort criteria before the rollout starts.

**5.  Rollback tested before release.** The rollback — flag off, redeploy previous version, reverse migration — is rehearsed before Gate 5. A rollback that has never been run is a hypothesis, and production incidents are a bad time to test hypotheses.

**6.  Short, owned observation window.** Every release has a defined window (hours to days, proportionate to risk) with a named owner watching errors, key metrics, and user feedback, recorded in the Observation Log (Appendix L).

**7.  OBSERVE feeds INTAKE.** Everything the window surfaces — errors, metric movements, feedback, near-misses — becomes a backlog entry, a bug spec, or a spec amendment. Observation that produces no entries and no explicit 'all clear' has not happened.

### 9.1  Hotfixes

A hotfix compresses the loop; it does not skip it. Minimum hotfix path: a one-paragraph bug spec (Appendix J serves as the spec), builder fix with a regression test that reproduces the bug, independent verification of the fix, product owner acceptance (which may be lightweight for a pure restoration of prior behaviour), Gate 5 with a tested rollback, and a shortened observation window. Record the compressed path in the sign-off log so the exception is visible in the metrics.

### 9.2  Stateful Schema & Zero-Downtime Migrations (Expand-and-Contract)

Breaking database or state changes cannot rely on destructive reverse migrations during live traffic. Split schema evolution across three separate specs and release windows: (1) Expand — add nullable columns/tables and dual-write code, safely reversible via flag-off; (2) Migrate — run idempotent background backfills verified by row-count and checksum parity; and (3) Contract — drop legacy columns and old code paths only after the rollback window closes. Automated lock-time checks must pass before Gate 5.

## 10  Ceremonies — async-first replacements

CL-SDD keeps Agile's intent — align, inspect, adapt — and drops its meeting mechanics. All four replacements are async by default; a synchronous session is called only when the async artefact shows a genuine disagreement or blocker.

| Replaces | CL-SDD ceremony | Cadence | Artefact / output |
|---|---|---|---|
| Sprint planning | Spec intake and prioritisation | Weekly, or when the backlog changes materially | Ranked spec backlog (Appendix A entries scored by value and risk). Output: the next specs authorised for SPEC, in order. No time-boxed commitment — the constraint is verification capacity, so the queue is sized to it. |
| Daily standup | Async agent status | Daily, written, no meeting | One short status per active spec: what ran, what passed, what is blocked, which gate it is waiting on and whose signature it needs. Blockers older than one cycle are escalated to the product owner. |
| Sprint review | Acceptance demo | Per feature, at ACCEPT | The verifier demonstrates the live feature against the acceptance criteria, criterion by criterion. Output: Gate 4 sign-off or a specific gap list. Stakeholders may attend; the product owner's use of the feature is the decision point. |
| Retrospective | Loop review | Per release | Loop Review record (Appendix M). One question: where did the loop leak — spec gap, verification miss, acceptance skipped, test-bed gap, ADR drift? Output: exactly one process fix, owned and dated. One fix per cycle, actually applied, beats a list of ten aspirations. |

## 11  Metrics for loop health

Measure the loop, not the output volume. Ten metrics (six core flow metrics plus four enterprise agentic, security, and FinOps metrics), reviewed at each loop review. Targets below are starting points for a new adopter — set your own after the pilot (Section 12) and tighten them as the loop matures.

| Metric | Definition | Healthy signal | If it worsens, look at |
|---|---|---|---|
| Spec amendment rate | Amendments per spec, and % of specs amended after Gate 1 | Low and stable; most amendments early (SPEC/BUILD), few after VERIFY | Spec quality and intake clarity — authors are guessing at needs, or criteria are not testable. |
| Verification escape rate | Defects found at ACCEPT or in production that VERIFY should have caught, per release | Near zero for severity-1/2; trend falling | Verifier independence and adversarial testing — is the verifier blind? Is it testing behaviour or re-reading the build? |
| Regression suite health | Pass rate, flake rate, E2E suite runtime, quarantined-test count and age | Pass rate 100% on gating runs; flake rate under ~1%; no quarantine older than one cycle | Test-bed discipline (Section 6.6) and environment determinism. |
| Release cadence | Releases per period that reached 'release done' | Steady, small releases at the agreed window | Batching creep — specs being bundled, gates becoming bottlenecks. |
| Spec-to-release time | Elapsed time from Gate 1 sign-off to release done, per spec | Falling or stable; human wait time (acceptance, sign-offs) visible as a separate component | Where time actually sits — usually waiting on scarce human judgment, which argues for smaller specs, not more builders. |
| ADR freshness | ADRs past review date, contradicted, or stale, as a count and % of total | Zero contradicted; stale count addressed at every ADR review | ADR cadence (Section 7.3) and Gate 1 checks. |
| First-pass Gate 3 yield | % of specs passing independent verification on the first cycle without returning to BUILD | High and rising (\>80% for Tier 2/3 specs) | Spec ambiguity, missing Interface Contracts, or incomplete Context Manifests. |
| Circuit-breaker escalation rate | % of specs hitting the Max Retry Budget (2 or 3 cycles) and escalating to a human | Low (\<5% of active specs) | Context pollution, unpinned dependencies, or overly large specs (Spec bloat). |
| Policy-as-Code & AgBOM block rate | % of builds blocked at Gate 2/3 by SAST, DAST, secrets, SBOM, AgBOM, or Security Fitness Functions | Zero uncontained escapes; trend falling as agent rules mature | CLAUDE.md guardrail gaps or missing Security Fitness Functions. |
| Compute / token cost per released spec | Total LLM tokens and sandbox compute spend per spec reaching 'release done', by size class | Stable or falling within FinOps budget ceiling | Infinite retry loops, oversized Context Manifests, or unsplit specs. |

> **Rule:** Never metricise agent output volume (lines, features built, tasks closed) as a success measure. It rewards exactly the behaviour the loop exists to control: unverified generation.

## 12  Adoption

### 12.1  Minimum viable adoption — the non-negotiable core

Adopt these four elements first, completely, before adding anything else. Partial adoption of the core is the most common failure: gates without traceability become opinion, and a test bed without gate enforcement becomes decoration.

**☐**   The five gates, with named signers and the sign-off log (Appendix H) — including the builder/verifier split.

**☐**   Traceability: every acceptance criterion mapped to tests, code, and a verification result (Section 8).

**☐**   The cumulative test bed with the growth rules and flaky-test discipline (Section 6).

**☐**   ADRs in the repo for significant decisions, with the spec↔ADR consistency rule (Section 7).

### 12.2  Full adoption adds

- The full metrics set (Section 11) reviewed at every loop review.
- Fast / integration / E2E suite targets and per-feature-area coverage tracking (Sections 6.4–6.5).
- Formal ADR review cadence and freshness metric (Section 7.3).
- Staged/canary rollout with pre-agreed expansion and abort criteria (Section 9).
- Backstop sampling: the human reviewer spot-checks verifications and audits the bed and ADRs on a schedule (Section 5).
- Risk-Tiered Gate Calibration (Tiers 1–3) and ASC 350-40 CapEx/OpEx timestamp tracking (Sections 14.1 & 14.5).
- Blocking Policy-as-Code gates, MicroVM sandbox isolation, default-deny egress, and SHA-256 AgBOM pinning (Sections 14.2 & 14.7).
- Brownfield Legacy Characterization Track, bounded Context Manifests, and Expand-and-Contract migrations (Sections 9.2, 14.3 & 14.8).

### 12.3  How it scales

| Setup | How the roles and gates work in practice |
|---|---|
| Solo founder with agents | One human holds product owner, spec author, tech reviewer, and release owner. The builder and verifier are separate agent sessions; the verifier session receives only the spec and the deliverable. Gates are a checklist in the sign-off log, signed by the founder — the solo-lite profile (Section 0). This is the minimum viable setup — and the separation rules still apply in full. |
| Small team (2–10) | Product owner and tech reviewer are different people where possible. The verifier agent runs through `cl-sdd verify`, and CI checks that its Pass verdict applies to the code being merged (Section 8.3). Async status replaces standups entirely. Loop review per release, 30 minutes maximum, one fix. |
| Larger organisation | Gate signers are role-based and calibrated by Risk Tier (Tiers 1–3, Section 14.1). Traceability, Policy-as-Code scans, AgBOM digests, and OIDC/SLSA CAB bundles are tool-generated. Legacy changes run a Characterization Spec first; PMO tracks flow metrics and CapEx/OpEx gate timestamps rather than ranking teams. |

### 12.4  The pilot path

**1.  Pick one real feature** — small enough to finish in days, real enough to matter, with a product owner who will actually do acceptance.

**2.  Run it through every gate** using the appendices as-is. Do not optimise the process mid-pilot; note the friction instead.

**3.  Measure where the time went** — build time vs. verification time vs. waiting-for-signature time. This tells you your real bottleneck (almost always human judgment, per P2) and sizes your spec queue.

**4.  Hold the loop review** on the pilot alone: where did the loop leak? Fix that one thing in the templates or the process.

**5.  Then roll out** to the next features, keeping the core non-negotiable. Resist adding ceremony; add only what a measured leak justifies.

## 13  Anti-patterns and failure modes

The following are forbidden, not discouraged. Each entry gives the detection signal — how you will know it is happening — and the correction.

| Anti-pattern | Why it breaks the loop | Detection signal | Correction |
|---|---|---|---|
| Building without a spec | No contract means nothing to verify or accept against. | Code or changes with no spec ID. | Stop the work. Write the spec (even a short one) and restart from Gate 1. |
| Spec without testable criteria | Verification becomes opinion; acceptance becomes argument. | Criteria containing 'fast', 'easy', 'robust' with no observable test. | Fail at Gate 1. Rewrite each criterion as an observable pass/fail statement (Appendix C). |
| Builder marks its own work done | Self-grading removes the only independent check. | 'Done' claimed in a build report with no verification reference. | Done is only ever declared via the traceability matrix after Gate 3. |
| Builder–verifier collusion | Same agent/session builds and verifies, or verifier sees builder reasoning — verification echoes the build's assumptions. | Verifier context contains prompts or build logs; escape rate rising. | Separate sessions and contexts. Verifier receives spec + deliverable only. Audit periodically. |
| Skipping acceptance because tests passed | Tests prove the code works; acceptance proves the product works. Different claims. | Gate 4 signed without the product owner using the feature. | Gate 4 requires live use against criteria. No proxy, no demo-only acceptance. |
| Shipping without a rollback plan | The first production surprise becomes an outage instead of a reversal. | Gate 5 checklist with rollback 'to be figured out if needed'. | No tested rollback, no release. Rehearse it before sign-off. |
| Test-bed rot | A suite that is red, flaky, or routinely skipped stops defending anything — silently. | Red suite normalised ('it always fails there'); growing skip/quarantine lists. | Quarantine discipline (6.6); suite health is a release-blocking metric. |
| ADR drift | Code and recorded decisions diverge; the next builder follows the ADR and breaks the code, or follows the code and breaks the design. | ADRs contradicted by recent specs; freshness metric rising. | Gate 1 ADR check + per-release ADR review (7.3). Supersede, never drift. |
| Gate rubber-stamping | Signatures without evidence review turn gates into theatre. | Gates signed in batches, instantly, or after release. | Evidence-before-signature rule (Section 4). Backstop samples signed gates. |
| Spec bloat | Specs so large they cannot be verified or accepted as a unit — batching in disguise. | Specs with dozens of criteria spanning multiple features; long spec-to-release times. | Split the spec. One spec = one releasable, verifiable unit (P7). |
| Test / reward hacking | Builder weakens assertions, mocks the unit under test, or hardcodes outputs to pass tests without meeting the spec. | Verifier adversarial tests fail while builder tests pass; diff weakens existing assertions. | Fail Gate 3; ban modifying existing test assertions without an approved Spec Amendment. |
| Context stuffing / pollution | Dumping entire repos or unscreened external text into prompts degrades reasoning and opens prompt-injection paths. | High token spend, hallucinated APIs, or semantic-firewall flags. | Enforce bounded Context Manifests (Appendix B) and screen all external/MCP inputs via semantic firewall. |
| Brownfield blind mutation | Modifying untested legacy code directly causes silent regressions across coupled downstream systems. | Change spec raised against legacy module with zero characterization tests in the bed. | Block at Gate 1; run a Legacy Characterization Spec first, lock baseline tests into bed, then build. |
| Unpinned tool / shadow bypass | Running unverified MCP servers or outbound network calls exposes source code and secrets to exfiltration. | Missing AgBOM SHA-256 digest or egress policy violation in sandbox logs. | Enforce default-deny egress, ephemeral WIF credentials, and SHA-256 AgBOM verification at Gate 3. |

> **The common root:** every anti-pattern above re-opens the loop while appearing to close it — producing a stage's artefact (a signature, a test count, a 'done') without its substance. The backstop role and the metrics exist to catch exactly that.

## 14  Enterprise Governance, Risk-Tiering & Agile Transition

CL-SDD's seven-stage loop and five gates work out of the box for a single product team. Regulated enterprises face three additional constraints: audit and compliance proof that cannot rely on manual trust, high spec throughput that breaks uniform human gating, and organizational transition from Agile ceremonies, roles, and financial accounting. Section 14 wraps the core loop in an enterprise governance layer without changing the loop's underlying rules.

Everything in Section 14 is a set of reference controls, adopted per profile (Section 0). The regulated profile selects them by risk tier; other profiles may adopt individual controls or none. The `cl-sdd` tool does not implement them: microVM sandboxes, egress policy, workload identities, AgBOM pinning, policy scanners, OIDC/SLSA attestations and WORM storage are infrastructure you provide. Where a control below says 'must' or 'enforce', it describes the control as designed, not something the tooling does for you.

### 14.1  Risk-Tiered Governance (Dynamic Gate Calibration)

Applying identical human ceremony to every micro-spec creates a review bottleneck that forces Gate Rubber-Stamping (Section 13). Conversely, lightweight sign-offs fail regulatory scrutiny on critical systems. Every intake entry is assigned a Risk Tier at INTAKE (Appendix A) and confirmed at Gate 1, calibrating human sign-off depth to blast radius and regulatory exposure:

- **Tier 3 — Low Risk / Reversible:** Internal tools, UI copy, non-sensitive configuration, or read-only reporting on non-restricted data.
- **Tier 2 — Standard Business Logic:** Customer-facing features, core domain APIs, and stateful workflows that do not touch restricted data or regulated decision models.
- **Tier 1 — Regulated / High Blast Radius:** Restricted data (PII, PCI, PHI), authentication and authorization, financial ledgers and payments, shared core schemas, and regulated AI/ML decision systems (e.g., SR 11-7, EU AI Act high-risk, HIPAA, DORA).

| Control / Gate | Tier 3 (Low Risk / Reversible) | Tier 2 (Standard Business Logic) | Tier 1 (Regulated / High Blast Radius) |
|---|---|---|---|
| **Gate 1 — Spec** | Product owner (or delegated Tech Lead) signs. | Product owner signs; ADRs confirmed current. | Product owner plus InfoSec / Compliance sign-off on threat model and regulatory controls. |
| **Gate 2 — Build** | Automated policy checks + Tech Reviewer async diff check. | Automated policy checks + Tech Reviewer signs Gate 2. | Automated policy checks + mandatory two-person or senior architect review on diff and contracts. |
| **Gate 3 — Verify** | Blind Verifier Agent runs spec + adversarial tests; auto-passes if 100% green and 0 policy findings. | Blind Verifier Agent produces report; Tech Reviewer signs Gate 3. | Blind Verifier Agent + mandatory security/adversarial test suite; Tech Reviewer signs Gate 3. |
| **Gate 4 — Accept** | Batched PO acceptance at release boundary permitted. | Per-spec live PO acceptance against every criterion. | Per-spec live PO acceptance in staging + documented evidence capture for audit. |
| **Gate 5 — Release** | Automated release checklist + flag rollout; PO signs release window. | Full Appendix I checklist + rehearsed rollback; PO signs Gate 5. | Full Appendix I + automated CAB evidence packet + Compliance/Release Manager co-sign. |
| **Retry Circuit Breaker** | Max 3 Builder↔Verifier cycles before human escalation. | Max 3 Builder↔Verifier cycles before human escalation. | Max 2 Builder↔Verifier cycles before mandatory architect intervention. |
| **Audit Retention** | Standard Git & CI log retention (1 year). | Immutable CI attestation + SSO-signed gate log (3 years). | Cryptographic SLSA/OIDC provenance bundle archived in WORM storage (7+ years). |

> **Rule:** Risk tiering adjusts who signs and whether low-risk gates can be automated — it never eliminates independent verification (P3) or evidence-based done (P6).

### 14.2  Policy-as-Code & Regulatory Control Mapping

Manual architecture and security review boards cannot keep pace with agent-generated code. In enterprise CL-SDD, compliance requirements are codified as deterministic, non-bypassable checks inside Gates 2, 3, and 5:

- **1. Blocking Policy-as-Code Gates:** Before Gate 3 can be signed, the CI pipeline must attach passing machine-readable attestations for Static Application Security Testing (SAST), Dynamic Application Security Testing (DAST) with zero open critical/high findings, secrets scanning across code and seed fixtures, Software Bill of Materials (SBOM) and license compliance, and Infrastructure-as-Code (IaC) policy checks (encryption, least-privilege IAM, data residency).
- **2. Cryptographic & IAM-Bound Provenance:** Editable Markdown tables are insufficient for external auditors. Enterprise implementations bind Appendix H (Traceability Matrix and Gate Sign-off Log) to SSO/OIDC identities and immutable artifact hashes, forming a verifiable cryptographic chain: Spec Hash + ADR Hashes + Model/Prompt Hash + Policy Scan Hashes + Verifier Report Hash → OIDC-Signed Release Attestation.
- **3. Probabilistic Acceptance Criteria (AI & ML Workloads):** When a spec builds or modifies a non-deterministic component (RAG pipeline, LLM agent, risk-scoring model), binary Given / When / Then criteria in Appendix C are paired with Statistical Acceptance Criteria: Given \[versioned golden dataset ID\], When \[system executes N runs\], Then \[quality/accuracy metric \>= threshold\], \[p95 latency \<= limit\], and \[critical safety/hallucination/PII-leak violations = 0\]. The golden dataset and thresholds live in the permanent test bed.

### 14.3  Enterprise Context, Contracts & Brownfield Ingestion

Agents operating inside a multi-hundred-service enterprise fail when context is implicit or legacy behavior is undocumented. Three structural additions protect shared enterprise estates:

- **Machine-Readable Interface Contracts:** Any spec that exposes, consumes, or modifies an API, event stream, or shared table must reference versioned contract schemas (OpenAPI, AsyncAPI, GraphQL, Avro/Protobuf) in Appendix B. Contract compatibility tests run automatically in the integration suite so parallel specs cannot silently break downstream consumers.
- **Architectural Fitness Functions:** Enterprise ADRs (Section 7) are backed by executable fitness functions in the test bed that fail the build if an agent violates structural invariants — such as prohibited cross-domain database reads, missing structured audit events, or exceeded latency budgets.
- **Brownfield Legacy Characterization Track:** When an intake item modifies legacy code lacking automated test coverage, work is split into two sequential specs: (a) a Characterization Spec (WORK-TYPE: Legacy Characterization) where the Builder Agent captures current production inputs/outputs as characterization tests, verified against unmodified staging behavior and locked into the test bed at Gate 3; followed by (b) the functional Change Spec executed only after the characterization baseline is green.
- **Spike work type:** When the right change cannot be specified until something has been tried, raise a Spike (Work Classification: Spike) instead of a spec. It is time-boxed, lives in `spikes/`, passes no gates, can never ship — `cl-sdd ci` fails any PR whose production Python code imports from `spikes/` — and ends in a spec or a recorded 'no' on Appendix P (Section 3.2).

### 14.4  Agent Control Plane, Isolation & FinOps Guardrails

Enterprise Information Security and Finance require hard operational boundaries around autonomous execution:

- **Physical Verifier Isolation (Enforcing P3):** Builder and Verifier agents must execute in separate containers with distinct service identities. The Verifier's runtime workspace mounts only the approved Spec (Appendix B), Test Plan (Appendix D), referenced ADRs, and the compiled deliverable or staging endpoint. Commit messages, PR threads, build logs, and builder chain-of-thought traces are stripped from the Verifier's context window.
- **Least-Privilege Agent IAM:** Builder Agents hold write permissions strictly on ephemeral feature branches and isolated dev sandboxes — never main, never production secrets, and never the Gate Sign-off Log (Appendix H). Verifier Agents hold read-only access to the built artifact/staging environment and write permissions strictly to Verification Reports (Appendix E) and Adversarial Tests (Appendix D).
- **Retry Circuit Breakers & FinOps Caps:** Each spec carries an explicit Max Retry Budget (default: 3 Builder↔Verifier defect cycles; 2 for Tier 1) and token/compute ceiling. If a spec fails Gate 3 repeatedly on the same criterion, the loop halts automatically and escalates to the Tech Reviewer. Infinite agent retry loops indicate a defective spec or missing enterprise context — not a problem to solve with more tokens.

### 14.5  Transitioning from Traditional Agile (Roles, PMO & Accounting)

Enterprises stall when existing roles lack a clear landing zone or Finance loses auditability over software spend. The operating model transitions Agile roles, forecasting, and capitalization boundaries directly onto CL-SDD gates:

| Legacy Agile Role | CL-SDD Enterprise Role | Core Accountabilities & Gate Ownership |
|---|---|---|
| **Product Owner** | Product Owner (Contract & Outcome Owner) | Ranks INTAKE backlog; owns and signs Gate 1 (Spec), Gate 4 (Live Acceptance), and Gate 5 (Release). |
| **Business Analyst** | Spec Architect & Context Curator | Translates regulatory rules, edge cases, and domain ontologies into unambiguous Appendix B/C specs and data contracts. |
| **Scrum Master / Coach** | Loop Flow Manager | Tracks Section 11 flow metrics, clears human sign-off queues within SLA, enforces WIP limits, and facilitates Loop Reviews. |
| **Developer / Tech Lead** | Builder Supervisor & Tech Reviewer | Authors ADRs, supervises Builder agents, reviews diffs/contracts at Gate 2, and signs Gate 3 on verifier evidence. |
| **QA / SDET Engineer** | Adversarial Verification & Test-Bed Architect | Governs test-bed determinism, builds fitness functions, tunes Verifier adversarial prompts, and manages quarantined tests. |
| **Release / Change Mgr** | Release Owner & CAB Automation Lead | Owns rollout flags, rollback rehearsals, automated CAB packets, and post-release OBSERVE windows (Appendix L). |

- **Replacing Velocity with Flow & Capacity Forecasting:** PMO forecasting replaces story points and sprint velocity with three empirical measures from Section 11: (1) Human Sign-Off Capacity (specs cleared through Gates 1, 3, and 4 per week — the true throughput constraint), (2) Spec-to-Release Cycle Time by Size Class (S/M/L) segmented into agent execution time vs. human wait time, and (3) First-Pass Gate 3 Yield (% of specs passing independent verification without returning to BUILD).
- **CapEx / OpEx Software Capitalization Evidence:** Gate sign-off timestamps can support ASC 350-40 capitalisation evidence for internal-use software without story points; confirm treatment with your auditors. One mapping they may accept: Preliminary Project Stage (OpEx) covers INTAKE discovery and SPEC drafting prior to Gate 1; Application Development Stage (CapEx) runs from the immutable Gate 1 Sign-off timestamp through Gate 4 Sign-off; Post-Implementation / Operations Stage (OpEx) begins at the Gate 5 Sign-off timestamp and covers OBSERVE and defect remediation.

### 14.6  Multi-Squad Portfolio & Release Orchestration

When multiple teams run parallel CL-SDD loops against a shared enterprise platform:

- **Preserve Single-Spec Loops:** Each spec still passes Gates 1–4 independently (one spec, one loop). Teams never merge unverified specs into a shared integration branch to 'test them together later'.
- **Release Train Assembly & Integration Gate:** Specs scheduled for a shared release window declare cross-spec dependencies in Appendix B and merge sequentially onto a release candidate branch where the full E2E suite and cross-service contract suite run in full prior to Gate 5.
- **Automated CAB Packet (Zero-Meeting Change Approval):** At Gate 5, CI automatically assembles the signed Gate 1–4 attestations, green E2E suite run ID, Policy-as-Code scan summary, rehearsed rollback log, and named OBSERVE owner into an immutable CAB Evidence Bundle (Appendix O). Releases with a complete bundle qualify for Standard Pre-Approved Change execution without manual Change Advisory Board delays.

### 14.7  Security Controls & Vulnerability Containment

Application-level scans (SAST, DAST, secrets, and SBOM in Section 14.2) validate generated artifacts, but enterprises also face runtime risk from autonomous agents executing code and tool calls (SPEC → VERIFY) and operational exposure when zero-day vulnerabilities surface in production (OBSERVE → INTAKE). CL-SDD closes both gaps with two containment layers:

**A.** Agent Runtime Security & Blast-Radius Containment (SPEC → VERIFY):

- **1. Breaking the 'Lethal Trifecta' (Default-Deny Egress & Zero-Context Credentials):** An agent holding simultaneous access to private repositories, untrusted external text (issues, PR comments, MCP outputs), and outbound network access can be hijacked via indirect prompt injection to exfiltrate source code or secrets. Enforce Kubernetes NetworkPolicy (egress: \[\]) or proxy FQDN allowlists on every Builder and Verifier sandbox, permitting outbound calls strictly to pinned internal artifact registries and approved LLM endpoints. Issue short-lived, task-scoped workload identities (SPIFFE / Workload Identity Federation) injected at an external proxy boundary so raw credentials never enter agent containers or prompts.
- **2. Hardened, Ephemeral MicroVM Sandboxes (OWASP ASI05 Unexpected Code Execution):** Execute Tier 1 Builder and Verifier workloads inside microVM isolation (Firecracker or Kata Containers) rather than shared-kernel containers, enforcing read-only root filesystems (--read-only), dropped Linux capabilities (--cap-drop=ALL), process limits (--pids-limit), and strict 5–15 minute task TTLs. Mount harness configurations, hook files, and policy rules read-only outside the agent's writable workspace so an agent cannot weaken its own guardrails mid-run.
- **3. Semantic Firewalls & Supply-Chain Pinning (OWASP ASI01 Agent Goal Hijack, ASI04 Agentic Supply Chain Vulnerabilities, ASI06 Memory & Context Poisoning):** Screen all INTAKE tickets, external documentation, and MCP tool responses through a prompt-injection classifier / semantic firewall before context ingestion. Require SHA-256 cryptographic digest pinning for all MCP servers, agent skills, and CLI hooks, emitting a verifiable Agent Bill of Materials (AgBOM) alongside the software SBOM at Gate 3.
- **4. Code-Level Security Fitness Functions:** Extend Architectural Fitness Functions (Section 14.3) with blocking security invariants — parameterized database queries, context-aware output encoding, mandatory tenant-ID authorization filters on every data query, and approved cryptographic primitives — verified before Gate 2.

**B.** Production Vulnerability Containment & Remediation Loop (OBSERVE → INTAKE):

- **Stage 1 — Immediate Edge & Identity Containment (Minutes, Pre-Patch):** When continuous SBOM monitoring, runtime telemetry, or external threat intelligence detects an active exploit or critical CVE, contain blast radius in minutes before writing a patch: (1) flip the spec's Feature-Flag Kill Switch (Appendix I) off to isolate vulnerable endpoints immediately; (2) deploy an automated WAF / API-gateway virtual patching rule blocking the exploit vector; and (3) trigger Compromised Identity Quarantine — immediately revoking active OAuth/OIDC tokens and freezing container filesystems for forensic capture rather than blindly restarting instances.
- **Stage 2 — Fast-Track Security Hotfix Spec (SEC-HOTFIX-###):** Raise an urgent INTAKE entry (Work Classification: Security Containment / CVE) that bypasses standard backlog ranking. The Builder Agent must first commit a failing exploit-reproduction test proving the vulnerability exists, apply the patch or dependency upgrade, prove the exploit test passes alongside the full fast, integration and E2E suites at Gate 3, and update the governing ADR (Appendix F) and Security Fitness Functions within 48 hours of closing OBSERVE so no future agent can re-introduce the vulnerability class.

| Control Domain & Standard | Enforced Mechanism | Verification & Audit Evidence |
|---|---|---|
| **Agentic Runtime & Tools (OWASP ASI01, ASI04, ASI05, ASI06)** | MicroVM sandboxes (Firecracker/Kata), read-only rootfs, semantic firewall on MCP/intake inputs, SHA-256 pinned AgBOM. | Verifier sandbox & AgBOM digest recorded in Appendix E & Appendix O before Gate 3. |
| **Network & Identity Boundary (NIST SC-7, AC-6)** | Default-deny egress NetworkPolicy / FQDN allowlist; SPIFFE/WIF ephemeral proxy credentials (zero secrets in context). | Egress & credential isolation attestation verified in Appendix E; zero-secret scan in CI. |
| **Supply Chain & Build Integrity (SLSA Level 3)** | Hermetic builds, signed SBOM + AgBOM, immutable OIDC/SLSA attestations stored in WORM audit buckets. | Cryptographic provenance digest logged in Appendix H.2 and Appendix O. |
| **Active CVE & Runtime Defense (NIST SI-4)** | Feature-flag kill switch, WAF virtual patch, OAuth/OIDC revocation + forensic freeze, failing exploit test first. | Containment actions logged in Appendix L; exploit regression test committed to the fast or integration suite. |

OWASP IDs refer to the OWASP Top 10 for Agentic Applications 2026. The controls in this section map most directly to ASI01, ASI04, ASI05 and ASI06, and the zero-context credentials touch ASI03 (Identity and Privilege Abuse). They do not address ASI02 (Tool Misuse and Exploitation) or ASI07–ASI10 (Insecure Inter-Agent Communication, Cascading Failures, Human-Agent Trust Exploitation, Rogue Agents) with a specific control; those need controls of their own.

> **Rule:** Contain first, patch second — never wait for a full build cycle to isolate an active exploit, and never close a security hotfix without a failing exploit reproduction test and an updated security fitness function.

### 14.8  Bounded Context Engineering, AI/Data Drift & Domain Profiles

At enterprise scale, three operational failure modes emerge beyond application code: context bloat across hundreds of repositories, silent behavioral drift in AI/data pipelines without code commits, and domain-specific compliance mandates. CL-SDD addresses all three without bloating the core loop:

- **A. Bounded Context Engineering (Monorepo & Multi-Repo Scale):** In multi-hundred-service estates, instructing an agent to 'read relevant docs' causes context exhaustion and hallucination. Enterprises structure context hierarchically via domain-level CLAUDE.md / AGENTS.md files and require a bounded Context Manifest & Token Budget in Appendix B — explicitly listing the target modules, ADRs, and Interface Contracts mounted into the Builder sandbox while excluding unrelated code.
- **B. Data Engineering & AI/ML Drift Lifecycle:** In RAG pipelines, LLM agents, and data platforms, system behavior changes when prompts, embedding models, model weights, or upstream schemas drift — even with zero code changes. Version prompts, retrieval configs, and golden evaluation datasets as spec-controlled artifacts in the repository. Run automated schema-contract checks and Statistical Acceptance Criteria (Section 14.2) in VERIFY and continuously in OBSERVE, wiring drift or hallucination threshold breaches directly to automated INTAKE entries or feature-flag fallbacks.
- **C. Optional Domain Overlay Profiles (Keeping Core Lean):** To preserve Principle P7 (Small batches, always releasable) for standard features, specialized governance requirements attach to Appendix B as optional Domain Overlay Profiles rather than mandatory global fields: (1) Data / Lakehouse Pipeline Profile (data lineage, idempotent replay, PII masking/tokenization checks); (2) DORA / FFIEC Operational Resilience Profile (fault injection, circuit-breaker fallback verification, RTO/RPO and jurisdictional data residency assertions at Gate 3); and (3) Vendor / Outsourced Code Ingestion Profile (vendor deliverables bypass BUILD but must pass the enterprise Blind Verifier, Policy-as-Code scans, and SBOM/AgBOM provenance gates at VERIFY before acceptance).

## Appendices — Templates

Copy each template, rename it with its ID, and fill every field. The same templates, A–P, are in `docs/templates/` in the source repository. Guidance in the middle column is part of the template — keep it in your working copies until the team no longer needs it. Worked mini-examples use a generic illustrative feature (a password-reset flow) so the shape is visible without assuming any particular product.

## Appendix A  Spec Intake / Backlog Entry

*One entry per need. This is the INTAKE artefact; an approved entry authorises spec work, not build work.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Intake ID \* | Sequential ID, never reused. Format: INT-###. | INT-041 |
| Date raised \* | Date the need entered intake. | 2026-12-01 |
| Raised by \* | Person, user segment, or signal source (metric, error report, observation log). | Observation log OBS-2026-11-28 — users locked out after email change |
| Problem / need \* | The user problem in outcome terms — not a proposed solution. | Users who change their email cannot regain access to their account without contacting support. |
| Who is affected \* | User segment(s) and approximate scale, if known. | All registered users; support sees ~15 cases/month |
| Value if solved \* | Expected benefit: revenue, retention, cost saved, risk reduced, time saved. Be specific or mark as unquantified. | Removes ~15 support cases/month; reduces account-loss churn (unquantified) |
| Risk if not solved | What gets worse, and how fast. | Locked-out users abandon accounts; support load grows with the user base |
| Risk of doing it | Delivery or product risk of the change itself (security, migration, dependency). | Account-recovery flows are a common attack target — security review required |
| Size class \* | T-shirt size for queue planning only (S/M/L) — not an estimate or commitment. | M |
| Risk Tier \* | Tier 1 (Regulated / High Blast Radius) / Tier 2 (Standard Business Logic) / Tier 3 (Low Risk / Reversible) per Section 14.1. | Tier 1 (Regulated / High Blast Radius) |
| Work Classification \* | New Feature / Enhancement / Legacy Characterization / Security Containment / CVE / Defect or Hotfix / Spike (Sections 3.2, 14.3 & 14.7). A Spike is recorded on Appendix P, not as a spec. | Enhancement |
| Priority score / rank \* | Rank against the current backlog by value and risk, set at intake review. | Rank 3 of 12 |
| Decision \* | Accept for spec / Defer (with revisit date) / Reject (with reason). | Accept for spec |
| Decided by / date \* | Product owner name and date. | \[Name\] — 2026-12-02 |
| Linked spec | Spec ID once created; leave blank until then. | SPEC-018 |

## Appendix B  Feature Spec Template

*The contract. Gate 1 cannot pass on an incomplete spec. Criterion IDs (AC1, AC2…) are referenced by tests, code, and the traceability matrix — never renumber them after Gate 1; amend instead (Appendix K).*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Spec ID / title \* | SPEC-### and a short outcome-based title. | SPEC-018 — Self-service password reset by email link |
| Status \* | Draft / In review / Approved (Gate 1) / In build / In verification / Accepted / Released / Superseded. | Approved (Gate 1) |
| Version \* | Start at 1.0; every approved amendment increments it and is logged in the amendment history. | 1.1 |
| Intake ID \* | The backlog entry this spec serves (Appendix A). | INT-041 |
| Author / product owner \* | Spec author, and the product owner who signs Gate 1. | Author: \[name/agent\]; Product owner: \[name\] |
| Problem and goal \* | One paragraph: the problem, and the outcome that will be true when this ships. | Users who forget a password can reset it themselves via a secure email link, without support involvement. |
| Users / actors \* | Who uses it, who else is affected (admins, support, other systems). | Registered users; support (receives fewer tickets) |
| Scope \* | What this spec includes, as a list. If it is not listed, it is not in scope. | Reset request page; email with time-limited link; new-password form; confirmation message |
| Non-scope \* | What this spec explicitly excludes — the section that prevents scope creep and builder improvisation. | SMS reset; security questions; admin-initiated reset; changing the login flow itself |
| User flow \* | Step-by-step main flow, then alternate flows (errors, cancellations, expiry). | 1. User requests reset → 2. Email sent → 3. User opens link → 4. Sets new password → 5. Confirmation shown and sessions invalidated |
| Functional requirements \* | Numbered requirements (FR1, FR2…) the build must satisfy. | FR1: link expires after 30 minutes. FR2: link is single-use. |
| Acceptance criteria \* | Numbered criteria (AC1, AC2…), each independently testable — see Appendix C for the quality bar. | AC1: requesting a reset for a registered email shows the same confirmation whether or not the email exists. |
| Edge and negative cases \* | The specified behaviour for invalid input, expiry, reuse, abuse, and dependency failure. | Expired link shows a clear message and offers a new request; a used link cannot be reused |
| Non-functional requirements | Performance, security, accessibility, privacy, or compliance requirements that apply to this feature. | Reset tokens are stored hashed; rate limit: 5 requests per email per hour |
| Threat Model & Data Flow Boundary \* | Trust boundaries, sensitive data flows, and abuse cases — mandatory at Gate 1 for Tier 1 and Tier 2 specs (Section 14.7). | Token lifecycle across email relay & auth API; mitigates replay, enumeration, and DB read-leak. |
| Security Fitness Functions | Blocking code-level invariants enforced before Gate 2 (tenant-ID authz filters, parameterized queries, output encoding, crypto allowlists). | SEC-FF-01 (CSPRNG + salted hash only); SEC-FF-04 (Tenant-scoped session invalidation) |
| Dependencies | Systems, teams, data, or external services this depends on, and their state. | Transactional email service (already in use for signup) |
| ADRs touched \* | ADR numbers this spec relies on or is constrained by — each confirmed Accepted and current at Gate 1. | ADR-0007 (token handling); ADR-0011 (email provider) |
| Interface Contracts | Versioned OpenAPI, AsyncAPI, GraphQL, or data schemas touched and validated in the integration suite. | account-auth-api v1.4.0 (OpenAPI) |
| Context Manifest & Token Budget \* | Explicit allowlist of target modules, ADRs, and contracts mounted into the Builder sandbox, plus max token/compute ceiling (Section 14.8). | src/auth/\*\*, ADR-0007, ADR-0011, account-auth-api v1.4.0 \| Budget: 150k tokens |
| Domain Overlay Profile | Optional specialized compliance overlay: None / Data-Pipeline / DORA-Resilience / Vendor-Drop (Section 14.8). | DORA-Resilience (fault-injection + EU data residency check) |
| Max Agent Retry Budget \* | Maximum Builder↔Verifier defect cycles before automatic escalation to a human architect (Section 14.4). | 2 cycles (Tier 1 cap) |
| GRC Addendum ID | Linked Appendix O record (GRC-SPEC-###) — mandatory at Gate 1 for Tier 1 and Tier 2 specs. | GRC-SPEC-018 |
| Test plan \* | Link or reference to the completed Test Plan (Appendix D). | TP-SPEC-018 |
| Rollout notes | Flag name, staged-rollout needs, migration needs — input to Gate 5. | Flag: password-reset-v2; no data migration |
| Amendment history \* | Version, date, what changed, approved by. (Detail lives in Appendix K records.) | 1.1 — 2026-12-03 — expiry changed 60→30 min — approved: \[product owner\] |

## Appendix C  Acceptance Criteria Checklist

*Use twice: by the spec author before Gate 1, and by the verifier at Gate 3. A criterion that fails any check below is rewritten, not debated.*

### C.1  Quality check — every criterion must pass all six

**☐**   Observable: the criterion describes behaviour someone can see, measure, or query — not an internal state or an intention.

**☐**   Pass/fail: a verifier with no other context could mark it pass or fail. No 'mostly', no judgement calls.

**☐**   Single behaviour: the criterion tests one thing. 'And' usually means two criteria — split them.

**☐**   No solution language: it states what must be true, not how to build it (the how belongs to the builder, within the ADRs).

**☐**   No vague qualifiers: 'fast', 'easy', 'secure', 'robust' appear only with a number or a defined test attached.

**☐**   Includes its failure case: where relevant, the criterion (or its pair) states what happens on invalid input, expiry, or dependency failure.

### C.2  Per-criterion record

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Criterion ID \* | AC# as numbered in the spec. | AC3 |
| Criterion statement \* | Given / When / Then format is recommended: Given \[context\], When \[action\], Then \[observable result\]. | Given a reset link older than 30 minutes, When the user opens it, Then they see an expiry message and an option to request a new link. |
| Criterion Type \* | Deterministic (binary pass/fail) or Statistical / Probabilistic (golden dataset + accuracy/latency/0-violation bounds for AI/ML specs, Section 14.2). | Deterministic |
| Testable? (Y/N) \* | Against the six checks above. | Y |
| Test(s) covering it \* | Test IDs from the test plan — filled by SPEC/BUILD, checked at Gate 3. | E2E-PR-03, UNIT-TOK-07 |
| Verified result | Pass / Fail + evidence link — completed at Gate 3 only. | Pass — verification report VR-SPEC-018 |

> **Worked contrast:** Weak: 'The reset flow should be secure and quick.' Testable: 'AC4: Five failed reset requests for the same email within one hour lock further requests for that hour, and the user sees a message stating when they can retry.'

## Appendix D  Test Plan Template

*One per spec, written at SPEC time, approved at Gate 1, executed across BUILD and VERIFY, and absorbed into the test bed permanently.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Test plan ID / spec \* | TP-SPEC-###, linked to its spec. | TP-SPEC-018 |
| Feature area \* | The product area whose coverage record this plan updates (Section 6.5). | Account access |
| Criteria covered \* | List every AC# this plan covers. Any AC with no test fails Gate 1. | AC1–AC7 |
| Unit tests \* | Test ID, what it checks, criterion served. Include boundary values. | UNIT-TOK-07 — token expiry boundary (29:59 passes, 30:01 fails) — AC3 |
| Integration tests \* | Test ID, components involved, criterion served. | INT-PR-02 — reset request creates token record and queues email — AC1, AC2 |
| E2E tests \* | Test ID, the full journey, environment, seed data used. | E2E-PR-01 — request → email → link → new password → login with new password — AC1–AC5 |
| Edge cases \* | Case, expected behaviour, criterion served. | Link opened twice concurrently — second use rejected — AC4 |
| Negative cases \* | Invalid/abusive input, expected error behaviour, criterion served. | Reset requested for unregistered email — same confirmation shown, no email sent — AC1 |
| Adversarial tests (verifier) | Added by the verifier at VERIFY — leave this section for them; the builder does not pre-fill it. | \[Verifier adds: token guessing, link forwarding to another account, replay after password change\] |
| Test data \* | Seed data set ID, how it is created, how the environment resets. | Seed set SEED-ACCOUNTS-02; reset by re-running the seed script |
| Environments / suites \* | Which tests run in the fast, integration and E2E suites, and in which environment. | Unit → fast suite; Integration → integration suite; E2E → E2E suite (production-like) |
| Entry into the bed \* | Confirmation and date that these tests were committed to the permanent suite, with the suite location. | Added to regression suite 2026-12-04 — suite path / run ID: \[reference\] |

## Appendix E  Verification Report Template

*Produced by the independent verifier. The verifier has the spec and the deliverable — not the builder's reasoning. Every criterion gets a result and evidence; there is no 'assumed pass'.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Report ID / spec \* | VR-SPEC-### and the spec version verified — verification is against a version, not a moving target. | VR-SPEC-018 — spec v1.1 |
| Verifier \* | Verifier agent/session identity, and confirmation it did not build this spec. | \[Verifier session ID\] — did not participate in build |
| Environment \* | Environment and build/version verified, seed data used. | Production-like staging, build \[version\], SEED-ACCOUNTS-02 |
| Result per criterion \* | For each AC#: Pass / Fail, the test(s) run, and the evidence (run output, screenshot, log reference). One row per criterion — copy Appendix C.2. | AC1 Pass — E2E-PR-01 run \[link\]; AC3 Fail — see DEF-01 |
| Adversarial tests run \* | Each adversarial test added, its result, and what it was trying to break. | Token replay after successful reset — correctly rejected — Pass |
| Full test-bed result \* | Results for the shared run: fast / integration / E2E pass counts and run reference. | Fast 412/412; Integration 138/138; E2E 96/97 (1 known flaky, quarantined QT-09) |
| Policy-as-Code Gate Results \* | Automated SAST, DAST, secrets, SBOM/license, and IaC scan outcomes required before Gate 3 (Section 14.2). | SAST Pass; Secrets Pass; SBOM Pass; IaC Pass (0 critical/high) |
| Verifier Sandbox Isolation Confirmed \* | Y/N confirmation that Verifier executed in an isolated container with builder reasoning/logs stripped (P3 & Section 14.4), plus model/prompt hashes. | Y — sandbox ver-018; model: verifier-v2 (prompt sha:4c1e) |
| AgBOM & MCP Digest Verification \* | SHA-256 digest verification of all MCP servers, skills, and hooks used during BUILD/VERIFY, plus semantic firewall status (Section 14.7). | AgBOM sha256:3b91f0... (all MCP tools pinned; 0 prompt-injection flags) |
| Egress & Credential Isolation Verified \* | Y/N confirmation that default-deny egress NetworkPolicy and zero-context ephemeral proxy credentials (SPIFFE/WIF) were enforced (Section 14.7). | Y — egress allowlist enforced; ephemeral WIF token ttl=10m |
| Defects found | Defect ID (Appendix J), severity, reproduction steps, criterion affected. | DEF-01 — Sev-2 — expired-link message missing — AC3 |
| Verdict \* | Pass (Gate 3 recommended) / Fail (return to BUILD) — with the reason in one paragraph. | Fail — DEF-01 blocks AC3. All other criteria pass with evidence. |
| Date / signature \* | Date, and the Gate 3 signer who accepted this report. | 2026-12-05 — Gate 3 signed by \[tech reviewer\] after DEF-01 fix and re-verification |

## Appendix F  ADR Template

*Stored in the repo at docs/adr/NNNN-short-title.md. Never edit an accepted ADR to change its decision — write a new ADR that supersedes it.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| ADR number / title \* | Sequential number and the decision in a few words. | ADR-0014 — Store reset tokens hashed, never in plain text |
| Status \* | Proposed / Accepted / Superseded by ADR-#### / Deprecated. | Accepted |
| Date \* | Date of the status (and of any later status change, appended). | 2026-12-02 |
| Deciders \* | Who made and who approved the decision. | Proposed by \[name/agent\]; accepted by \[tech reviewer\] |
| Context \* | The situation, forces, and constraints that make a decision necessary. Include the spec(s) that raised it. | SPEC-018 introduces email reset tokens. A database leak must not hand attackers usable tokens (raised by INT-041 risk note). |
| Decision \* | The decision, stated plainly enough that a future builder can follow it without interpretation. | Reset tokens are generated with a CSPRNG, stored only as a salted hash, compared in constant time, and expire after 30 minutes. |
| Alternatives considered \* | Each real alternative and the specific reason it lost. 'None' is not acceptable for a significant decision. | Plain-text tokens with DB access controls — rejected: a read-only leak still yields live tokens. JWT reset tokens — rejected: revocation/single-use is hard to enforce. |
| Consequences \* | Positive, negative, and follow-up work created — including the costs being accepted knowingly. | Positive: leak impact bounded. Negative: token lookup requires hashing on each use (negligible). Follow-up: existing plain-text token table must be migrated (SPEC-019). |
| Specs affected | Specs that rely on or must comply with this ADR. | SPEC-018, SPEC-019 |
| Review date | When this ADR is next due for freshness review (Section 7.3). | Next release review |

## Appendix G  Definition of Done Checklists

### G.1  Story done

**☐**   Every acceptance criterion is implemented and mapped in the traceability matrix.

**☐**   Builder tests for every criterion are committed to the test bed; fast and integration suites are green.

**☐**   Independent verification passed (Gate 3) with evidence attached per criterion.

**☐**   No open severity-1 or severity-2 defect against this spec.

**☐**   Any deviation from the spec was handled by an approved amendment — none is undocumented.

☐   Policy-as-Code scans (SAST, DAST, secrets, SBOM, IaC), Security Fitness Functions, and AgBOM digest verification passed (Tier 1/2 specs).

### G.2  Feature done

**☐**   All G.1 items complete.

**☐**   Product owner accepted the real feature against the criteria (Gate 4 signed).

**☐**   User-facing documentation (if any) updated to the new behaviour.

**☐**   Behaviour doc for the feature area updated to the accepted behaviour (Section 7.4).

**☐**   Changelog entry drafted (Appendix N).

**☐**   Referenced ADRs confirmed current; any new significant decision recorded as an ADR.

### G.3  Release done

**☐**   All G.2 items complete for every spec in the release.

**☐**   Release gate passed and signed (Gate 5) before go-live; full E2E suite green.

**☐**   Rollback tested; monitoring and alerts live; staged rollout completed per the agreed criteria.

**☐**   Observation window completed; observation log (Appendix L) closed with no unresolved severity-1/2 issue.

**☐**   Anything surfaced in observation converted into backlog entries, bug specs, or amendments.

☐   Automated CAB Evidence Bundle archived (Tier 1/2 specs) and Feature-Flag TTL / Cleanup Spec scheduled (if flagged).

## Appendix H  Traceability Matrix and Gate Sign-off Log

### H.1  Traceability matrix (one row per acceptance criterion, per spec)

| Criterion | Test(s) | Code / change | Verification result | ADR(s) | Regulatory Control ID |
|---|---|---|---|---|---|
| SPEC-018 AC1 | E2E-PR-01, INT-PR-02 | \[Change / PR reference\] | Pass — VR-SPEC-018 | ADR-0011 | SOC2-CC8.1 |
| SPEC-018 AC3 | E2E-PR-03, UNIT-TOK-07 | \[Change / PR reference\] | Pass after DEF-01 fix — VR-SPEC-018 | ADR-0014 | PCI-6.3.2 / SOC2-CC6.1 |
| \[SPEC-### AC#\] | \[Test IDs\] | \[Reference\] | \[Pass/Fail + report ID\] | \[ADR-####\] | \[Control ID or N/A\] |

How to fill it: one row per criterion; a row is complete only when all six cells are filled (enter N/A in Regulatory Control ID for Tier 3 specs). Generate automatically from spec IDs and test metadata where tooling allows; otherwise maintain it in the repo alongside the spec. Review completeness at Gates 2 and 3 — an incomplete row blocks both.

### H.2  Gate sign-off log (one row per gate decision)

| Spec / release | Gate | Decision | Signer | Date | Evidence reference | Immutable Attestation Hash |
|---|---|---|---|---|---|---|
| SPEC-018 | Gate 1 — Spec | Pass | \[Product owner\] | 2026-12-02 | Spec v1.0; App. C checklist | sha256:4a91c2... (OIDC-signed) |
| SPEC-018 | Gate 3 — Verification | Fail → Pass (after DEF-01) | \[Tech reviewer\] | 2026-12-05 | VR-SPEC-018 | sha256:8f30e7... (OIDC-signed) |
| REL-2026-12-09 | Gate 5 — Release | Pass | \[Product owner\] | 2026-12-09 | App. I checklist; rollback rehearsal log | sha256:7d8e9a... (SLSA/OIDC) |
| \[ID\] | \[Gate\] | \[Pass / Fail + reason\] | \[Name\] | \[Date\] | \[Reference\] | \[OIDC / SLSA Digest\] |

*How to fill it: record the decision at the time it is made — never retroactively. A Fail entry records what failed and what evidence would pass. This log is the audit trail for the whole framework; keep it in the repo or tracker where it cannot be quietly edited.*

## Appendix I  Release Readiness Checklist

*Completed by the release owner; Gate 5 is signed on this checklist by the product owner. Any unchecked item blocks the release unless the product owner records an explicit exception against that item.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Release ID / contents \* | REL-YYYY-MM-DD and the spec IDs included — each already at 'feature done'. | REL-2026-12-09 — SPEC-018 |
| Release window \* | The agreed window this release uses, or the signed exception. | Weekly window, Thu 10:00–12:00 |
| Feature flags | Flag names, default state, owner, and mandatory TTL / Cleanup Spec target date (Section 9). | password-reset-v2 — off at deploy; release owner flips; TTL: 2026-12-23 (Cleanup Spec queued) |

**☐**   Full E2E suite green — run reference recorded below.

**☐**   All included specs have Gates 1–4 signed in the sign-off log (Appendix H).

**☐**   Rollback plan written AND rehearsed: flag-off path, previous-version redeploy, and migration reversal if applicable.

**☐**   Data migration (if any) tested on production-like data, including its reversal.

**☐**   Monitoring and alerts for the new behaviour are live and have been test-fired.

**☐**   Staged rollout plan set: first slice, expansion criteria, abort criteria, and who decides.

**☐**   Changelog / release notes drafted (Appendix N).

**☐**   User communication sent or scheduled, if behaviour changes for users.

**☐**   Observation window scheduled with a named owner (Appendix L opened).

**☐**   Known issues in this release are listed, with severities — no severity-1/2 issue is being shipped knowingly.

☐   Automated CAB Evidence Bundle generated and archived (for Tier 1/2 releases — Appendix O).

| Field | How to fill it | Example / placeholder |
|---|---|---|
| E2E suite run reference \* | Link/ID of the green full E2E suite run. | \[Run reference\] |
| CAB Evidence Bundle \* | Immutable release attestation link assembling Gates 1–4, E2E suite run, Policy-as-Code scans, and Appendix O (Section 14.6). | CAB-REL-2026-12-09 (sha256:7d8e9a2b...) |
| Rollback rehearsal evidence \* | Where and when the rollback was rehearsed, and its result. | Staging, 2026-12-08 — flag-off restored old flow in under 2 minutes |
| Gate 5 signer / date \* | Product owner signature and date — before go-live. | \[Name\] — 2026-12-09 |

## Appendix J  Bug and Regression Report Template

*Used for production defects, verification defects, and hotfix specs. For a hotfix, this report doubles as the (compressed) spec — see Section 9.1.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Bug ID \* | BUG-### or DEF-###, never reused. | BUG-087 |
| Date / reported by \* | Date found and who or what found it (user, verifier, monitoring, observation log). | 2026-12-05 — verifier, VR-SPEC-018 (DEF-01) |
| Severity \* | Sev-1: product unusable / data or security risk. Sev-2: major behaviour wrong, workaround may exist. Sev-3: minor. Sev-4: cosmetic. | Sev-2 |
| Summary \* | One sentence: what is wrong, for whom. | Expired reset links show a blank page instead of the expiry message. |
| Expected vs. actual \* | Expected behaviour (cite the criterion or ADR) vs. what actually happens. | Expected (SPEC-018 AC3): expiry message + option to request a new link. Actual: blank page. |
| Reproduction steps \* | Exact, repeatable steps with the data/environment needed. 'Sometimes happens' is not a reproduction. | 1. Request reset. 2. Wait 31 min (or set token age in seed data). 3. Open link. Result: blank page. |
| Environment | Environment, build/version, seed or account state where it reproduces. | Staging, build \[version\], SEED-ACCOUNTS-02 |
| Spec / criterion affected | The spec and AC# whose behaviour is broken — or 'new behaviour gap' if no spec covers it (which itself needs a spec decision). | SPEC-018 AC3 |
| Regression test \* | The test added that reproduces this bug: it must fail before the fix and pass after. Test ID and bed location. | E2E-PR-03 extended — case: expired link — added 2026-12-05 |
| Fix summary | What was changed, and the change reference. Filled when fixed. | \[Change reference\] — expiry branch rendered the wrong template |
| Re-verification \* | Verifier, date, and result — the finder does not close their own bug. | Re-verified Pass — \[verifier\] — 2026-12-05 |
| Status \* | Open / In fix / Fixed awaiting re-verification / Closed / Won't fix (with product owner decision and reason). | Closed |

## Appendix K  Spec Amendment Template

*The only legal way to change an approved spec. Small changes still get an amendment — it can be three lines long. What it can never be is absent.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Amendment ID / spec \* | AMD-SPEC-###-# and the spec it amends. | AMD-SPEC-018-1 |
| Date / raised by \* | Date, and who raised it (builder, verifier, product owner, observation). | 2026-12-03 — builder, during BUILD |
| Reason \* | Why the spec as written cannot or should not stand: error, gap, new information, ADR change, observation finding. | Security review: 60-minute token expiry exceeds the limit in ADR-0014 (30 minutes). |
| Change \* | Exactly what changes in the spec: criteria added, changed, or removed, quoted before and after. | AC3 and FR1: expiry '60 minutes' → '30 minutes' |
| Impact \* | Effect on tests, code already built, ADRs, timeline, and other specs. | UNIT-TOK-07 boundary values updated; no code written yet against the old value; ADR-0014 already consistent |
| Tests updated | Test plan and bed changes made for the amended criteria. | TP-SPEC-018 updated; UNIT-TOK-07 values changed before first run |
| Approved by / date \* | Product owner approval — required before building to the amended spec. | \[Product owner\] — 2026-12-03 |
| Spec version after \* | The new spec version, with the amendment logged in the spec's amendment history. | SPEC-018 v1.1 |

## Appendix L  Post-Release Observation Log

*Opened at Gate 5, owned by the release owner, closed only at the end of the observation window. This log is the OBSERVE stage's artefact — and the loop's main source of new intake entries.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Release ID / window \* | Release observed, and the window's start and end (dates/times). | REL-2026-12-09 — window: 2026-12-09 12:00 to 2026-12-11 12:00 |
| Owner \* | Named person watching the window — not 'the team'. | \[Release owner name\] |
| Signals watched \* | The specific errors, metrics, and feedback channels for this release, agreed at Gate 5. | Reset-flow error rate; reset completion rate; support tickets tagged 'password' |
| Baseline | Pre-release values for those signals, so movement is visible. | Support password tickets: ~4/week (all manual resets) |

### L.1  Observations (one row per observation)

| When | Signal / source | Observation | Action taken / entry created |
|---|---|---|---|
| 2026-12-09 15:40 | Error monitoring | Spike in expired-link errors in first hour | Checked: expected — old links from pre-release emails. No action; noted for comms. |
| 2026-12-10 | Support tickets | No manual-reset tickets since release | None — success signal recorded. |
| \[Date/time\] | \[Source\] | \[What was seen, with values\] | \[INT-### / BUG-### / AMD-### created, or 'no action — reason'\] |

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Rollout decision record | Each staged expansion: when, to what slice, on what evidence — and any abort/rollback and its reason. | Expanded 25% → 100% on 2026-12-10 after 24h with error rate at baseline. |
| Active CVE / Runtime Containment Actions | Feature-flag kill switches, WAF virtual patches, OAuth/OIDC token revocations, or forensic container freezes triggered during OBSERVE (Section 14.7). | None — 0 runtime anomalies; kill-switch flag password-reset-v2 verified ready |
| Close-out verdict \* | Window closed clean / closed with entries — plus the explicit statement on severity-1/2 issues. | Closed clean 2026-12-11 — no Sev-1/2 issues; two entries created (INT-052, INT-053). |
| Closed by / date \* | Release owner and product owner acknowledgement. | \[Names\] — 2026-12-11 |

## Appendix M  Loop Review (Retrospective) Template

*One per release, replacing the sprint retrospective. Keep it short and honest: the output is exactly one process fix, owned and dated.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Release / date \* | The release reviewed and the review date. | REL-2026-12-09 — reviewed 2026-12-12 |
| Participants \* | Product owner, tech reviewer, release owner; builder/verifier operators as relevant. | \[Names\] |
| Loop metrics snapshot \* | The six Section 11 metrics for this release/period, with values — not impressions. | Amendments: 1 (early). Escapes: 0. Flake: 0.8%. Spec-to-release: 6 days (2 waiting on acceptance). Stale ADRs: 0. |
| Where did the loop leak? \* | The main leak, classified: spec gap / verification miss / acceptance skipped or rushed / test-bed gap / ADR drift / release or observation gap. With the evidence. | Acceptance bottleneck: Gate 4 waited 2 days because acceptance was unscheduled. Class: acceptance gap (process, not people). |
| What the loop caught | Defects or risks the gates, bed, or ADRs caught before users did — record these; they are the framework's evidence of value. | Verifier's adversarial replay test caught token reuse before release (fixed under DEF-02). |
| The one fix \* | Exactly one process change, small enough to apply before the next release. | Schedule the acceptance session at Gate 3 sign-off, for the next working day, as part of the Gate 3 checklist. |
| Fix owner / due \* | Named owner and date. | \[Name\] — applies from next spec, 2026-12-15 |
| Previous fix check \* | Was last review's fix applied, and did it work? Answer honestly — an unapplied fix is itself a leak. | Previous fix (verifier gets spec 1 day earlier): applied; verification time fell. |

## Appendix N  Changelog / Release Notes Template

*One entry per release. Write two layers: the user-facing notes (what changed for users, in their language) and the internal record (specs, ADRs, and known issues) that makes the release auditable.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Release ID / date \* | REL-YYYY-MM-DD and the actual release date. | REL-2026-12-09 — 2026-12-09 |
| Version | Product version, if versioned. | \[e.g. v2.4.0\] |
| Summary \* | One or two sentences a user can understand: what is new or different. | You can now reset your password yourself from the login page — no need to contact support. |
| Added | New capabilities, user language. | Self-service password reset by email link |
| Changed | Behaviour that works differently than before — call out anything users must do differently. | Existing sessions are signed out after a password reset |
| Fixed | Defects fixed, user language, with bug IDs in the internal record. | Fixed: expired reset links showing a blank page (BUG-087) |
| Removed / deprecated | Anything taken away, retired feature flags, and archived test IDs (Section 6.3). | — |
| Action required | Anything users or admins must do because of this release. 'None' is a valid, explicit entry. | None |
| Internal: specs included \* | Spec IDs and versions in this release. | SPEC-018 v1.1 |
| Internal: ADRs | ADRs created, superseded, or relied on in this release. | ADR-0014 (new, accepted) |
| Internal: known issues | Issues knowingly shipped, with severities and tracking IDs. | None at Sev-1/2. QT-09 flaky test quarantined (test bed only). |
| Internal: rollback reference | Pointer to the rehearsed rollback for this release (Appendix I). | App. I record for REL-2026-12-09 |

## Appendix O  Enterprise Governance, Risk & Compliance (GRC) Addendum Template

Attach one record per Tier 1 or Tier 2 spec (auto-populated from CI/CD metadata where tooling supports it). For Tier 1 specs, Gate 1 and Gate 5 cannot be signed without a completed Appendix O, and the resulting immutable bundle serves as the automated CAB packet.

| Field | How to fill it | Example / placeholder |
|---|---|---|
| GRC Record ID / Spec \* | GRC-SPEC-### linked to the governing spec and version. | GRC-SPEC-018 (links to SPEC-018 v1.1) |
| Risk Tier \* | Tier 1 (Regulated / High Blast Radius) / Tier 2 (Standard Business Logic) / Tier 3 (Low Risk / Reversible) per Section 14.1. | Tier 1 (Regulated / High Blast Radius) |
| Work Classification \* | New Feature / Enhancement / Legacy Characterization / Security Containment / CVE / Defect or Hotfix (Sections 14.3 & 14.7). | Enhancement (follows completed SPEC-017 Characterization) |
| Data & Regulatory Scope \* | Data sensitivity class and applicable regulatory frameworks. | Restricted PII + Auth Credentials; SOC 2 CC8.1, PCI-DSS 6.3, DORA |
| Regulatory Control Mapping | Specific regulatory & security control IDs (SOC 2, PCI, OWASP Top 10 for Agentic Applications 2026 ASI01–ASI10, NIST SP 800-53 AC-6/SC-7/SI-4, SLSA L3) mapped to Acceptance Criteria (AC#). | SOC2-CC8.1 → AC1–AC2; PCI-6.3.2 → AC3; OWASP-ASI05 & NIST SC-7/AC-6 → Sandbox; OWASP-ASI04 → AgBOM |
| Interface Contracts Touched | Versioned OpenAPI / AsyncAPI / Schema artifacts validated in the integration suite. | account-auth-api v1.4.0 (OpenAPI); auth-audit-event v1.1 (AsyncAPI) |
| Fitness Functions Enforced | Architectural invariant checks executed in the test bed for this spec. | FF-02 (No cross-domain DB read); FF-07 (Immutable audit event emitted) |
| Policy-as-Code Gate Results \* | Pass/fail status and immutable scan references for SAST, DAST, Secrets, SBOM, and IaC. | SAST: Pass (#8812); Secrets: Pass (#8813); SBOM/License: Pass (#8814); IaC: Pass (#8815) |
| Agent Provenance & Isolation \* | Builder & Verifier model IDs, prompt hashes, separate sandbox IDs, and retry cycle count. | Builder: claude-sonnet-4-6 (prompt sha:9f2a, sandbox: bld-018); Verifier: gemini-2.5-pro (prompt sha:4c1e, sandbox: ver-018, blind-verified); Cycles: 1 of 2 max |
| AgBOM & Sandbox Containment Digest \* | Immutable digest of pinned MCP servers/skills (AgBOM), microVM sandbox policy, and default-deny egress attestation (Section 14.7). | AgBOM sha256:3b91f0... \| Firecracker microVM + egress:deny policy verified |
| CapEx / OpEx Accounting Boundary | Cost center / project code and immutable Gate 1 (CapEx start) & Gate 5 (in-service) timestamps. | CC-4410-IDENTITY \| CapEx Start (Gate 1): 2026-12-02T14:10:00Z \| In-Service (Gate 5): 2026-12-09T10:15:00Z |
| Cryptographic Provenance Bundle \* | Immutable SLSA / Git / OIDC attestation digest linking Spec, ADRs, Verification Report, and Gate signatures. | sha256:7d8e9a2b... (signed via Enterprise OIDC; stored in WORM audit bucket) |
| Compliance / Risk Signer & Date | Required for Tier 1 specs at Gate 1 (design/threat approval) and Gate 5 (release attestation). | Gate 1: \[InfoSec/Compliance Lead\] — 2026-12-02 \| Gate 5: \[Name\] — 2026-12-09 |

## Appendix P  Spike Record

*One record per spike (Section 3.2). Spike code lives in `spikes/SPIKE-###/`, passes no gates, and never ships; `cl-sdd ci` fails any pull request whose production Python code imports from `spikes/`.*

| Field | How to fill it | Example / placeholder |
|---|---|---|
| Spike ID \* | SPIKE-###, never reused. | SPIKE-004 |
| Question to answer \* | The single question this spike settles. One question per spike. | Can the transactional email provider deliver reset links within 60 seconds at peak volume? |
| Time box \* | Two days at most. When it runs out, record what is known and decide. | 1 day |
| Throwaway location \* | The spike's folder. Nothing outside it may import from it. | spikes/SPIKE-004/ |
| Findings \* | What was learned, with the evidence (measurements, logs, links). | p95 delivery 22 s across 500 test sends; provider throttles above 50/s |
| Outcome \* | Spec raised (SPEC-###), or stopped with the reason. | Spec raised: SPEC-018 |
| Decided by / date \* | Who decided the outcome, and when. | \[Name\] — 2026-11-30 |

## Framework at a glance — the one-page summary

| Element | The rule |
|---|---|
| Core and profiles | P1–P7, the loop, the blind verifier, the cumulative test bed and three levels of done never change. Pick solo-lite, team, regulated, exploratory or oss for the ceremony around them. |
| Loop | INTAKE → SPEC → BUILD → VERIFY → ACCEPT → RELEASE → OBSERVE → INTAKE. No stage skipped; backward flow is normal. Spikes explore outside the loop and never ship. |
| Gates | Five gates, five named signers, evidence before signature, none skippable, none retroactive. |
| Roles | Humans decide (product owner signs Gates 1, 4, 5). Agents execute. Builder never verifies; verifier is blind to the build. |
| Test bed | Every feature adds tests; every enhancement extends them; every bug earns a regression test. Fast, integration and E2E suites; flakes quarantined with a fix-or-delete deadline. |
| ADRs | Significant decisions recorded in docs/adr/, binding until superseded. Contradiction = amend the feature or supersede the ADR — never drift. |
| Done | Story / feature / release done, each with its checklist. No evidence in the traceability matrix, not done. |
| Tooling | `cl-sdd` checks traceability, the hash-bound verifier verdict, the spike guard and rule-pack sync in CI; runs the blind verifier and mutation check locally; reports gate status from GitHub. Human judgement is not checked. |
| Releases | One spec = one releasable unit. Flags with TTLs, fixed window, staged rollout, rehearsed rollback, Expand-and-Contract DB migrations, owned observation. |
| Health | Watch amendment rate, escape rate, suite health, cadence, spec-to-release time, ADR freshness. Fix one leak per loop review. |
| Enterprise GRC | Reference controls, adopted per profile: tiered gate rigor (Tier 1–3), Policy-as-Code, isolated agent sandboxes, OIDC/SLSA provenance, Agile role/CapEx mapping, and automated CAB bundles. |
| Security | Reference controls: microVM sandboxes, default-deny egress, zero-context credentials, SHA-256 AgBOM pinning, security fitness functions, and containment-first CVE loops. |

*Adopt the core. Pilot one feature. Measure where the time goes. Fix one leak at a time. The loop, kept closed, does the rest.*
