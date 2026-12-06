import tkinter as tk
from tkinter import messagebox, ttk

from app import theme


class FormInput(tk.Frame):
    def __init__(self, master, label, *, show="", background=theme.SURFACE):
        super().__init__(master, bg=background)
        self.columnconfigure(0, weight=1)

        tk.Label(
            self, text=label, bg=background, fg=theme.TEXT, font=theme.ui_font(self, weight="bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, theme.SPACE_XS))

        self.input_row = tk.Frame(
            self,
            bg=theme.SURFACE,
            highlightthickness=1,
            highlightbackground=theme.BORDER,
            highlightcolor=theme.BORDER,
        )
        self.input_row.grid(row=1, column=0, sticky="ew")
        self.input_row.columnconfigure(0, weight=1)

        self.value = tk.StringVar(master=self)
        self.entry = tk.Entry(
            self.input_row,
            textvariable=self.value,
            show=show,
            font=theme.ui_font(self),
            bg=theme.SURFACE,
            fg=theme.TEXT,
            insertbackground=theme.TEXT,
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
        )
        self.entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=theme.SPACE_SM,
            pady=theme.INPUT_PADDING_Y,
        )

        self.error_label = tk.Label(
            self,
            bg=background,
            fg=theme.DANGER,
            font=theme.ui_font(self, theme.FONT_SMALL),
            justify="left",
            anchor="w",
        )
        self.error_label.grid(
            row=2, column=0, sticky="ew", pady=(theme.SPACE_XS, 0)
        )
        self.error_label.grid_remove()
        self.bind("<Configure>", self._resize_error)

    def _resize_error(self, event):
        self.error_label.configure(wraplength=max(1, event.width))

    def get(self):
        return self.value.get()

    def set(self, value):
        self.value.set(value)

    def set_error(self, message=""):
        color = theme.DANGER if message else theme.BORDER
        self.input_row.configure(highlightbackground=color, highlightcolor=color)
        self.error_label.configure(text=message)

        if message:
            self.error_label.grid()
        else:
            self.error_label.grid_remove()


class PasswordInput(FormInput):
    def __init__(self, master, label="Mật khẩu", **kwargs):
        super().__init__(master, label, show="*", **kwargs)
        self.toggle_button = ttk.Button(
            self.input_row,
            text="Hiện",
            command=self._toggle_visibility,
        )
        self.toggle_button.grid(
            row=0, column=1, padx=(0, theme.SPACE_XS)
        )

    def _toggle_visibility(self):
        masked = bool(self.entry.cget("show"))
        self.entry.configure(show="" if masked else "*")
        self.toggle_button.configure(text="Ẩn" if masked else "Hiện")
        