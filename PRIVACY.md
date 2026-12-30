# AEGIS Learning Studio · Local data guide

The desktop app is designed for one learner per operating system account. There is no AEGIS sign-in, advertising, analytics, user directory, upload service or automatic submission to the maintainer. A public clone does not include your local workspace. Use fictional data only. Do not paste private logs, credentials, student records or identifying information.

## What is retained

The default Windows database is `%LOCALAPPDATA%\AEGIS AI\conversations.sqlite3`. A custom `--db` location overrides this. The file and backups are **unencrypted**. Keep them under your own private, access-controlled profile and use device encryption. Do not share the profile, forward the service port or put workspaces in a shared or synchronised folder.

- Chats contain your prompts, completed replies, a title derived from up to 72 characters of the first prompt, tutor mode, IDs and update times. Interrupted responses may leave the submitted prompt. Flagging a saved answer stores its ID, category, your optional comment and the time locally.
- The app keeps the course you selected, onboarding and resume state, preferred model, attempts, passes, lab completion, saved notes and Python drafts. Editing can auto-save code, and Run and Check also save it. The main interface loads saved notes, chat titles, progress and reports into the browser. It requests individual chat contents and drafts as needed.
- Academy saves optional preferences, completed labs and checkpoints, chapter lead choices, missed topic IDs and counts, review dates, a streak count and rest-day flag, the latest active date and its completed activity IDs, the latest daily completion date, and the final completion date. XP is computed. No timer, individual click log or learner name is needed. The optional certificate name stays in the open page. Printing and saving PDFs can create copies outside AEGIS.
- The Python service sees loopback requests and browser headers. It suppresses normal access logs. Automatic launch passes a two-minute single-use grant via the URL fragment. The app clears the fragment and exchanges the grant for a credential in the tab's session storage. Quit invalidates the service. The manual launch option prints the private launch link. Treat browser sessions, terminal history, extensions and process command lines as sensitive.
- A backup contains the whole database, including reports and drafts. Recovery may create another safety snapshot. The legacy desktop interface also supports plain-text note exports. Copying code uses your system clipboard. OS backups, clipboard history, browser restoration, downloaded files and diagnostics are outside the app's control.

## What can leave the app

- The app asks the local Ollama service on 127.0.0.1 port 11434 for installed models. Optional preloading sends the model name and an empty prompt. A generated response uses the selected model, tutor instructions, recent chat context (up to 16 messages and 8,000 characters of history), and applicable lesson and reference text. The service may keep the model loaded for five minutes. Curated answers do not need model inference. AEGIS includes the selected course topic when coaching. Only if you enable sharing in your plan does it add your preferences, latest checkpoint, current stage and review focus including a recent missed topic. This extra context is not saved as a chat prompt. A reply can mention it and that reply is saved. Notes, feedback and code drafts are not included automatically. Anything pasted into chat can be included.
- Use a trusted local Ollama installation. AEGIS filters models marked remote and does not call a hosted AI API directly. It cannot guarantee what a separate service does with requests. Review [Ollama's local settings](https://docs.ollama.com/faq) and disable cloud features in that service if required.
- External reference and download links open only when selected. The website can see normal request information such as the IP address and browser. GitHub handles repository visits, releases, contributions, issue reports and automation under its own terms. Reports you post publicly may be copied. Remove personal data and private launch links first.

## Control and deletion

The Windows Academy installer, portable ZIP and source preview launcher use a separate database at `%LOCALAPPDATA%\AEGIS AI Preview\preview.sqlite3`. Use its exact path with the reset command if you intend to reset the preview. Unsaved note edits stay in the active tab during navigation and disappear at reload or close.

Data stays until you remove it. There is no remote account to delete. Delete an individual conversation from the mentor to remove its messages and linked reports. Save an empty note or clear and save a draft to remove its text. Quit the app when done.

For a full local reset, close **all** AEGIS windows and server terminals first. Run `python -m aegis.erase` in the app folder. Use `--db "PATH"` for a separate workspace. Verify the displayed target. Only the exact confirmation clears the five application tables. This is irreversible without an earlier backup. No backup is created by the reset.

Review the database's adjacent `backups` directory separately, along with any copies or exports. Delete only the snapshots you intend to discard. Restoring an old snapshot can bring deleted data back. Logical deletion does not guarantee forensic erasure of storage or independent copies.
