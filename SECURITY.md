# Security policy

## Reporting a vulnerability

Please **do not open a public issue** for security problems.
Use GitHub's private reporting form instead:
<https://github.com/M0-AR/ghariza/security/advisories/new>

Only the maintainers can see what you send there. Please include what you found, how to reproduce it,
and what an attacker could do with it. We aim to reply within 7 days.

## Scope

- The model server in `ghariza/serve.py` (it has no authentication and is meant to listen on `127.0.0.1` only;
  put it behind your own authenticated gateway if you expose it).
- The website in this repository.
- Ways to make the guard **allow** a clearly malicious tool call (guard bypasses) are welcome as reports;
  please include the exact input.

## Supported versions

| Version | Supported |
|---|---|
| v6 (current release) | yes |
| older checkpoints | no |
