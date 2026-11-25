# Urban Store — Application Security CA3

Private, local-only Flask/SQLite shopping application. Deadline: 6 December 2026, 23:59; live demo from 8 December.

## Getting started (Windows)
Install Python 3.11, Git, VS Code, and Burp Suite Community. Optional: DB Browser for SQLite and VS Code Live Share. Install OWASP ZAP for DAST and Bandit for SAST.

```powershell
git clone https://github.com/FavoursGit/Urban-Store-AppSec.git
cd Urban-Store-AppSec
python -m venv venv
Set-ExecutionPolicy -Scope Process RemoteSigned
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed.py
python create_admin.py
python app.py
```
Open http://127.0.0.1:5000. Use synthetic accounts only. See the individual role issues for responsibilities. Source files are pending initial upload.

## Database
Never commit the active instance/shop.db, passwords or secret keys. Use the supplied sanitized starting database (once uploaded), or seed a fresh database. Each tester uses a separate local copy; use Live Share to share the running local website during group sessions. Stop Flask before copying/resetting a database. Back up any evidence first.

## Workflow
Preserve v0-baseline once the functional app is uploaded and reviewed; branch from it for v1 AI security improvements; preserve v1 before verification; create v2 after justified remediation and regression tests. Each member commits under their own account, opens pull requests and cross-reviews changes. Do not test third-party services or expose the application publicly.

## Deliverables
Six security stories (two each), positive and negative tests for every requirement, at least two substantive manual tests per member, group SAST and DAST, explicit Verified/Failed/Inconclusive verdicts, AI usage record, 16-page maximum main report and 15-minute demo. Record actual results only.
