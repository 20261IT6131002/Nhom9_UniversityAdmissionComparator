import tkinter as tk
from tkinter import ttk
import ttkbootstrap as tb
from importlib import import_module
from app.views.components.topbar import TopBar
from app.services import search_service
from app.services import detail_service
from app.services import compare_service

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

        self.topbar = TopBar(self, self)
        self.topbar.pack(side="top", fill="x")
        
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.pack(fill="both", expand=True)
        self.search_service = search_service
        self.detail_service = detail_service
        self.compare_service = compare_service

        self.pack(fill="both", expand=True)

        master.title("UniCompare")
        width = min(1280, master.winfo_screenwidth() - 80)
        height = min(800, master.winfo_screenheight() - 120)
        x = (master.winfo_screenwidth() - width) // 2
        y = max((master.winfo_screenheight() - height) // 2 - 20, 0)
        master.geometry(f"{width}x{height}+{x}+{y}")
        master.minsize(min(1000, width), min(640, height))
        
        self.after_idle(self.show_page, "auth")

        # self.show_page("auth")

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
        if name in {"search", "detail", "compare", "chatbot"}:
            user = session.current_user or {}
            self.topbar.refresh(name, user.get("username", ""))

            if not self.topbar.winfo_manager():
                self.topbar.pack(side="top", fill="x", before=self.container)
        else:
            self.topbar.pack_forget()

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

    def logout(self):
        session.logout()
        self.show_page("auth")

        self.notify({
            "toast": "info",
            "message": messages.LOGOUT_SUCCESS
        })

    def compare_button(self, parent, uni_id):
        button = tb.Button(parent, bootstyle="secondary outline")

        def refresh_button():
            selected = self.compare_service.is_selected(uni_id)
            button.configure(
                text="✓ Đã thêm vào so sánh" if selected else "Thêm vào so sánh",
                bootstyle="success outline" if selected else "secondary outline",
            )

        def add_to_compare():
            result = self.compare_service.add(uni_id)
            self.notify(result)
            self.update_compare_badge()
            refresh_button()

        button.configure(command=add_to_compare)
        refresh_button()
        return button

    def update_compare_badge(self):
        self.compare_count = self.compare_service.count()
        if hasattr(self, "topbar"):
            button = self.topbar.tabs.get("compare")
            if button:
                button.configure(
                    text=f"So sánh trường ({self.compare_service.badge_text()})"
                )
        return self.compare_count