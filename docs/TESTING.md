# Release candidate validation

## Repeatable checks

From the project root:

```powershell
python -m unittest discover -s tests -v
python -m compileall -q aegis install.py
node --check web/app.js
```

Node is optional for contributors; no Node runtime is required to use the app.

Observed during RC preparation: 13 unittest cases passed, including the original
learning and console checks, lesson/case structure, exact curated comparisons,
model selection, authorized feedback storage, chat deletion, SQLite snapshot
backup/restore with a pre-restore snapshot, invalid backup rejection, and copying
a clean installation to a temporary directory. HTTP handlers used an in-memory
request/response fixture; model inference was mocked. JS syntax and Python
compilation were checked. An Edge synthetic-API UI fixture passed navigation,
lessons, quizzes, code checks, case evidence, network steps, mentor reference
stream, notebook, progress, local-model setup, feedback and backup UI.

The test environment denies outbound loopback socket connections. The actual
Ollama list command failed with a socket permission error (not evidence of an app
bug). Live Python-to-Ollama inference, a live browser-to-service launch, Start menu
shortcut creation on the user's device, high-DPI and keyboard-only acceptance
checks remain pending. The lesson structure and selected definitions were tested;
a complete external expert review of all educational content is not claimed.
These tests are not a security audit and do not establish general model accuracy.

## Windows acceptance checklist (before tagging stable)

1. Close older AEGIS windows and terminals. Back up existing data if desired.
2. Extract the archive; run install-aegis.bat or use portable run-aegis.bat. Verify
   opening the app and (if installed) the Start menu shortcut.
3. Work through a lesson and quiz; verify next lesson and progress after restart.
4. Run Python Studio's first example and corrected challenge. Try a lab and case.
5. Configure the installed local Ollama model under Local AI setup. Ask a curated
   reference question ("Phishing vs clickjacking"), then an ordinary generated
   question ("Explain what a variable is with a simple example"). Confirm response
   streaming, Send/Stop and persisted history. Verify that a disconnected model
   produces a useful message while offline learning still works.
6. Flag a saved reply and reopen it through Settings. Save a note.
7. Create a snapshot. Recovery testing should use a separate test database,
   not your production workspace. The backup contains private data.
8. Resize the window; check controls at your normal Windows display scaling and
   use the keyboard (Ctrl+K, Ctrl+Enter, Escape then Tab in the editor).
9. Quit via the sidebar and confirm the server terminal exits.
10. Record real outcomes in the release notes. Tag the stable release only after
    acceptance, and keep the previous working version available until then.


## RC2 acceptance additions
- Select an installed model, open Local AI setup and choose Preload model. Verify the success message; compare cold and warm first-token times manually. Preloading is optional and uses RAM for up to five minutes.
- Ask for a Python example, check headings and code copying, and verify the waiting indicator.
- From a lesson, scroll down, type an unsaved note, open the mentor, then return to the lesson. Verify scroll position and note text.
- RC2 automated tests and JavaScript syntax check passed in Linux; live Windows, Ollama and browser UI tests were not run for this revision.

## 2.0.0 acceptance report
The maintainer reported successful launch, improved perceived response speed, code copying, return to lesson, correct phishing/clickjacking explanations, and preserved progress and notes on their Windows PC. This is a user report, not independent verification or a timed benchmark. Other checklist items are not confirmed by this report.
