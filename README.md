# Urban Store | Application Security CA3

A locally hosted Flask and SQLite shopping application for evaluating AI-generated security controls. TU Dublin — group of three.

**Report:** 6 December 2026, 23:59. **Live demo:** from 8 December.

## Group responsibilities

| Member | Focus | Checklist |
| --- | --- | --- |
| 1 | Access control, IDOR, DAST | [Issue #1](../../issues/1) |
| 2 | Authentication, sessions, SAST | [Issue #2](../../issues/2) |
| 3 | SQL injection, XSS, architecture | [Issue #3](../../issues/3) |

All members implement, inspect, test and document their own controls.

## Application versions

- [Urban-Store-v0](Urban-Store-v0/) — functional baseline, before dedicated security hardening.
- [Urban-Store-v1](Urban-Store-v1/) — AI-secured application, pending independent security verification and remediation.

## Quick start (Windows)

Install [Python 3.11](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads) and [VS Code](https://code.visualstudio.com/). Accept the private repository invitation first. Open PowerShell in your user folder:

```powershell
git clone https://github.com/FavoursGit/Urban-Store-AppSec.git
cd Urban-Store-AppSec
cd Urban-Store-v0
python -m venv .venv
Set-ExecutionPolicy -Scope Process RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python setup_demo.py
python app.py
```

Open http://127.0.0.1:5000. Choose synthetic local passwords when prompted. The fixture contains admin@urbanstore.test, customer_a@urbanstore.test and customer_b@urbanstore.test. If activation is blocked, run the Python commands using `.\.venv\Scripts\python.exe` instead of `python`.

On subsequent launches, open the `Urban-Store-v0` folder, activate the environment and run `python app.py`; do not repeat database setup. Check registration, login, cart, checkout and administrator CRUD before starting security work.

## Tools

- Everyone: [Burp Suite Community](https://portswigger.net/burp/communitydownload)
- Member 1: [OWASP ZAP](https://www.zaproxy.org/download/) (DAST)
- Member 2: Bandit (SAST), install with `python -m pip install bandit`
- Optional: [DB Browser for SQLite](https://sqlitebrowser.org/), [VS Code Live Share](https://marketplace.visualstudio.com/items?itemName=MS-vsliveshare.vsliveshare), [GitHub Desktop](https://desktop.github.com/)

## Database and collaboration

Inside `Urban-Store-v0`, `fixtures/shop-template.db` is the shared starting dataset. Each member's active database is `instance/shop.db`, excluded from Git. Setup refuses to overwrite it. Stop Flask and back up or move the active database before resetting. Never commit real credentials, session cookies or the virtual environment.

For group sessions, the host can share port 5000 through a private Live Share session. For independent security tests, use separate local copies to avoid interference. Do not expose the application publicly or test third-party systems.

## Project workflow

1. Review and smoke-test the functional baseline together before preserving `v0-baseline`.
2. Create individual feature branches from the baseline, define two security stories each and use AI to implement meaningful controls. Review pull requests and preserve `v1-ai-secured` after integration.
3. Independently verify each control using positive and negative tests; run SAST and DAST. Fix confirmed issues, regression test and preserve `v2-remediated`.

Do not change historical version branches. Each member commits under their own GitHub account. Existing baseline protections must not be presented as new controls.

## Documentation

- [Security requirements and verification](docs/security-requirements.md)
- [AI usage record](docs/ai-usage-record.md)
- Evidence: [Member 1](evidence/member-1/), [Member 2](evidence/member-2/), [Member 3](evidence/member-3/)

Minimum: six security stories, two substantive manual tests per member, positive and negative tests per requirement, SAST and DAST, explicit Verified/Failed/Inconclusive verdicts, remediation and regression evidence. Main report: 16 pages maximum; demo: 15 minutes. Record actual results only.

**Status:** v0 source organised in its own folder; fresh local installation and baseline functional review pending.
