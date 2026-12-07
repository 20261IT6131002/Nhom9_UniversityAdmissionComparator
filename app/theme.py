from tkinter import font as tkfont
from tkinter import ttk


BG = "#F5F7FB"
SURFACE = "#FFFFFF"
TEXT = "#172033"
MUTED = "#64748B"
BORDER = "#D8E0EA"

PRIMARY = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
DANGER = "#B91C1C"
DANGER_HOVER = "#991B1B"

SUCCESS_BG = "#DCFCE7"
SUCCESS_TEXT = "#166534"

# Mỗi cặp gồm màu nền và màu chữ.
TOAST_COLORS = {
    "success": (SUCCESS_BG, SUCCESS_TEXT),
    "info": ("#DBEAFE", "#1E40AF"),
    "warning": ("#FEF3C7", "#92400E"),
    "error": ("#FEE2E2", DANGER),
}

FONT_SMALL = 12
FONT_BODY = 14
FONT_TITLE = 18

SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 12
SPACE_LG = 16
SPACE_XL = 24

INPUT_PADDING_Y = 8
BUTTON_PADDING = (SPACE_MD, SPACE_SM)
TOAST_MARGIN = SPACE_LG
TOAST_WRAP = 320
TOAST_DURATION_MS = 3000
EMPTY_STATE_WRAP = 420


def ui_font(widget, size=FONT_BODY, weight="normal"):
    family = tkfont.nametofont("TkDefaultFont", root=widget).actual("family")
    return family, -size, weight


def configure_styles(root):
    """Gọi một lần sau khi tạo Tk(), trước khi dựng các page."""
    style = ttk.Style(root)
    # style.theme_use("clam")

    style.configure(
        "UniCompare.TButton",
        background=SURFACE,
        foreground=TEXT,
        bordercolor=BORDER,
        font=ui_font(root, weight="bold"),
        padding=BUTTON_PADDING,
    )
    style.map(
        "UniCompare.TButton",
        background=[("active", BG)],
        foreground=[("disabled", MUTED)],
    )

    for name, background, active_background in (
        ("Primary", PRIMARY, PRIMARY_HOVER),
        ("Danger", DANGER, DANGER_HOVER),
    ):
        style_name = f"{name}.UniCompare.TButton"
        style.configure(
            style_name,
            background=background,
            foreground=SURFACE,
            bordercolor=background,
        )
        style.map(
            style_name,
            background=[("disabled", BORDER), ("active", active_background)],
            foreground=[("disabled", MUTED)],
        )