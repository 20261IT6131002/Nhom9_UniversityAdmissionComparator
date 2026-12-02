
import tkinter as tk
from tkinter import ttk
from importlib import import_module

from app import session, messages


class AppShell(ttk.Frame):
    PAGE_CLASSES = {
        "auth": ("app.views.auth_view", "AuthPage"),
        "search": ("app.views.search_view", "SearchPage"),
        "detail": ("app.views.detail_view", "DetailPage"),
        "compare": ("app.views.compare_view", "ComparePage"),
        "chatbot": ("app.views.chatbot_view", "ChatbotPage"),
        "admin": ("app.views.admin_view", "AdminPage"),
    }

    def __init__(self, master):
        super().__init__(master)

        self.pages = {}
        self.current_page = None
        self.compare_count = 0

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.pack(fill="both", expand=True)

        master.title("UniCompare")
        master.minsize(900, 600)

        self.show_page("auth")

    def _load_page(self, name):
        module_name, class_name = self.PAGE_CLASSES[name]

        try:
            module = import_module(module_name)
            page_class = getattr(module, class_name)
            page = page_class(self.container, self)

        except (ModuleNotFoundError, AttributeError):
            page = ttk.Frame(self.container)
            ttk.Label(
                page,
                text="Đang phát triển",
                font=("Arial", 18)
            ).pack(expand=True)

        page.grid(row=0, column=0, sticky="nsew")

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.pages[name] = page

        return page

    def show_page(self, name, **kwargs):
        if name not in self.PAGE_CLASSES:
            raise ValueError(f"Trang không hợp lệ: {name}")

        page = self.pages.get(name)

        if page is None:
            page = self._load_page(name)

        page.tkraise()
        self.current_page = name

        if hasattr(page, "refresh"):
            page.refresh(**kwargs)

    def notify(self, result):
        if not isinstance(result, dict):
            return

        message = result.get("message")

        if not message:
            return

        toast_type = result.get("toast", "info")

        colors = {
            "success": "#D1FAE5",
            "info": "#DBEAFE",
            "warning": "#FEF3C7",
            "error": "#FEE2E2",
        }

        toast = tk.Label(
            self,
            text=message,
            bg=colors.get(toast_type, "#DBEAFE"),
            fg="#222222",
            padx=16,
            pady=10,
            font=("Arial", 10)
        )

        toast.place(relx=0.98, rely=0.02, anchor="ne")
        self.after(3000, toast.destroy)

    def update_compare_badge(self):
        return self.compare_count

    def logout(self):
        session.logout()
        self.show_page("auth")

        self.notify({
            "toast": "success",
            "message": messages.LOGOUT_SUCCESS
        })
