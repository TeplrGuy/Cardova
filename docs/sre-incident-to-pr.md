# Incident-to-PR: offline, human-gated preparation

This is a local draft generator, **not an Azure SRE integration** or an automated
incident-to-PR loop. Azure SRE access, incident provenance, production telemetry,
and end-to-end issue/PR creation have not been verified. No scheduler, webhook,
service credentials, issue creation, agent assignment, merge, or deployment is
configured by this change.

## Prepare a draft

1. A human obtains and verifies incident evidence through an authorized channel.
   Do not use this tool as an incident source. Verify the destination's visibility:
   this repository may be public. Never put secrets, customer data, raw telemetry,
   incident URLs with tokens, or confidential incident details into the draft.
   Redaction and publication approval are human responsibilities, not features of
   this script.
2. Prepare a local UTF-8 JSON object with exactly these single-line string fields:
   `incident_id`, `summary`, `impact`, `observation`, `reproduction`, and
   `acceptance`. Use a non-sensitive opaque identifier, not a URL. Each value is
   limited to 500 characters; the whole input is limited to 8192 bytes.
   For example, using only synthetic data:

   ```json
   {"incident_id":"INC-SYNTHETIC-1","summary":"Example timeout","impact":"Example requests delayed","observation":"Synthetic timeout observed","reproduction":"Exercise a synthetic scenario locally","acceptance":"A regression test covers the synthetic timeout"}
   ```

3. Run `python scripts/incident_intake.py path/to/reviewed-summary.json` and
   inspect the output locally. It performs no network calls and creates no files.
   Its escaping is not a privacy filter or a prompt-injection defense for agents.
4. A human validates the facts, reproduction, criteria, and disclosure approval.
   If appropriate, manually create an issue in an approved repository using the
   draft's form fields. Keep priority **p1**. Confirm that the issue is routed to a
   person before any agent can act; do not rely solely on labels. The existing
   `issue-triage` workflow can assign Copilot for eligible bug issues at medium or
   high autonomy; its normalization labels all sources `person`. The p1 check in
   `triage_check.py` currently rejects assignment at all policy levels, but verify
   the deployed workflow and policy before relying on this behavior.
5. A person approves a bounded implementation and opens/reviews a PR through the
   normal process. Verify the actual repository rulesets, required checks and
   human approvals for that PR. Existing high-autonomy merge policy can enable
   auto-merge for eligible changes; this tool does not override it. Do not enable
   autonomous merge or deployment for this process.

## Verification and limitations

Run `python -m pytest -q tests/test_sre_incident_intake.py` for local synthetic
tests, including the current triage script at low, medium and high levels. These
tests do not verify deployed GitHub Actions, repository rulesets, access controls,
real incident data, or any Azure connection. Secure access to the actual SRE agent,
an approved data-handling design, and separately authorized end-to-end testing
are prerequisites for any future integration.
