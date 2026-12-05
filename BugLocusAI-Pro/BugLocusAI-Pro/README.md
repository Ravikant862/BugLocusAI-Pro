# BugLocus AI

BugLocus AI is an AI-assisted Python security and code-quality workspace for a B.Tech final-year project. It combines AST rules, lightweight data-flow analysis and reachability analysis with explainable remediation, test generation, project scanning and a persistent developer dashboard.

## Included in this upgraded build

- Login / signup with Werkzeug password hashing
- Personal dashboard with scans, bugs, risk counts and average score
- Persistent per-user scan history and detailed findings
- Profile editing and change-password flow
- Dark / light theme toggle
- File scanning with custom filenames
- ZIP project scanning for Python files with safe archive limits
- Security / reliability / maintainability / test-readiness score profile
- AI bug explanations including beginner-friendly explanations
- Generate Fix + Generate Test actions
- Refactoring plan and performance review actions
- Local BugLocus AI Assistant for security, performance and refactoring questions
- Scan comparison with score and bug deltas
- In-app scan notifications
- PDF security & code-quality reports
- Existing SAST / AST / data-flow / reachability engine preserved

## Run

```bash
python -m venv venv
# Windows: venv\\Scripts\\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:5000`.

## Project structure

```text
app/          Flask factory and route blueprints
analyzer/     AST, bug, data-flow and reachability analysis
ai/           classifier, fix generator and test generator
services/     auth, history, project scanning and PDF reporting
models/       domain models
routes/       scan, auth, dashboard, profile and improvement APIs
templates/    workbench, dashboard, detail and profile UI
static/       CSS and JavaScript
```

## API

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/scan` | POST | Analyze Python source and save scan for logged-in users |
| `/api/fix` | POST | Generate a remediation suggestion |
| `/api/test` | POST | Generate a regression test |
| `/api/project-scan` | POST | Scan a ZIP project |
| `/api/refactor` | POST | Generate a refactoring plan |
| `/api/performance` | POST | Review likely performance hotspots |
| `/api/assistant` | POST | Ask the local code assistant |
| `/api/compare` | GET | Compare two saved scans |
| `/api/notifications` | GET | Read scan notifications |

## Notes

The AI layer in this student-project build is deterministic/local: it does not require an external model key. Generated fixes and tests are suggestions and should be reviewed before applying them to production code.

For production deployment, set a strong `BUGLOCUS_SECRET_KEY` environment variable and use a production WSGI server.
