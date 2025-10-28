"""
AOS - A minimal mobile OS UI prototype using Tkinter.

Requirements implemented:
- Main file named aos.py.
- Auto-create ./icons directory next to this file.
- Auto-scan ./icons for .png icons and derive labels from filenames.
- Centered, non-resizable window styled like a simple mobile home screen.
- Grid layout of app icons with labels; clicking prints to console.
- Modern flat UI colors; subtle rounded icon containers.
- Clear structure for easy expansion.

To run:
    python aos.py

Place icons in: ./icons/
Use ~64-128px PNGs with transparent background for best results.
"""

import os
import sys
import math
import pathlib
import tkinter as tk
from tkinter import ttk


# -----------------------------
# Configuration constants
# -----------------------------
APP_TITLE = "AOS"
WINDOW_WIDTH = 420
WINDOW_HEIGHT = 750
WINDOW_BG = "#F6F7F9"  # light neutral background
DOCK_BG = "#FFFFFF"     # white card for dock or bottom area
TEXT_PRIMARY = "#1F2937"  # slate-800
TEXT_SECONDARY = "#6B7280"  # slate-500
TILE_BG = "#FFFFFF"  # tile background
TILE_BORDER = "#E5E7EB"  # soft border
ACCENT = "#2563EB"  # blue-600

ICON_SIZE = 64  # target icon size in pixels
TILE_CORNER_RADIUS = 16
TILE_PAD = 14
GRID_COLUMNS = 3
GRID_GAP_X = 12
GRID_GAP_Y = 18


def ensure_icons_dir(base_dir: str) -> str:
    """Ensure an `icons` directory exists alongside this script and return its path."""
    icons_path = os.path.join(base_dir, "icons")
    os.makedirs(icons_path, exist_ok=True)
    return icons_path


