# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.4.x   | Yes       |
| 1.3.x   | No — upgrade to 1.4 (steps in `CHANGELOG.md`) |
| < 1.3   | No — no earlier releases exist |

## Reporting a vulnerability

**Do not open a public issue for a security vulnerability.**

Report it through GitHub's private vulnerability reporting: go to the repository's **Security** tab and choose **Report a vulnerability**. That sends the report privately to the maintainer.

Please include, as far as you can:

- A description of the vulnerability and its impact
- Steps to reproduce it
- The affected version and files (framework section, template, script, or workflow)
- A suggested fix, if you have one

## What to expect

- We aim to acknowledge your report within 5 business days.
- We will triage it, keep you updated while a fix is prepared, and credit you in the fix notes if you wish.
- We will coordinate disclosure: please do not publish details until a fix is released, or until we agree on a disclosure date.

## Scope

In scope — vulnerabilities in this repository itself:

- The `cl-sdd` tool (`tools/cl_sdd/`, `scripts/cl-sdd`) and the verifier prompt (`prompts/`)
- The helper scripts (`scripts/`) and the installer
- The CI workflows (`.github/workflows/`)
- The agent rule source and the packs generated from it (`rules/`, `.claude/`, `.cursor/`, `CLAUDE.md`, `AGENTS.md`)
- The framework guidance itself, where it prescribes something unsafe — the runtime security guidance (OWASP ASI01–ASI10) is a prescription, and a flaw in the prescription counts

Out of scope:

- Vulnerabilities in your own project that you built using this framework — fix those in your project
- Vulnerabilities in third-party tools the framework mentions (report those upstream)
- Reports without a reproduction, or purely theoretical issues

## A note on the framework's own security model

CL-SDD prescribes default-deny egress, zero-context ephemeral credentials, tool pinning (AgBOM), and containment-first handling of vulnerabilities. If you are using the framework and find that its prescribed controls are insufficient or bypassable in practice, that is a valid security report — please send it the same way.
