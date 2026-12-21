# HRS demo service: threat model (seed)

| Asset | Entry points | Main threats | Controls expected |
|---|---|---|---|
| Project records (client data) | GET /projects, GET /projects/<id> | Injection, IDOR across clients | Parameterized queries; ownership check per record |
| Credentials | config, app/db.py | Hard-coded secrets | Secret store; push protection |
| User passwords | app/auth.py | Weak hashing, offline cracking | bcrypt/scrypt/Argon2 with salt |
| Navigation | GET /go | Open redirect, phishing | Relative paths or host allowlist |
| Dependencies | requirements.txt | Known vulnerable packages | Dependency review gate |
