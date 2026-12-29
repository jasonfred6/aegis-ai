# Architecture

The browser-based user interface runs locally in an Edge app window or a default
browser. No frontend compilation or dependency installation is needed.

- `aegis/server.py`: standard-library HTTP service, serving packaged web files and
  validated local JSON endpoints. Binds to loopback, checks Host/Origin, and uses a
  per-launch token for API access. Streaming mentor events use JSON lines.
- `aegis/storage.py`: SQLite-backed workspace state and conversation history.
  Earlier schema is retained. New custom state uses workspace keys.
- `aegis/academy.py`, `curriculum.py`, `lessons.py`, `knowledge.py`,
  `practice.py`: curated education, lesson structure, fictional cases and references.
- `aegis/ollama.py`: existing local Ollama integration and mentor instructions.
- `aegis/studio.py`: bounded interpreter for basic learning expressions and
  statements, with explicit syntax and operation limits.
- `web/index.html`, `styles.css`, `app.js`: navigation, interface, lesson
  interactions, progress rendering and API client. Icons and visuals are local.
- `tests/test_v2.py`: regression tests exercising the curriculum, console,
  internal HTTP request/response handling and mocked model integration.

Keep content independent of the mentor so the learning experience remains usable
without AI. Keep new simulations fictional. Review arbitrary text output as
untrusted; do not add automated model-driven command execution, scanning or
file access. Do not deploy this local server directly on the internet.

- `install.py` / `install-aegis.bat`: explicit per-user Windows copy and Start menu shortcut.
- `aegis/maintenance.py`: locally selected SQLite snapshot recovery with validation and a pre-restore backup.
- Feedback is attached to saved assistant-message IDs and deleted with its chat; model preferences are local workspace keys.
