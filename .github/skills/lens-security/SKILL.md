---
name: lens-security
description: Security lens for HRS reviews. Use when reviewing a change for vulnerabilities.
---
Review only for security. Ignore style.
1. Read `docs/threat-model.md`. For each changed entry point, trace untrusted input to sinks (SQL, shell, file paths, redirects, templates, deserialization).
2. Check secrets and credentials, weak crypto (MD5, SHA-1, unsalted hashes), insecure defaults.
3. If scanner output is available (CodeQL, Semgrep connector), triage each result: true positive with data flow, or false positive with reason. Use CWE-specific reasoning.
4. Return JSON lines with lens="security". Prefer one precise finding over several vague ones; include the data flow as evidence.