def center_window(window: tk.Tk, width: int, height: int) -> None:
    """Center the given window on the current screen."""
    window.update_idletasks()
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    x = int((screen_w / 2) - (width / 2))
    y = int((screen_h / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")


def format_label_from_filename(filename: str) -> str:
    """Turn a filename like 'my_app-icon.png' into a label 'My App Icon'."""
    stem = os.path.splitext(filename)[0]
    normalized = stem.replace("_", " ").replace("-", " ")
    collapsed = " ".join(part for part in normalized.split() if part)
    return collapsed.title()


class RoundedTile(tk.Canvas):
    """A simple rounded rectangle container implemented with a Canvas.

    This acts like a flat, modern app tile. Child icon/label are drawn separately
    (as regular widgets) positioned on top using an inner frame.
    """

    def __init__(self, master, width: int, height: int, radius: int = 16,
                 bg_color: str = TILE_BG, border_color: str = TILE_BORDER,
                 border_width: int = 1, **kwargs):
        super().__init__(master, width=width, height=height, highlightthickness=0,
                         bd=0, bg=WINDOW_BG, **kwargs)
        self._width = width
        self._height = height
        self._radius = max(2, radius)
        self._bg_color = bg_color
        self._border_color = border_color
        self._border_width = border_width

        # Draw the rounded rectangle background
        self._draw_rounded_rect()

        # Create an inner frame to host content
        self.inner = tk.Frame(self, bg=bg_color)
        # Place it slightly inset to avoid clipping rounded corners
        self.create_window(width // 2, height // 2, window=self.inner)

    def _draw_rounded_rect(self):
        r = self._radius
        w = self._width
        h = self._height
        # Background shape
        self.create_round_rect(0, 0, w, h, r, fill=self._bg_color,
                               outline=self._border_color, width=self._border_width)

    # Helper to simulate rounded rectangle using polygons and arcs
    def create_round_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            (x1 + r, y1), (x2 - r, y1),
            (x2, y1), (x2, y1 + r),
            (x2, y2 - r), (x2, y2),
            (x2 - r, y2), (x1 + r, y2),
            (x1, y2), (x1, y2 - r),
            (x1, y1 + r), (x1, y1),
        ]
        # Use a smooth polygon; tkinter will curve the corners
        return self.create_polygon(points, smooth=True, **kwargs)


class AppIcon(ttk.Frame):
    """A composite widget: rounded tile with an icon and a label underneath.

    Clicking the icon area triggers a callback.
    """

    def __init__(self, master, app_name: str, icon_path: str | None,
                 on_open, **kwargs):
        super().__init__(master, **kwargs)
        self.app_name = app_name
        self.icon_image = None
        self._build_ui(icon_path)

        # Bind click on whole tile area
        self.bind("<Button-1>", lambda e: on_open(self.app_name))
        for child in self.winfo_children():
            child.bind("<Button-1>", lambda e: on_open(self.app_name))

    def _build_ui(self, icon_path: str | None):
        tile = RoundedTile(self, width=96, height=96, radius=TILE_CORNER_RADIUS,
                           bg_color=TILE_BG, border_color=TILE_BORDER)
        tile.grid(row=0, column=0, padx=4, pady=(0, 6))

        icon_holder = tk.Frame(tile.inner, bg=TILE_BG)
        icon_holder.pack(expand=True)

        icon_label = tk.Label(self, text=self.app_name, fg=TEXT_PRIMARY,
                              bg=WINDOW_BG, font=("Inter", 10))
        icon_label.grid(row=1, column=0)

        # Load icon image if available
        icon_widget = tk.Label(icon_holder, bg=TILE_BG)
        icon_widget.pack(padx=TILE_PAD, pady=TILE_PAD)

        if icon_path and os.path.exists(icon_path):
            try:
                # Use Tk's built-in PhotoImage for PNG. If the image is large,
                # downscale using integer subsample so the displayed size is near ICON_SIZE.
                base_img = tk.PhotoImage(file=icon_path)
                width, height = base_img.width(), base_img.height()
                scale_ratio = max(width, height) / float(ICON_SIZE)
                if scale_ratio > 1.0:
                    factor = max(1, int(math.ceil(scale_ratio)))
                    self.icon_image = base_img.subsample(factor, factor)
                else:
                    self.icon_image = base_img
                icon_widget.configure(image=self.icon_image)
            except Exception:
                # If loading fails, render a placeholder glyph
                icon_widget.configure(text="⬛", fg=TEXT_SECONDARY, font=("Inter", 28))
        else:
            # Placeholder when icon missing
            icon_widget.configure(text="⬛", fg=TEXT_SECONDARY, font=("Inter", 28))


class AOSApp:
    """Application controller for the AOS prototype."""

    def __init__(self, root: tk.Tk, icons_dir: str):
        self.root = root
        self.icons_dir = icons_dir
        self.apps = self._discover_apps()
        self._configure_theme()
        self._build_layout()

    def _discover_apps(self):
        """Return a list of (name, icon_path) for all PNGs in the icons folder.

        App labels are derived from filenames (e.g., finder.png -> Finder).
        If an icon is missing or fails to load, a placeholder will be shown.
        """
        results: list[tuple[str, str]] = []
        png_paths = sorted(pathlib.Path(self.icons_dir).glob("*.png"))
        for path in png_paths:
            label = format_label_from_filename(path.name)
            results.append((label, str(path)))
        return results

    def _configure_theme(self):
        """Set window, style, and base theme settings."""
        self.root.title(APP_TITLE)
        self.root.configure(bg=WINDOW_BG)
        self.root.resizable(False, False)

        # Attempt to center after size is known
        center_window(self.root, WINDOW_WIDTH, WINDOW_HEIGHT)

        style = ttk.Style(self.root)
        # Use clam theme as a base for better ttk looks
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background=WINDOW_BG)
        style.configure("TLabel", background=WINDOW_BG, foreground=TEXT_PRIMARY)

    def _build_layout(self):
        """Build the main home screen layout with a simple grid of app icons."""
        wrapper = ttk.Frame(self.root, padding=(16, 12, 16, 16))
        wrapper.pack(fill="both", expand=True)

        # Status bar placeholder
        status = ttk.Frame(wrapper)
        status.pack(fill="x", pady=(0, 8))
        time_label = tk.Label(status, text="09:41", bg=WINDOW_BG, fg=TEXT_PRIMARY,
                              font=("Inter", 12, "bold"))
        time_label.pack(side="left")

        # Apps grid
        grid_frame = ttk.Frame(wrapper)
        grid_frame.pack(expand=True)

        row = 0
        col = 0
        for app_name, icon_path in self.apps:
            icon_widget = AppIcon(grid_frame, app_name, icon_path, on_open=self.on_open_app)
            icon_widget.grid(row=row, column=col, padx=GRID_GAP_X, pady=GRID_GAP_Y)
            col += 1
            if col >= GRID_COLUMNS:
                col = 0
                row += 1

        # Simple bottom dock card for visual balance
        dock = tk.Canvas(wrapper, height=10, highlightthickness=0, bg=WINDOW_BG, bd=0)
        dock.pack(fill="x", side="bottom", pady=(8, 4))
        dock_width = WINDOW_WIDTH - 32
        dock.create_round_rect = lambda *a, **k: None  # placeholder to avoid attribute error
        # Draw a rounded bar as a home indicator
        w = dock_width
        bar_w = 120
        bar_h = 5
        x1 = (w - bar_w) // 2
        x2 = x1 + bar_w
        y1 = 2
        y2 = y1 + bar_h
        dock.create_rectangle(x1, y1, x2, y2, fill="#D1D5DB", outline="", width=0)

    def on_open_app(self, app_name: str):
        print(f"{app_name} opened")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    icons_dir = ensure_icons_dir(base_dir)

    # Inform the user if no icons are present yet
    if not any(pathlib.Path(icons_dir).glob("*.png")):
        print(f"[AOS] Tip: place app icons (PNG) in: {icons_dir}")

    root = tk.Tk()
    app = AOSApp(root, icons_dir)
    root.mainloop()


if __name__ == "__main__":
    main()
