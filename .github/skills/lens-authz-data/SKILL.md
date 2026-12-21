---
name: lens-authz-data
description: Authorization and data-access lens. Use when a change adds or modifies endpoints, queries or record access.
---
1. For every endpoint that reads or changes a record, find where the caller's identity is checked against the record's owner or tenant. Missing check = High (IDOR).
2. Every query must be parameterized. Flag string-built SQL.
3. Check data returned to callers for fields they shouldn't see.
Return JSON lines with lens="authz-data".
