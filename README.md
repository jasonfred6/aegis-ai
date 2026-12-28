<p align="center">
  <img src="assets/banner.svg" alt="AEGIS AI — defensive security, Python, and local AI" width="100%">
</p>

<p align="center">
  <strong>Learn to reason through security incidents, one exercise at a time.</strong>
</p>

<p align="center">
  <a href="https://github.com/jasonfred6/aegis-ai/tags">Version 0.2.0</a> ·
  <a href="LICENSE">MIT License</a> ·
  <a href="https://github.com/jasonfred6/aegis-ai/actions/workflows/tests.yml">Windows tests</a> ·
  <a href="ROADMAP.md">Roadmap</a>
</p>

AEGIS AI is a Windows desktop learning workspace for beginners studying defensive cybersecurity and Python. Investigate fictional evidence, check your conclusions, and keep a personal learning notebook. An optional local Ollama model can help explain concepts or coach you through a question.

## What's inside

| Workspace | What you can do |
| --- | --- |
| **Tutor** | Chat with Security coach, Python tutor or Learning mode. See output as it arrives, stop or retry a reply and search saved chat titles. |
| **Practice** | Work through **14 exercises**: six foundation lessons and eight fictional investigations covering identity, phishing, access control, recovery, privacy, log analysis, device safety and incident response. |
| **Review** | Reopen attempted exercises, review saved observations and export personal notes as plain text. |

Practice and Review work without an AI model. AEGIS has no command runner, network scanner or browser integration.

## Quick start on Windows

### 1. Get the project

- Install [Python](https://www.python.org/downloads/windows/) 3.11 or later with Tkinter and SQLite (included in the standard Windows installer). Enable the option to add Python to PATH.
- Open the green **Code** menu on this repository and choose **Download ZIP**, or clone with Git:

```powershell
git clone https://github.com/jasonfred6/aegis-ai.git
cd aegis-ai
```

If you downloaded a ZIP, extract it and open the extracted folder. No pip packages are required.

### 2. Launch AEGIS

Double-click `run-aegis.bat`, or open PowerShell in the project folder and run:

```powershell
python -m aegis
```

Select **Practice → Cases → The sign-in alert** for your first investigation. Read the evidence, choose a conclusion, review the explanation and save a note.

### 3. Enable local AI (optional)

Install and start [Ollama](https://ollama.com/download/windows). List models already on your computer:

```powershell
ollama list
```

If you do not have a chat model, one option is:

```powershell
ollama pull llama3.2:3b
```

Review the model's licence and download size first. Return to AEGIS, click **Refresh**, choose a downloaded model and select a learning mode before sending your first message. The first response can take time while the model loads. No paid API key is required for a downloaded local model.

## A guided learning session

1. Start a foundation lesson or fictional case in **Practice**.
2. Make your own observation before choosing an answer.
3. Use the hint or feedback, then retry if needed.
4. Record your reasoning in Field notes and save.
5. Use **Ask coach** to prepare a draft question about the case in Tutor. Your private field notes are not included automatically.
6. Return to **Review** to revisit unfinished exercises.

See the [learner guide](docs/learning.md) for suggested starting sequences and keyboard shortcuts.

## Troubleshooting

| Problem | Try this |
| --- | --- |
| App does not start | Run `python --version` and `python -m tkinter` to verify your Python installation. |
| No model appears | Check that Ollama is running, run `ollama list`, then click Refresh. |
| Model is slow | Allow time for the first load, shorten the conversation or choose a smaller downloaded model. Streaming improves feedback, not inference speed. |
| Reply stops or fails | Stop discards an incomplete answer. Retry reuses the last unanswered question. Ollama may continue briefly after Stop. |
| Window feels crowded | Enlarge the window. Use Chats to open history in a narrow layout. |

## Privacy and learning limits

- Data is stored locally in `%LOCALAPPDATA%\AEGIS AI\conversations.sqlite3` on Windows. Conversations, titles and notes are **unencrypted**. Close AEGIS before backing up the database. Deleting a conversation does not guarantee secure erasure.
- The chat client uses Ollama at `127.0.0.1:11434`, bypasses proxies and rejects redirects. It filters known cloud model tags and remote metadata; Ollama itself controls execution, so confirm the service configuration and use a trusted downloaded model.
- Chat includes up to 30 recent messages within a 16,000-character history budget. Models may truncate context or produce inaccurate answers. Coaching prompts are not a guaranteed safety filter. Do not submit credentials, real incident records or personal data.
- Training examples use fictional records and focus on defensive reasoning. Only practice security activities within systems and environments for which you have explicit authorization. Code examples are displayed as text.

## Development

```powershell
python -m unittest discover -s tests -v
```

The test suite uses synthetic model responses and temporary databases. GUI tests require a working Tk display and may skip when it is unavailable. See current [CI runs](https://github.com/jasonfred6/aegis-ai/actions/workflows/tests.yml) for results; live model behavior also needs a manual check.

```text
aegis/      Desktop UI, local model client, storage and exercises
tests/      Unit and GUI regression checks
assets/     Project logo and banner
docs/       Learning and brand guidance
.github/    CI, issue templates and pull request checklist
```

## Help improve AEGIS

Found a problem or have an idea? [Open an issue](https://github.com/jasonfred6/aegis-ai/issues/new/choose) using the appropriate template. Contributions to documentation, accessibility, testing and fictional learning scenarios are welcome.

- [Contributing](CONTRIBUTING.md)
- [Development roadmap](ROADMAP.md)
- [Security reporting](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Brand assets](docs/branding.md)

AEGIS is available under the [MIT License](LICENSE). Model weights are not bundled and have their own licences.

References: [Ollama API](https://docs.ollama.com/api/chat), [Ollama streaming](https://docs.ollama.com/api/streaming), [CISA Secure Our World](https://www.cisa.gov/secure-our-world).

## Application screenshots

### AI Tutor
![AI Tutor](assets/tutor.png)

### Practice Studio
![Practice Studio](assets/practice.png)

### Review Notebook
![Review Notebook](assets/review.png)