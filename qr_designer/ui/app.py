"""QR Code Designer: connects the window panels to the QR logic."""

import io
import logging
import os
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

from PIL import Image, ImageDraw

from qr_designer import config
from qr_designer.core import colors, encode, export, logo, render
from qr_designer.core.design import ERROR_LEVELS, SOLID_FILL, Color, Design
from qr_designer.core.store import Store
from qr_designer.log_setup import setup_logging
from qr_designer.ui.look import LookState
from qr_designer.ui.output import OutputActions
from qr_designer.ui.presets import PresetActions
from qr_designer.ui.preview_panel import PreviewPanel
from qr_designer.ui.settings_panel import Callbacks, SettingsPanel
from qr_designer.ui.theme import apply_theme

log = logging.getLogger(__name__)

LOGO_ERRORS = (OSError, ValueError, Image.DecompressionBombError)


def to_hex(color: Color) -> str:
    """Format an RGB tuple as #rrggbb."""
    return "#%02x%02x%02x" % color


def on_checkerboard(image: Image.Image) -> Image.Image:
    """Show transparency the way image editors do."""
    light, dark = config.CHECKER_COLORS
    board = Image.new("RGB", image.size, light)
    draw, step = ImageDraw.Draw(board), config.CHECKER_SIZE
    for top in range(0, image.height, step):
        for left in range((top // step % 2) * step, image.width, step * 2):
            draw.rectangle((left, top, left + step - 1, top + step - 1), fill=dark)
    board.paste(image, mask=image)
    return board


class QRGeneratorApp(PresetActions, OutputActions):
    """Holds the current design and keeps the panels in step with it."""

    def __init__(self, root: tk.Tk, store: Store | None = None) -> None:
        """Build the window and draw the first preview."""
        self.root = root
        self.store = store or Store()
        self.has_preview = False
        self._pending: str | None = None

        self._setup_window()
        fonts = apply_theme(root)
        self.look = LookState(self.store.last)
        self.settings = SettingsPanel(root, fonts, self.look, self._callbacks())
        self.settings.grid(row=0, column=0, sticky="nsew", padx=(16, 4), pady=16)
        self.preview = PreviewPanel(root, fonts, self.schedule_render, self.save_qr,
                                    self.copy_qr)
        self.preview.grid(row=0, column=1, sticky="nsew", padx=(4, 16), pady=16)

        root.bind("<Control-s>", lambda e: self.save_qr())
        root.bind("<Control-C>", lambda e: self.copy_qr())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.settings.show_presets(sorted(self.store.presets))
        self.refresh_all()

    def _setup_window(self) -> None:
        """Title, size and grid layout of the main window."""
        height = min(config.WINDOW_HEIGHT, self.root.winfo_screenheight() - config.SCREEN_MARGIN)
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{height}")
        self.root.minsize(*config.WINDOW_MIN_SIZE)
        self.root.configure(bg=config.BG)
        self.root.columnconfigure(0, minsize=config.SETTINGS_WIDTH)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.report_callback_exception = self.on_unexpected_error

    def _callbacks(self) -> Callbacks:
        """Event handlers handed to the settings panel."""
        return Callbacks(
            content_changed=self.on_content_changed, design_changed=self.schedule_render,
            error_level_changed=self.on_content_changed, fill_style_changed=self.on_fill_style,
            auto_color_changed=self.on_auto_color, logo_size_changed=self.on_logo_size,
            pick_color=self.pick_color, upload_logo=self.upload_logo,
            load_preset=self.load_preset, save_preset=self.save_preset,
            delete_preset=self.delete_preset,
        )

    # --- Events ---

    def on_unexpected_error(self, exc_type, exc_value, traceback) -> None:
        """Last resort for bugs inside Tk callbacks: log them and say so."""
        log.error("Unexpected error", exc_info=(exc_type, exc_value, traceback))
        messagebox.showerror(
            "Unexpected error", f"Something went wrong: {exc_value}\n\nDetails: {config.LOG_FILE}")

    def refresh_all(self) -> None:
        """Bring every widget in line after the whole look changes."""
        path = self.look.logo_path
        if path and not os.path.exists(path):
            log.warning("Saved logo is missing: %s", path)
            self.look.logo_path = path = ""
        self.settings.show_logo_name(os.path.basename(path))
        self.settings.show_logo_size()
        self.update_color_state()
        self.on_content_changed()

    def on_content_changed(self) -> None:
        """Refresh the counter and preview after the text or its limit changes."""
        self.update_char_count()
        self.schedule_render()

    def on_fill_style(self) -> None:
        """Solid fills have no secondary color."""
        self.update_color_state()
        self.schedule_render()

    def on_auto_color(self) -> None:
        """Turn taking colors from the logo on or off."""
        if self.look.auto_color.get():
            self.extract_logo_colors()
        self.update_color_state()
        self.schedule_render()

    def on_logo_size(self) -> None:
        """Follow the slider."""
        self.settings.show_logo_size()
        if self.look.enable_logo.get() and self.look.logo_path:
            self.schedule_render()

    def pick_color(self, key: str) -> None:
        """Ask for a color for one swatch."""
        rgb, _ = colorchooser.askcolor(initialcolor=to_hex(self.look.colors[key]))
        if rgb:
            self.look.colors[key] = tuple(int(x) for x in rgb)
            self.update_color_state()
            self.schedule_render()

    def upload_logo(self) -> None:
        """Ask for a logo file and switch the logo on."""
        path = filedialog.askopenfilename(filetypes=config.IMAGE_FILE_TYPES)
        if path:
            self.set_logo(path)

    def set_logo(self, path: str) -> None:
        """Use the image at `path` as the logo, or explain why it can't be used."""
        try:
            logo.load_logo(path)
        except LOGO_ERRORS as error:
            log.exception("Could not open logo")
            messagebox.showerror(
                "Logo", f"Could not open that image. Try a PNG or JPEG file.\n\n{error}")
            return
        self.look.logo_path = path
        self.settings.show_logo_name(os.path.basename(path))
        self.look.enable_logo.set(True)
        if self.look.auto_color.get():
            self.extract_logo_colors()
            self.update_color_state()
        self.schedule_render()

    def extract_logo_colors(self) -> None:
        """Set the module colors from the logo, if there is one."""
        if not self.look.logo_path:
            return
        try:
            primary, secondary = colors.extract_dominant_colors(self.look.logo_path, 2)
        except LOGO_ERRORS as error:
            log.exception("Could not read logo colors")
            messagebox.showerror(
                "Logo", f"Could not read colors from the logo. Choose it again.\n\n{error}")
            return
        self.look.colors.update(primary=primary, secondary=secondary)

    # --- State shown in the panels ---

    def update_color_state(self) -> None:
        """Repaint the swatches and enable the ones that apply."""
        auto = self.look.auto_color.get()
        solid = self.look.fill_style.get() == SOLID_FILL
        for key, color in self.look.colors.items():
            unused = key == "secondary" and solid
            text_color = "#000000" if sum(color) > 382 else "#ffffff"
            self.settings.show_swatch(key, None if unused else to_hex(color), text_color,
                                      key == "background" or not auto)

    def update_char_count(self) -> None:
        """Show how much of the capacity the content uses."""
        try:
            used = len(self.settings.content.payload().encode("utf-8"))
        except ValueError:
            used = 0  # incomplete form; the preview explains what is missing
        limit = ERROR_LEVELS[self.look.error_level.get()][2]
        self.settings.content.show_count(used, limit)

    # --- Rendering ---

    def schedule_render(self) -> None:
        """Coalesce bursts of events (typing, dragging, resizing) into one render."""
        if self._pending:
            self.root.after_cancel(self._pending)
        self._pending = self.root.after(config.DEBOUNCE_MS, self.render_preview)

    def flush_render(self) -> None:
        """Run a waiting render now, so output matches the latest settings."""
        if self._pending:
            self.root.after_cancel(self._pending)
            self.render_preview()

    def render_preview(self) -> None:
        """Draw the design at the size it is shown."""
        self._pending = None
        self.has_preview = False
        design = self.look.design()
        side = self.preview.available_side()
        try:
            qr = encode.build_matrix(self.settings.content.payload(), design.error_level)
            box = min(config.EXPORT_BOX_SIZE, export.even_box_size(qr, side))
            image = render.render(qr, design, box)
        except LOGO_ERRORS as error:
            if isinstance(error, OSError):
                log.exception("Could not render the preview")
            self.preview.show_message(str(error))
            return

        if image.width != side:
            image = image.resize((side, side), Image.Resampling.LANCZOS)
        if design.transparent:
            image = on_checkerboard(image)
        buffer = io.BytesIO()
        image.save(buffer, "PPM")
        self.preview.show_image(buffer.getvalue())
        self.has_preview = True
        self.show_summary(qr, design)

    def show_summary(self, qr, design: Design) -> None:
        """Describe the export, or warn about anything that affects scanning."""
        if colors.is_low_contrast(design.module_colors(), design.background):
            self.preview.show_status("Low contrast: some scanners may not read this",
                                     config.WARNING)
            return
        pixels = export.export_pixels(qr, self.look.export_size.get())
        text = f"Version {qr.version}  ·  exports at {pixels} × {pixels} px"
        if design.logo_path:
            used = logo.layout_logo(qr, design).ratio
            if used < design.logo_ratio - 0.005:
                text += f"  ·  logo limited to {used:.0%}"
        self.preview.show_status(text)


def main() -> None:
    """Start the application."""
    setup_logging()
    try:
        root = tk.Tk(className="qr-code-designer")
    except tk.TclError:
        log.exception("Could not open a window; is a display available?")
        raise SystemExit(1)
    QRGeneratorApp(root)
    root.mainloop()
