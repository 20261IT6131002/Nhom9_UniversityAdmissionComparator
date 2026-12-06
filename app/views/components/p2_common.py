"""Shared UI primitives and style tokens owned by P2.

Kept self-contained so P2 views work cleanly before P1 merges theme.py
and components/common.py, and can swap imports later without conflicts.
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk


BG = "#F5F7FB"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F8FAFC"
MUTED_BG = "#F1F5F9"
TEXT = "#172033"
MUTED = "#64748B"
BORDER = "#D8E0EA"

PRIMARY = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
PRIMARY_SOFT = "#EFF6FF"
INDIGO = "#4F46E5"

SUCCESS = "#16A34A"
SUCCESS_BG = "#DCFCE7"
SUCCESS_BORDER = "#86EFAC"
SUCCESS_TEXT = "#15803D"

INFO_BG = "#EFF6FF"
INFO_BORDER = "#BFDBFE"
INFO_TEXT = "#1E40AF"

WARNING_BG = "#FEFCE8"
WARNING_BORDER = "#FDE68A"
WARNING_TEXT = "#92400E"

DANGER = "#DC2626"
DANGER_HOVER = "#B91C1C"
DANGER_BG = "#FEF2F2"
DANGER_BORDER = "#FECACA"

FONT_SMALL = 13
FONT_BODY = 14
FONT_SUBTITLE = 16
FONT_TITLE = 20

SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 12
SPACE_LG = 16
SPACE_XL = 24


def ui_font(widget, size=FONT_BODY, weight="normal"):
    """Return a pixel-sized Tkinter font tuple using crisp system UI font."""
    families = set(tkfont.families(root=widget))
    if "Segoe UI" in families:
        family = "Segoe UI"
    elif "Arial" in families:
        family = "Arial"
    else:
        family = tkfont.nametofont("TkDefaultFont", root=widget).actual("family")
    return (family, -size, weight)


def create_card(parent, padx=SPACE_LG, pady=SPACE_LG, bg=SURFACE):
    """Create a bordered card frame."""
    return tk.Frame(
        parent,
        bg=bg,
        highlightbackground=BORDER,
        highlightcolor=BORDER,
        highlightthickness=1,
        padx=padx,
        pady=pady,
    )


def create_button(
    parent,
    text,
    command,
    *,
    variant="primary",
    font_size=FONT_BODY,
    padx=SPACE_MD,
    pady=SPACE_SM,
):
    """Create a flat styled button supporting primary, secondary, and danger variants."""
    palettes = {
        "primary": (PRIMARY, PRIMARY_HOVER, SURFACE),
        "secondary": (SURFACE, BG, TEXT),
        "danger": (DANGER, DANGER_HOVER, SURFACE),
        "ghost": (SURFACE, BG, MUTED),
    }
    bg, active_bg, fg = palettes.get(variant, palettes["primary"])
    border_width = 1 if variant == "secondary" else 0
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground=fg,
        disabledforeground=MUTED,
        font=ui_font(parent, font_size, "bold" if variant != "ghost" else "normal"),
        relief="solid" if border_width else "flat",
        bd=border_width,
        highlightthickness=0,
        padx=padx,
        pady=pady,
        cursor="hand2",
    )


class ScrollableFrame(tk.Frame):
    """Vertically scrollable container with safe mouse-wheel binding."""

    def __init__(self, master, bg=BG, **kwargs):
        super().__init__(master, bg=bg, **kwargs)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        self.inner = tk.Frame(self.canvas, bg=bg)
        self._window_id = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw"
        )

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)
        self.inner.bind("<Enter>", self._bind_wheel)
        self.inner.bind("<Leave>", self._unbind_wheel)

    def _on_inner_configure(self, _event=None):
        if self.canvas.winfo_exists():
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        if self.canvas.winfo_exists():
            self.canvas.itemconfigure(self._window_id, width=event.width)

    def _bind_wheel(self, _event=None):
        if self.winfo_exists():
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_wheel(self, _event=None):
        if self.winfo_exists():
            self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        if not self.canvas.winfo_exists():
            return
        bbox = self.canvas.bbox("all")
        if not bbox or (bbox[3] - bbox[1]) <= self.canvas.winfo_height():
            return
        step = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(step, "units")

    def scroll_to_bottom(self):
        """Scroll the viewport to the latest item at the bottom."""
        if not self.canvas.winfo_exists():
            return
        self.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(1.0)


class _BaseField(tk.Frame):
    """Base labeled input with red highlight and wrapped inline error message."""

    def __init__(self, master, label, bg=SURFACE):
        super().__init__(master, bg=bg)
        self.bg = bg
        self.columnconfigure(0, weight=1)

        tk.Label(
            self,
            text=label,
            bg=bg,
            fg=TEXT,
            font=ui_font(self, FONT_SMALL, "bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, SPACE_XS))

        self.box = tk.Frame(
            self,
            bg=SURFACE_ALT,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=PRIMARY,
        )
        self.box.grid(row=1, column=0, sticky="ew")
        self.box.columnconfigure(0, weight=1)

        self.error_label = tk.Label(
            self,
            bg=bg,
            fg=DANGER,
            font=ui_font(self, FONT_SMALL),
            justify="left",
            anchor="w",
        )
        self.error_label.grid(row=2, column=0, sticky="ew", pady=(SPACE_XS, 0))
        self.error_label.grid_remove()
        self.bind("<Configure>", self._resize_error)

    def _resize_error(self, event):
        self.error_label.configure(wraplength=max(80, event.width))

    def set_error(self, message=""):
        """Display or clear the inline validation error."""
        text = str(message or "").strip()
        color = DANGER if text else BORDER
        self.box.configure(highlightbackground=color, highlightcolor=DANGER if text else PRIMARY)
        self.error_label.configure(text=text)
        if text:
            self.error_label.grid()
        else:
            self.error_label.grid_remove()


class FormField(_BaseField):
    """Single-line entry field with placeholder text and inline error support."""

    def __init__(self, master, label, placeholder="", bg=SURFACE):
        super().__init__(master, label, bg=bg)
        self._placeholder = placeholder
        self._showing_placeholder = False

        self.entry = tk.Entry(
            self.box,
            font=ui_font(self, FONT_BODY),
            bg=SURFACE_ALT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=SPACE_SM, pady=SPACE_SM)
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self._apply_placeholder()

    def _apply_placeholder(self):
        if self._placeholder and not self.entry.get():
            self._showing_placeholder = True
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self._placeholder)
            self.entry.configure(fg=MUTED)

    def _on_focus_in(self, _event=None):
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=TEXT)

    def _on_focus_out(self, _event=None):
        self._apply_placeholder()

    def get_value(self):
        """Return trimmed text, or empty string when placeholder is active."""
        if self._showing_placeholder:
            return ""
        return self.entry.get().strip()

    def set_value(self, value):
        """Set text value or restore placeholder when empty."""
        self._showing_placeholder = False
        self.entry.delete(0, tk.END)
        text = "" if value is None else str(value)
        if text:
            self.entry.insert(0, text)
            self.entry.configure(fg=TEXT)
        else:
            self._apply_placeholder()


class SelectField(_BaseField):
    """Readonly dropdown field with inline error support."""

    def __init__(self, master, label, values=(), bg=SURFACE):
        super().__init__(master, label, bg=bg)
        self.var = tk.StringVar(master=self)
        self.combo = ttk.Combobox(
            self.box,
            textvariable=self.var,
            values=list(values),
            state="readonly",
            font=ui_font(self, FONT_BODY),
        )
        self.combo.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        if values:
            self.combo.current(0)

    def set_values(self, values, *, keep_current=True):
        """Update dropdown options while preserving current selection when valid."""
        items = list(values or ())
        current = self.var.get()
        self.combo.configure(values=items)
        if not items:
            self.var.set("")
        elif keep_current and current in items:
            self.var.set(current)
        else:
            self.combo.current(0)

    def get_value(self):
        """Return the currently selected option."""
        return self.var.get().strip()

    def set_value(self, value):
        """Select a specific option if present."""
        if value in self.combo.cget("values"):
            self.var.set(value)


class MultilineField(_BaseField):
    """Multi-line text input with placeholder and inline validation error."""

    def __init__(self, master, label, placeholder="", height=4, bg=SURFACE):
        super().__init__(master, label, bg=bg)
        self._placeholder = placeholder
        self._showing_placeholder = False

        self.text = tk.Text(
            self.box,
            height=height,
            font=ui_font(self, FONT_BODY),
            bg=SURFACE_ALT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            bd=0,
            highlightthickness=0,
            wrap="word",
            padx=SPACE_SM,
            pady=SPACE_SM,
        )
        self.text.grid(row=0, column=0, sticky="ew")
        self.text.bind("<FocusIn>", self._on_focus_in)
        self.text.bind("<FocusOut>", self._on_focus_out)
        self._apply_placeholder()

    def _apply_placeholder(self):
        if self._placeholder and not self.text.get("1.0", "end-1c").strip():
            self._showing_placeholder = True
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", self._placeholder)
            self.text.configure(fg=MUTED)

    def _on_focus_in(self, _event=None):
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.text.delete("1.0", tk.END)
            self.text.configure(fg=TEXT)

    def _on_focus_out(self, _event=None):
        self._apply_placeholder()

    def get_value(self):
        """Return trimmed multi-line text, or empty string when placeholder is active."""
        if self._showing_placeholder:
            return ""
        return self.text.get("1.0", "end-1c").strip()

    def set_value(self, value):
        """Set text content or restore placeholder when empty."""
        self._showing_placeholder = False
        self.text.delete("1.0", tk.END)
        content = "" if value is None else str(value)
        if content:
            self.text.insert("1.0", content)
            self.text.configure(fg=TEXT)
        else:
            self._apply_placeholder()


class TagBadge(tk.Frame):
    """Compact pill badge for highlighted cells (★), muted labels, or statuses."""

    def __init__(self, master, text, *, variant="muted", font_size=FONT_SMALL):
        palettes = {
            "success": (SUCCESS_BG, SUCCESS_BORDER, SUCCESS_TEXT, "bold"),
            "muted": (MUTED_BG, BORDER, MUTED, "normal"),
            "info": (INFO_BG, INFO_BORDER, INFO_TEXT, "bold"),
            "warning": (WARNING_BG, WARNING_BORDER, WARNING_TEXT, "bold"),
        }
        bg, border, fg, weight = palettes.get(variant, palettes["muted"])
        super().__init__(
            master,
            bg=bg,
            highlightbackground=border,
            highlightcolor=border,
            highlightthickness=1,
            padx=SPACE_SM,
            pady=3,
        )
        tk.Label(
            self,
            text=text,
            bg=bg,
            fg=fg,
            font=ui_font(self, font_size, weight),
            justify="left",
            anchor="w",
        ).pack()


class EmptyState(tk.Frame):
    """Centered empty/warning state card with optional action button."""

    def __init__(
        self,
        master,
        title,
        message,
        *,
        icon="⚠",
        icon_bg=WARNING_BG,
        icon_fg=WARNING_TEXT,
        action_text=None,
        action_command=None,
    ):
        super().__init__(
            master,
            bg=SURFACE,
            highlightbackground=BORDER,
            highlightcolor=BORDER,
            highlightthickness=1,
            padx=SPACE_XL,
            pady=SPACE_XL * 2,
        )

        inner = tk.Frame(self, bg=SURFACE)
        inner.pack(expand=True)

        tk.Label(
            inner,
            text=icon,
            bg=icon_bg,
            fg=icon_fg,
            font=ui_font(inner, 22, "bold"),
            padx=14,
            pady=6,
        ).pack(pady=(0, SPACE_MD))

        tk.Label(
            inner,
            text=title,
            bg=SURFACE,
            fg=TEXT,
            font=ui_font(inner, FONT_TITLE, "bold"),
            justify="center",
        ).pack(pady=(0, SPACE_SM))

        tk.Label(
            inner,
            text=message,
            bg=SURFACE,
            fg=MUTED,
            font=ui_font(inner, FONT_BODY),
            justify="center",
            wraplength=500,
        ).pack(pady=(0, SPACE_LG if action_text else 0))

        if action_text and callable(action_command):
            create_button(
                inner,
                action_text,
                action_command,
                variant="primary",
                padx=SPACE_LG,
                pady=SPACE_SM,
            ).pack()

