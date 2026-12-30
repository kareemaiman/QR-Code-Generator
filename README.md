# Premium QR Code Generator with Custom Aesthetics

A highly-customizable, modern, dark-themed QR Code Generator built in Python. This tool gives you complete control over style, design layout, colors, and logos to generate premium-looking QR codes for websites, social media, branding, and text data.

---

## ✨ Features

- **Live preview** in a dark interface; no refresh button.
- **Content templates:** text or link, Wi-Fi, contact card and email.
- **Six module shapes**, solid or gradient fills, transparent background.
- **Center logo** with a clean cut-out, automatically limited so the code still scans.
- **Export** to PNG, SVG or JPEG from 512 to 4096 px, or copy straight to the clipboard.
- **Presets:** save named looks; the last look is restored on startup. Content and Wi-Fi passwords are never saved.

---

## 🛠️ Installation

Needs Python 3.10+ with Tkinter.

```bash
git clone https://github.com/kareemaiman/QR-Code-Generator.git
cd QR-Code-Generator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

To add it to your Linux app menu:

```bash
.venv/bin/python scripts/install_launcher.py
```

Copying to the clipboard needs `wl-clipboard` (Wayland) or `xclip` (X11).

---

## 🚀 How to Run

```bash
.venv/bin/python app.py
```

`.venv/bin/python QR_GEN.py` writes the preset logo code (URL and logo are set in `qr_designer/config.py`) to `output/`.

---

## 🧪 Tests

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m unittest
```

The tests decode generated codes with `zxing-cpp`. SVG checks also need ImageMagick or `rsvg-convert`.

---

## 📦 Project Structure

```
qr-code-generator/
├── app.py, QR_GEN.py     # Short launchers: window and command line
├── qr_designer/
│   ├── config.py         # All paths, defaults, colors and tunables
│   ├── log_setup.py
│   ├── cli.py
│   ├── core/             # QR logic, never imports Tkinter
│   │   ├── design.py, encode.py, render.py, svg.py, export.py
│   │   ├── logo.py, colors.py, templates.py
│   │   └── store.py, clipboard.py
│   └── ui/               # Tkinter window, panels, theme
├── scripts/              # parse_functions.py, install_launcher.py
├── tests/                # unittest suite, including decode checks
├── assets/               # Icon and logo
├── output/               # Generated codes (not in git)
└── archive/              # Deprecated code
```

Also at the root: `project_plan.md`, `dev_rules.md`, `code_wiki.md`, `functions.md`, `manual_tests.csv`.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for more information.
