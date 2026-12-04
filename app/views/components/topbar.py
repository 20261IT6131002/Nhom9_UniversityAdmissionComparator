"""Thanh điều hướng dùng chung cho các màn người dùng."""

import tkinter as tk

import ttkbootstrap as tb

from app import theme


class TopBar(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, bg=theme.SURFACE, padx=24, pady=10)
        self.controller = controller
        self.keyword = tk.StringVar(master=self)

        main = tk.Frame(self, bg=theme.SURFACE)
        main.pack(fill="x")
        main.columnconfigure(1, weight=1)
        tk.Label(
            main, text="▣  UniCompare", bg=theme.SURFACE, fg=theme.PRIMARY,
            font=theme.ui_font(self, 19, "bold"),
        ).grid(row=0, column=0, padx=(0, 24))

        self.entry = tb.Entry(main, textvariable=self.keyword)
        self.entry.grid(row=0, column=1, sticky="ew")
        self.entry.bind("<Return>", lambda _event: self.submit())
        tb.Button(main, text="×", bootstyle="secondary link", command=self.clear).grid(row=0, column=2)
        tb.Button(main, text="Tìm kiếm", bootstyle="primary", command=self.submit).grid(
            row=0, column=3, padx=(0, 20),
        )
        self.user_label = tk.Label(main, bg=theme.SURFACE, fg=theme.TEXT)
        self.user_label.grid(row=0, column=4, padx=(0, 8))
        tb.Button(
            main, text="Đăng xuất", bootstyle="secondary link", command=controller.logout,
        ).grid(row=0, column=5)

        self.error = tk.Label(main, bg=theme.SURFACE, fg=theme.DANGER, justify="left")
        self.error.grid(row=1, column=1, columnspan=3, sticky="w")
        self.error.grid_remove()

        nav = tk.Frame(self, bg=theme.SURFACE)
        nav.pack(pady=(10, 0))
        self.tabs = {}
        for route, title in (("search", "Tìm kiếm trường"), ("compare", "So sánh trường"),
                             ("chatbot", "Gợi ý Chatbot")):
            button = tb.Button(
                nav, text=title, bootstyle="secondary link",
                command=lambda name=route: controller.show_page(name),
            )
            button.pack(side="left", padx=5)
            self.tabs[route] = button

    def submit(self):
        self.controller.show_page("search", keyword=self.keyword.get().strip())

    def clear(self):
        self.keyword.set("")
        self.controller.show_page("search", keyword=None)

    def set_error(self, message=""):
        self.error.configure(text=message)
        if message:
            self.error.grid()
        else:
            self.error.grid_remove()

    def refresh(self, page, username):
        active = "search" if page == "detail" else page
        for name, button in self.tabs.items():
            button.configure(bootstyle="primary outline" if name == active else "secondary link")
        self.user_label.configure(text=username)
        self.controller.update_compare_badge()

    # def update_compare_badge(self):
        # self.tabs["compare"].configure(text=f"So sánh trường  {self.controller.compare_badge()}")
