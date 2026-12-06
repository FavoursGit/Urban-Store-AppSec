# Urban Store | Application Security CA3

TU Dublin group project evaluating AI-assisted security controls in a Flask and SQLite shopping application.

## Application versions

| Version | Purpose | Start command |
| --- | --- | --- |
| [v0](Urban-Store-v0/) | Original functional baseline | `python app.py` |
| [v1](Urban-Store-v1/) | AI-assisted security implementation | `python app.py` |
| [v2](Urban-Store-v2/) | Remediation version using Waitress | `python run_server.py` |

## Run v2 locally (Windows)

Requires Python 3.11 and Git. For a new local copy:

```powershell
git clone https://github.com/FavoursGit/Urban-Store-AppSec.git
cd Urban-Store-AppSec
```

If already cloned, open the repository root and run `git pull` on main (save local changes first).

```powershell
cd Urban-Store-v2
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For first-time database setup only:

```powershell
.\.venv\Scripts\python.exe setup_demo.py
```

Choose local test passwords of 12–128 characters when prompted. Demo accounts:

- customer_a@urbanstore.test
- customer_b@urbanstore.test
- admin@urbanstore.test

Stop any existing server on port 5000, then start v2:

```powershell
.\.venv\Scripts\python.exe run_server.py
```

Open http://127.0.0.1:5000. Use the same startup command on subsequent launches; do not repeat database setup.

**Important:** Do not use `python app.py` for v2. The Waitress configuration in `run_server.py` is part of the server version disclosure remediation.

To run v0 or v1 instead, follow the same environment and database setup steps inside the corresponding version folder, then run `.\.venv\Scripts\python.exe app.py`.

## Security assessment

| Member | Assigned focus |
| --- | --- |
| [Member 1](../../issues/1) | Access control, IDOR, DAST |
| [Member 2](../../issues/2) | Authentication, sessions, SAST |
| [Member 3](../../issues/3) | SQL injection, XSS, architecture |

Tools: Burp Suite, OWASP ZAP and Bandit. Each member documents their own implementation, positive and negative tests, findings and regression evidence.

## Documentation and evidence

- [Security requirements](docs/security-requirements.md)
- [AI usage record](docs/ai-usage-record.md)
- [v1 security changes](Urban-Store-v1/SECURITY-CHANGES.md) and [v2 remediation notes](Urban-Store-v2/SECURITY-CHANGES.md)
- Evidence folders: [Member 1](evidence/member-1/), [Member 2](evidence/member-2/), [Member 3](evidence/member-3/)

The fixture database is a synthetic starting dataset. Each version uses its own local `instance/shop.db`. Keep active databases, credentials, session cookies and virtual environments out of Git. Use separate local copies for independent testing; do not expose the application publicly.

Preserve all three versions and record actual verification results, including limitations. This is an academic security assessment, not a production security certification.
