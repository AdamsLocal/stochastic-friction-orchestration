# Security Policy

## Supported versions

SFO is pre-1.0 software. Security fixes are applied to the latest release
and to `main`.

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |
| < 0.1   | :x:                |

## Reporting a vulnerability

**Please do not report security vulnerabilities through public GitHub
issues.**

Instead, use GitHub's private vulnerability reporting:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability** to open a private advisory.

We will acknowledge your report within **3 business days** and aim to
provide a remediation timeline within **10 business days**. Please include:

- A description of the issue and its impact.
- Steps to reproduce (a minimal proof of concept helps a lot).
- Any suggested mitigation you're aware of.

## Scope and threat model notes

SFO is designed to run models **locally via Ollama** specifically so that
task context need not leave the operator's machine. When evaluating
reports, keep in mind:

- Prompts and directives are injected into an LLM. As with any LLM
  system, treat model output as untrusted and never execute generated
  code without review.
- The oracle uses Python's `random` module, which is **not**
  cryptographically secure. This is intentional — the rolls are a
  reasoning-diversity mechanism, not a security control. Do not rely on
  roll unpredictability for any security property.

We appreciate responsible disclosure and will credit reporters who wish
to be acknowledged.
