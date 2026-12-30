# Code Wiki - QR Code Generator

## Project Goals
The goal of this project is to provide a versatile, aesthetically pleasing QR Code Generator. It allows users to encode text or URLs into QR codes and customize the visual style (colors, gradients, module shapes, and logo overlays in the center) via an intuitive, modern graphical user interface (GUI).

## Project Metadata
- **Current Version**: 1.0.0
- **Project Start Date**: June 16, 2026
- **Latest Update Date**: December 30, 2026
- **Programming Languages**: Python 3
- **Libraries Used**:
  - `qrcode` (for generating QR code matrices)
  - `Pillow` / `PIL` (for image manipulation, gradients, and logo overlays)
  - `tkinter` & `ttk` (for the GUI implementation)
  - `zxing-cpp` (development only: decodes codes in the tests)
- **Database Schema**: N/A (No database used)
- **Methodologies**: Object-Oriented Programming (OOP) for GUI components, modular functional programming for QR generation.

---

## File Structure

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

## Architecture

- `ui/app.py` is the controller. It builds a `core.design.Design` from `ui/look.LookState` and passes it to `core`.
- `core/logo.py` works in module units: it removes whole modules under the logo and shrinks the logo until the
  removed share is within `LOGO_SAFETY_MARGIN` of the error correction level. PNG and SVG share this layout.
- `core/render.py` draws shapes with the `qrcode` drawers and composites color through them.
  `core/svg.py` draws the same shapes as vectors; the finder squares stay solid in both.
- `core/store.py` keeps the look and presets in `~/.config/qr-code-designer/settings.json`.
- Errors go to `logs/qr_designer.log`. Encoded content is never logged or saved.

Every function is listed in `functions.md`.

---

## Requirements Tracking

### Completed Requirements
- [x] Basic QR code generation from URL
- [x] Rounded module drawer style
- [x] Dominant color extraction from logo for gradient generation
- [x] Center logo overlay with white background circle buffer
- [x] Implement Graphical User Interface (GUI)
- [x] Add preview window in the GUI for real-time visualization
- [x] Support encoding arbitrary text, not just URLs
- [x] Interactive controls for QR styles (module drawers: Rounded, Square, Circle, etc.)
- [x] Interactive controls for colors/gradients (solid colors, radial/horizontal/vertical/square gradients)
- [x] Toggle logo overlay on/off, with option to select custom logo file
- [x] Ability to choose custom destination path for saving files
- [x] Dynamic auto-extraction configuration matching solid vs gradient mask selection
- [x] Logo buffer with extra visual spacing avoiding touching module squares
- [x] Safety constraint mechanism capping logo width dynamically against error correction limits
- [x] Dynamic character counting and limit labels for all error correction levels

- [x] Wi-Fi, contact and email templates
- [x] PNG/SVG/JPEG export with size choice, transparency, clipboard
- [x] Presets and restored last look
- [x] Automated tests, requirements files, app menu launcher

### In Progress
- [ ] Manual scan testing with a phone (`manual_tests.csv`)

### Backlog
- Nothing planned.
