# import ttkbootstrap as tb

# from importlib import import_module
# from tkinter import messagebox
# from app import theme
# from app.views import preview_data
# from app.views.auth_view import AuthPage
# from app.views.components.topbar import TopBar
# from app.views.detail_view import DetailPage
# from app.views.home_page import HomePage
# from app.views.search_view import SearchPage


# def optional_service(name):
#     path = f"app.services.{name}"
#     try:
#         return import_module(path)
#     except ModuleNotFoundError as error:
#         if error.name not in {"app.services", path}:
#             raise
#         return None


# class AppShell(tb.Window):
#     def __init__(self, *, preview=False):
#         super().__init__(
#             title="UniCompare",
#             themename="flatly",
#             size=(1200, 800),
#             minsize=(1100, 700),
#         )
#         theme.configure_styles(self)
#         self.preview = preview
#         self.username = "Bản xem trước" if preview else ""
#         self._preview_selection = set()
#         if preview:
#             self.search_service = self.detail_service = preview_data
#             self.auth_service = self.compare_service = None
#         else:
#             # Fallback sang dữ liệu mẫu khi chưa có service thật
#             self.search_service = optional_service("search_service") or preview_data
#             self.detail_service = optional_service("detail_service") or preview_data
#             self.auth_service = optional_service("auth_service")
#             self.compare_service = optional_service("compare_service")

#         self.topbar = TopBar(self, self)
#         self.container = tb.Frame(self)
#         self.container.pack(fill="both", expand=True)
#         self.container.columnconfigure(0, weight=1)
#         self.container.rowconfigure(0, weight=1)

#         self._frames = {}
#         self._current_frame_name = None
#         self._current_kwargs = {}
#         self._nav_stack = []
#         for name, view in (
#             ("home", HomePage),
#             ("auth", AuthPage),
#             ("detail", DetailPage),
#             ("search", SearchPage),
#         ):
#             frame = view(self.container, self)
#             frame.grid(row=0, column=0, sticky="nsew")
#             self._frames[name] = frame

#         # self.show_frame("search" if preview else "auth")
#         # Gọi sau khi mainloop chạy để messagebox (nếu có) không lỗi "grab"
#         self.after_idle(self.show_frame, "search")

#     def show_frame(self, name, is_back=False, **kwargs):
#         frame = self._frames.get(name)
#         if frame is None:
#             labels = {"compare": "So sánh trường", "chatbot": "Gợi ý Chatbot"}
#             if name in labels:
#                 messagebox.showinfo(
#                     "UniCompare", f"Màn {labels[name]} chưa được tích hợp.", parent=self
#                 )
#             return
#         needs_search = name == "search" and self.search_service is None
#         needs_detail = name == "detail" and self.detail_service is None
#         if needs_search or needs_detail:
#             messagebox.showinfo(
#                 "UniCompare", "Chưa có dịch vụ dữ liệu cho màn này.", parent=self
#             )
#             return
#         if (
#             not is_back
#             and self._current_frame_name
#             and self._current_frame_name != name
#         ):
#             self._nav_stack.append((self._current_frame_name, self._current_kwargs))

#         refresh = getattr(frame, "refresh", None)
#         if callable(refresh):
#             refresh(**kwargs)
#         self._current_frame_name = name
#         self._current_kwargs = kwargs
#         self.topbar.refresh(name, self.username)
#         if name == "auth":
#             self.topbar.pack_forget()
#         elif not self.topbar.winfo_manager():
#             self.topbar.pack(side="top", fill="x", before=self.container)
#         frame.tkraise()

#     show_page = show_frame

#     def go_back(self, fallback="home"):
#         name, kwargs = self._nav_stack.pop() if self._nav_stack else (fallback, {})
#         self.show_frame(name, is_back=True, **kwargs)

#     def open_user_search(self, user):
#         if isinstance(user, dict):
#             self.username = user.get("username") or user.get("email") or "Người dùng"
#         self._nav_stack.clear()
#         self.show_frame("search")

#     def logout(self):
#         if self.auth_service:
#             result = self.auth_service.logout()
#             self.notify(result)
#             if not result.get("ok"):
#                 return
#         self.username = ""
#         self._preview_selection.clear()
#         self._nav_stack.clear()
#         self.topbar.keyword.set("")
#         self._frames["auth"].show_form("login")
#         self.show_frame("auth", is_back=True)

#     def notify(self, result):
#         message = result.get("message")
#         if not message:
#             return
#         kind = result.get("toast", "error")
#         dialog = {"error": messagebox.showerror, "warning": messagebox.showwarning}.get(
#             kind,
#             messagebox.showinfo,
#         )
#         dialog("UniCompare", message, parent=self)

#     def compare_badge(self):
#         if self.compare_service:
#             return self.compare_service.badge_text()
#         return f"{len(self._preview_selection)}/3"

#     def update_compare_badge(self):
#         self.topbar.update_compare_badge()

#     def compare_button(self, parent, university_id):
#         def selected():
#             if self.compare_service:
#                 return self.compare_service.is_selected(university_id)
#             return university_id in self._preview_selection

#         def update_button():
#             active = selected()
#             button.configure(
#                 text="✓ Đã thêm vào so sánh" if active else "+ Thêm vào so sánh",
#                 bootstyle="success outline" if active else "primary outline",
#             )
#             button.state(
#                 ["disabled"]
#                 if active or not (self.compare_service or self.preview)
#                 else ["!disabled"]
#             )

#         def add():
#             if self.compare_service:
#                 self.notify(self.compare_service.add(university_id))
#             elif len(self._preview_selection) < 3:
#                 self._preview_selection.add(university_id)
#             else:
#                 messagebox.showwarning(
#                     "UniCompare", "Bạn chỉ có thể chọn tối đa 3 trường.", parent=self
#                 )
#             update_button()
#             self.update_compare_badge()

#         button = tb.Button(parent, command=add)
#         update_button()
#         return button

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
        master.minsize(900, 600)
        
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

    def update_compare_badge(self):
        return self.compare_count

    def logout(self):
        session.logout()
        self.show_page("auth")

        self.notify({
            "toast": "success",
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