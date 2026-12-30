# AEGIS AI — Learning Studio

**3.0 preview 1 · local-first defensive cybersecurity and Python education**

Start with [the Academy guide](docs/Academy.md) for the ten-level route, Operation Midnight, field labs, review schedule and Windows packages. This is a preview build. [Download the Academy source ZIP](https://github.com/jasonfred6/aegis-ai/archive/refs/tags/v3.0.0-preview.1.zip) or use the [stable releases](https://github.com/jasonfred6/aegis-ai/releases/latest).

The **Windows x64 preview installer** and **portable ZIP** include Python. For the ZIP, fully extract it and run **Start AEGIS.bat**. If you downloaded the source, use **try-preview.bat** with Python 3.11 or newer installed. All three use the same separate preview workspace at %LOCALAPPDATA%\AEGIS AI Preview\preview.sqlite3. Back up existing preview work before upgrading. The ordinary source launcher and install script use the regular workspace.

AEGIS is a guided learning workspace for someone starting from zero. It combines
structured explanations, hands-on simulated practice, beginner coding challenges,
a notebook and an optional local AI mentor. Lessons, quizzes, simulations and the
reference library work without downloading a model.

## Launch from source on Windows

1. Install Python 3.11 or later from python.org (enable the PATH option). Microsoft
   Edge is included on most Windows systems. No Node, Rust or pip packages required.
2. Extract the complete ZIP into a new folder. Do not extract over an existing
   AEGIS installation. Close older AEGIS windows first.
3. If you have used an earlier AEGIS version, optionally back up
   `%LOCALAPPDATA%\AEGIS AI\conversations.sqlite3` while both apps are closed.
   The application deliberately uses the same database and can read earlier progress,
   conversations and notes. Alternatively, use the separate test database command below.
4. Double-click **install-aegis.bat** for an optional per-user Windows installation and Start menu shortcut. No administrator access is needed. Alternatively, double-click **run-aegis.bat** to use the portable source folder directly. AEGIS launches in an Edge app window (or opens your default browser when Edge is not found). Keep its terminal window open. Python must already be installed; this is a script-based setup, not a signed EXE installer.
5. Choose **Review the ticket**, **Start the course** or the Python path. Use **Quit AEGIS** in
   the sidebar when finished (or Ctrl+C in the terminal).

If you prefer PowerShell, open it in the extracted folder and run:

```powershell
python --version
python -m aegis
```

If you want to try the application **without touching your earlier data**, run this
instead of the batch file:

```powershell
python -m aegis --db preview-data.sqlite3
```

If the window does not open, stop the service with Ctrl+C. Run `python -m aegis --no-browser` in a private terminal and open the entire single-use link in Edge within two minutes. Never share that link or capture it in screenshots. Do not close the terminal while learning. No public server or
account is required. Use the app on your own computer only.

## Optional AI mentor

Install Ollama from its official website and download a model compatible with your
computer. Start Ollama, open the AI Mentor, click **Local AI setup**, refresh the connection, select a model and save your preference. The application uses Ollama's local API at 127.0.0.1:11434. It does not
download models or require API keys. Larger models may respond slowly, especially
on CPU. The mentor also has an offline reference mode for known topics. The
reference library, guided explanations and quiz feedback do not depend on AI.

Local language models can still confuse terms or produce incorrect or inappropriate
answers. AEGIS includes curated explanations and sources, including a specific
comparison between phishing and clickjacking, and supplies relevant lesson context
to the mentor. It is not a fact-checking guarantee, and the mentor prompt is not
a security boundary. Verify important claims against the referenced documentation.

## What is included

| Workspace | Function |
|---|---|
| Overview | Story, personalized plan, daily practice and next skill |
| Skill map | Ten levels with field guides, exercises and gated checkpoints |
| Field labs | Ten fictional simulations, including five linked chapters |
| Review queue | Topic practice triggered by mistakes and scheduled recall |
| Academy | 24 guided lessons across cybersecurity and Python; explanations, interactive concepts, worked examples and knowledge checks |
| Network Lab | Step-by-step conceptual network simulation, no actual network scanning |
| Investigations | 14 fictional practice cases with evidence marking and feedback |
| Python Studio | Seven beginner challenges, a code editor, hints, output checks and saved drafts |
| AI Mentor | Local Ollama model selection, streamed answers, conversations and curated reference mode |
| Library and Notebook | Searchable reference material, source links and lesson notes |
| My Progress | XP, badges, active-day streak, skill coverage and printable local completion record |

The coding console intentionally implements a limited Python subset with a bounded
AST interpreter. It does not execute arbitrary Python, import modules, access files,
make network calls or run system commands. Checks compare console output and selected executed constructs.
Passing a sample cannot prove general program correctness. Advanced Python still requires a separate editor.

See [Privacy and local data](PRIVACY.md) for retention, backups, AI processing and the optional workspace reset.

## Settings, feedback and recovery

- Open **Settings & backup** from the sidebar to configure local AI.
- Flag a saved answer using **Flag answer**. Select a concern and add a note if desired. Reports remain local and can be reviewed in Settings. Nothing is sent to GitHub or any service. Deleting a chat deletes its linked reports.
- Choose **Create backup** to create a full SQLite snapshot (conversations, progress, drafts, notes, preferences and feedback). AEGIS shows the saved location. Store the snapshot securely; it is not encrypted.
- To recover, close all AEGIS windows AND their server terminals. Run **restore-backup.bat**, select one of your own snapshots and type RESTORE to confirm replacing the active workspace. A pre-restore snapshot is created if the workspace already exists. To restore to a separate test database instead, use `python -m aegis.maintenance --db restored.sqlite3 --source "PATH_TO_YOUR_BACKUP"`, then launch with `python -m aegis --db restored.sqlite3`.
- Keyboard shortcuts: Ctrl+K searches, Ctrl+Enter runs Python, Enter sends chat (Shift+Enter inserts a new line); Escape then Tab leaves the editor.

## Academy preview

![AEGIS Academy overview](docs/screenshots/academy.png)

## Course screens

These images were rendered from the actual release-candidate frontend in Edge using a synthetic
test fixture, not from a live Ollama session. The mock:local model shown in the setup example is synthetic. Progress in the first screenshot
represents a fresh fixture, not real project users or adoption.

![Overview](docs/screenshots/overview.png)

![Interactive CIA triad lesson](docs/screenshots/cia-triad.png)

![Python Studio](docs/screenshots/python-studio.png)

![Local AI setup (mock model)](docs/screenshots/local-ai-setup.png)

## Data and scope

The Python service binds only to 127.0.0.1 on a local port. SQLite stores conversations,
notes, drafts and progress on your machine; this database is not encrypted. Do not
enter secrets. External documentation links open their websites when clicked.
The simulation and investigations use fictional data, and AEGIS does not perform
real-target attacks, scanning or autonomous actions. There is no telemetry feature.

This release uses script-based Windows setup. The maintainer reported passing six local acceptance checks on RC2; broader compatibility, recovery and accessibility checks are not independently verified. See the testing notes for scope.
See [testing notes](docs/TESTING.md), [architecture](docs/ARCHITECTURE.md),
[roadmap](ROADMAP.md), [contribution guide](CONTRIBUTING.md) and
[security policy](SECURITY.md). The original MIT license is retained.
