# AEGIS AI · 0.2.0

A desktop study space for defensive cybersecurity and Python. Work through a fictional incident, write down what the evidence supports, then ask a local model for a hint. The practice material and notebook work without a model.

## Start on Windows

1. Extract the entire source archive to a folder. Use Python 3.11+ with Tkinter and SQLite. No pip packages are required.
2. Double-click **run-aegis.bat**, or open PowerShell in this folder and run `python -m aegis`.
3. Open **Practice** and try **The sign-in alert** under **Cases**. Choose an answer and use the explanation to check your reasoning.
4. For chat, start [Ollama](https://ollama.com/) and run `ollama list` in PowerShell. If you need a local chat model, one option is `ollama pull llama3.2:3b`. Review its licence and download size first. Choose **Refresh** in AEGIS and select a downloaded chat model.

## How to study

- **Tutor** offers Security coach, Python tutor and Learning. Pick a mode before sending the first message. Use Ctrl+Enter to send, Enter for a new line, Esc to stop, and Ctrl+N for a new chat. The first words can take time while Ollama loads the model. You can use Practice in the meantime.
- **Practice** includes six introductory lessons and eight fictional investigations. Continue opens the first unfinished exercise. A correct answer marks it passed. Repeat attempts count as answers, not additional passes.
- **Ask coach** fills a new draft with the scenario and question. It does not include your notes or automatically submit the draft. The local model may still give away the answer.
- **Review** lists attempted exercises and saved notes, showing unfinished work first. Save explicitly, navigate away or close normally to save. Export creates an unencrypted text file containing notes only. Keep it outside the repository.
- **History** searches chat titles. Use Chats in a narrow window. Rename, delete or reopen a conversation. Copy reply copies the last completed answer.

## Troubleshooting

If the tutor is unavailable, check that Ollama is running and that a downloaded chat model appears in `ollama list`. Click Refresh. AEGIS uses 127.0.0.1 on port 11434. A custom Ollama address is not supported. For slow responses, try a smaller installed model or a shorter chat. Streaming improves feedback but does not speed up inference. Stop discards the incomplete reply. Retry reuses the last unanswered question. The service may continue processing briefly after Stop.

If the launcher fails, run `python --version` and `python -m tkinter` to check the installation. If the model or mode controls look small, enlarge the window. Only Windows has been targeted for this release.

## Privacy and limits

AEGIS uses the same local database as v0.1 and adds progress and settings tables. On Windows this is `%LOCALAPPDATA%\AEGIS AI\conversations.sqlite3`. Close AEGIS before backing up that file. Chat history, titles and notes are **unencrypted**. Keep passwords, real incident records and personal information out. Deletion is not secure erasure.

The client bypasses proxies, rejects redirects and excludes known cloud tags and remote model metadata. Ollama itself controls model execution. Use a trusted downloaded model and check your service configuration. Chat includes up to 30 recent messages within a 16,000-character history budget. Models may truncate earlier or answer incorrectly. Coach prompts are guidance, not guaranteed filtering. The application has no command runner, scanner, or browser integration. Code examples are displayed as text.

## Development

Run `python -m unittest discover -s tests -v` from the project root. The tests use synthetic chat responses and temporary databases. GUI tests need a working Tk display and skip if unavailable. Before publishing, test a real model, stop and retry a reply, and reopen one saved exercise. See [contribution guidelines](CONTRIBUTING.md), [security policy](SECURITY.md) and [changes](CHANGELOG.md).

Reference material: [Ollama chat API](https://docs.ollama.com/api/chat), [Ollama streaming](https://docs.ollama.com/api/streaming), [CISA Secure Our World](https://www.cisa.gov/secure-our-world).

MIT licence. See [LICENSE](LICENSE). Model weights are not included and have their own licences.
