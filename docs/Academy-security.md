# Academy preview security and privacy changes

These notes cover changes since the local 2.1 preview. The app is still a single-user workspace. The launch session identifies one local instance. People with the same OS account or database access share its authority. Course results are editable local records. Never use a score, badge, printed name or certificate for access decisions.

## Service changes

| Surface | Source | Scope |
| --- | --- | --- |
| GET /journey.js and /journey.css | aegis/server.py 188–195 | Two fixed public assets. No workspace data. |
| GET /api/catalog and /api/state | aegis/server.py 34–65, 198–213 | Same session checks. Catalog adds authored material without answer keys. State includes preferences, review schedule and computed progress. |
| POST /api/journey | aegis/server.py 245–272, aegis/access.py 15, aegis/journey.py 211 | Existing host, origin, token and request limits plus 60 calls per minute per instance. Supports profile, lab, exam, review and daily. Validates choices, unique evidence indices, prerequisites and dates on the server. No free-text profile or arbitrary storage keys. |
| POST /api/answer, /api/studio and /api/lab | aegis/journey.py 128, aegis/server.py 341 | Existing exercises also update the schedule in one transaction. Python exercises use the bounded interpreter and check selected executed constructs. |
| POST /api/chat | aegis/server.py 389–444, aegis/journey.py 287–307 | Guided starters use curated explanations. Model-backed questions may include the selected curriculum topic. Additional learning context is off by default and limited to enumerated choices and curriculum topics. |

The existing SQLite workspace key `journey:1` contains a bounded set of local selections, recent activity and course state. The app does not retain submitted evidence selections or wrong answer text in that record. Existing backup, restore and confirmed reset cover it. The database is unencrypted. The certificate name is inserted as plain text in the current page. The print destination may retain it. See [PRIVACY.md](../PRIVACY.md).

## Windows distribution

- **Medium residual risk before public release.** The preview binaries are unsigned. A copied digest alone cannot establish publisher identity. Keep distribution private until the publisher verifies and signs the release. No signing secret belongs in the repository.
- The app still has no pip or npm runtime dependencies. The standalone package adds the official Windows x64 CPython runtime, including the third-party components distributed with it. The builder checks a fixed [release digest](https://www.python.org/downloads/release/python-31411/) before extraction at packaging/windows.py 12 and 32–33. It uses a fixed app file list. The bundled runtime needs a fresh review and rebuild for updates.
- Setup uses .NET Framework libraries and an optional local Windows shortcut. It reads an embedded archive, checks output paths, creates files exclusively in a staging folder and refuses to replace an existing destination at packaging/Setup.cs 18–42. Setup has no update server. The standalone app uses a different workspace from the regular launcher and shares the earlier preview workspace.
- The local test suite checks authentication, origin handling, malformed requests, chapter order, scoring, topic-level retries, opt-in model context, backups and local deletion. The security workflow includes the C# setup in [CodeQL analysis](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/codeql-for-compiled-languages). Hosted checks require a GitHub run.

## Repeatable local checks

Run from the repository with Python, Node, Gitleaks and actionlint available. A complete local history is needed for historical coverage.

```powershell
python -B -m unittest discover -s tests -v
node --check web/app.js
node --check web/journey.js
actionlint -no-color
gitleaks dir . --redact=100 --no-banner
gitleaks git . --log-opts="--all --full-history -m" --redact=100 --no-banner
git diff --check
```

Find build instructions and the limits of the assessments in [the Academy guide](Academy.md).
