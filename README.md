# Urban Store — Application Security CA3

Private, local-only Flask/SQLite shopping application. Report deadline: 6 December 2026, 23:59; live demo from 8 December.

## Start here
- [Member 1: Access control](../../issues/1)
- [Member 2: Authentication and sessions](../../issues/2)
- [Member 3: Input and injection security](../../issues/3)

## Install (Windows)
Required: [Python 3.11](https://www.python.org/downloads/), [Git](https://git-scm.com/downloads), [VS Code](https://code.visualstudio.com/), [Burp Suite Community](https://portswigger.net/burp/communitydownload). Optional: [DB Browser for SQLite](https://sqlitebrowser.org/), [Live Share](https://marketplace.visualstudio.com/items?itemName=MS-vsliveshare.vsliveshare). Member 1 installs [ZAP](https://www.zaproxy.org/download/); member 2 installs Bandit with `python -m pip install bandit`. All members review relevant findings.

After the owner uploads the prepared source package, accept the GitHub collaborator invitation, then run in PowerShell:

```powershell
git clone https://github.com/FavoursGit/Urban-Store-AppSec.git
cd Urban-Store-AppSec
python -m venv venv
Set-ExecutionPolicy -Scope Process RemoteSigned
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python setup_demo.py
python app.py
```
Open http://127.0.0.1:5000. The setup script asks you to choose local test passwords for customer_a@urbanstore.test, customer_b@urbanstore.test and admin@urbanstore.test. Do not reuse real passwords. Test login, cart, checkout and admin operations before beginning security work.

## Database
The prepared source package includes fixtures/shop-template.db: a rebuilt synthetic snapshot with six products, two customers and two orders. `setup_demo.py` copies it to instance/shop.db and sets local passwords. Never commit the active database, passwords, cookies or secret keys. Stop Flask and back up/move the active database before resetting; setup refuses to overwrite it. Each tester uses a separate local copy. For live group development, host Flask locally and share port 5000 through a private VS Code Live Share session; do not expose it publicly.

## Git workflow
After functional review, preserve v0-baseline. Each member uses a separate feature branch from main, commits under their own account and opens pull requests for review. Preserve v1-ai-secured after merging AI security improvements, then verify and remediate on separate branches before preserving v2-remediated. Do not alter historical milestone branches. Use synthetic data and test only your own local application.

## Deliverables
Six security stories (two each), appropriate positive and negative tests for each requirement, at least two substantive manual tests per member, group SAST and DAST, explicit Verified/Failed/Inconclusive verdicts, AI usage record, 16-page maximum main report and 15-minute demo. Record actual results only. Existing v0 protections are not new v1 controls; document meaningful improvements. All members participate in implementation, code review, testing and demo.

## Source status
README and role issues are live; owner must upload the prepared source package before the setup commands will work.
