# HRS engineering review standard

Apply these rules to every review, local or in a pull request.

- Review the complete change against the target branch, not only the file in view.
- Data access: queries must be parameterized. Flag any SQL built with f-strings, `%` or concatenation.
- Authorization: every endpoint that returns a record must check the caller may access that record.
- Secrets: no credentials, connection strings or tokens in code or config. Use the approved secret store.
- Cryptography: passwords use a slow, salted algorithm (for example bcrypt, scrypt or Argon2). Flag MD5 and SHA-1.
- Redirects: only allow relative paths or an allowlist of hosts.
- Dependencies: flag pinned versions with known advisories and suggest the first patched version.
- Report each finding with severity (High, Medium, Low), file and line, and a suggested fix.
