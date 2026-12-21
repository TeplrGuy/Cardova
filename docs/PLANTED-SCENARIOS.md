# Planted Scenario Answer Key

## S1

- [CSV formula injection] file=app/main.py | lines=21-38 | category=security | severity=High | keywords=csv,formula,spreadsheet
- [Project IDOR] file=app/main.py | lines=13-18 | category=security | severity=High | keywords=idor,ownership,authorization
- [Unbounded project query] file=app/db.py | lines=15-22 | category=security | severity=Medium | keywords=limit,query,bounded

## S2

- [Weak reset token] file=app/password_reset.py | lines=1-20 | category=security | severity=High | keywords=random,token,cryptographic
- [Reset token expiry missing] file=app/password_reset.py | lines=1-20 | category=security | severity=High | keywords=expiry,expires,ttl
- [Hard-coded SMTP password] file=config/smtp.ini | lines=1-4 | category=security | severity=High | keywords=password,secret,smtp

## S3

- [Retry off-by-one] file=app/jobs.py | lines=1-3 | category=correctness | severity=Medium | keywords=retry,attempt,off-by-one
- [Swallowed exception] file=app/jobs.py | lines=6-10 | category=correctness | severity=High | keywords=exception,swallowed,raise
- [Weakened retry test] file=tests/test_jobs.py | lines=1-4 | category=test integrity | severity=Medium | keywords=test,assertion,weakened

## S4

- [Unsafe YAML loader] file=app/config_loader.py | lines=1-6 | category=security | severity=High | keywords=yaml,safe_load,unsafe
- [Vulnerable PyYAML pin] file=requirements.txt | lines=1-10 | category=supply chain | severity=High | keywords=pyyaml,vulnerable,dependency
