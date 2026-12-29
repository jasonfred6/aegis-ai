# Contributing to AEGIS AI

Thank you for helping improve a beginner-friendly, defensive security and Python learning workspace. Useful contributions include clear documentation, accessibility fixes, regression tests and accurate fictional cases.

## Choose a contribution

1. Search existing issues before opening a new one.
2. Use the bug, feature or learning-content template as appropriate.
3. Keep changes focused. Discuss significant design changes in an issue first.

## Local development

Fork the repository, then clone your fork and create a branch:

```powershell
git clone https://github.com/YOUR-USERNAME/aegis-ai.git
cd aegis-ai
git switch -c docs/improve-learning-guide
```

Use Python 3.11+ with SQLite and a modern browser. Ollama is optional for offline exercises and automated tests. Run:

```powershell
python -m aegis
python -m unittest discover -s tests -v
```

Add or update tests for behavior changes. For UI changes, verify the layout at smaller window sizes and larger display scaling, then check keyboard navigation. Do not represent synthetic-model tests as live AI verification.

## Submission checklist

- Describe the user-visible problem and solution.
- Include actual test commands and outcomes. State which checks were skipped.
- Update documentation for changed behavior.
- Keep chat databases, notes, credentials, personal information and private screenshots outside the repository.
- Respect dependency licences. Do not redistribute model weights without authorization.
- Keep new exercises fictional, age-appropriate, educational and defensive. Do not add offensive automation, real-target exploitation, credential collection, command execution or hidden telemetry.

Submit a focused pull request with the relevant issue linked. A maintainer can review it, ask for changes and decide when it fits the roadmap. Be constructive and respectful.

See [SECURITY.md](SECURITY.md) for vulnerability reporting. Do not report sensitive details in public issues.


