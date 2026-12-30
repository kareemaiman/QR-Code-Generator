# Development Rules - QR Code Generator

These are the safety baseline for all changes. Read this file before modifying code.

## 1. File size and responsibility
- Every code file stays **under 400 lines**. Split by responsibility when it approaches the limit.
- One job per file, class and function.

## 2. Layer separation
| Layer | Files | May depend on |
|---|---|---|
| Configuration | `qr_designer/config.py` | standard library only |
| Logic | `qr_designer/core/` | `config`, `qrcode`, Pillow. **Never Tkinter.** |
| Presentation | `qr_designer/ui/` panels, widgets, theme | `config`, Tkinter, option lists from `core` |
| Controller | `ui/app.py`, `ui/output.py`, `ui/presets.py`, `cli.py` | all of the above |
| Tools and tests | `scripts/`, `tests/` | anything; test-only packages go in `requirements-dev.txt` |

Keep the root to launchers, documents and requirement files.

## 3. Centralized configuration
- No hardcoded paths, URLs, colors, sizes or tunables outside `qr_designer/config.py`.
- Never read, print, log or commit `.env` files, credentials or keys.

## 4. Error handling and logging
- Handle file, image and input failures; never crash or fail silently.
- Log full tracebacks for unexpected errors with `logging` (see `qr_designer/log_setup.py`).
- Tell the user what went wrong and what to do about it, in plain words.
- Do not log the encoded text: it may be private (Wi-Fi passwords, private links).

## 5. Code style
- PEP 8, type hints, and a docstring on every module, class and function.

## 6. GUI
- Use `tkinter`/`ttk` and Pillow only; the app needs nothing beyond `requirements.txt`.
- Dark theme; no unstyled default widgets.
- Keep the preview fast and the window responsive.

## 7. Documentation
- `project_plan.md`: goal, scope, architecture.
- `code_wiki.md`: single source of truth; update it with any structural change.
- `functions.md`: **generated**. Run `python3 scripts/parse_functions.py` after changing functions; never edit it by hand.
- `manual_tests.csv`: reproducible test cases; add one for each new feature.

- Run `.venv/bin/python -m unittest` before calling a change done.

## 8. Safety
- Move deprecated code to `archive/` instead of deleting it.
- Ask before running destructive or elevated commands (`rm`, `sudo`, `dd`, `killall`, `chmod -R`, ...).
- If a requirement is ambiguous, ask instead of guessing.
