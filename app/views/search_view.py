import tkinter as tk

import ttkbootstrap as tb

from app import theme


class SearchPage(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, bg=theme.BG)
        self.controller = controller
        self.keyword = None
        self.body = tk.Frame(self, bg=theme.BG)
        self.body.pack(fill="both", expand=True, padx=24, pady=24)

    def refresh(self, keyword=None, **_kwargs):
        self.keyword = keyword
        self.controller.topbar.keyword.set(keyword or "")
        self.controller.topbar.set_error()
        for child in self.body.winfo_children():
            child.destroy()

        if keyword is None:
            self._initial()
            return

        result = self.controller.search_service.search(keyword)
        if not result["ok"]:
            self._initial()
            message = (result.get("errors") or {}).get("keyword")
            self.controller.topbar.set_error(message or result.get("message", ""))
            return

        data = result["data"]
        if not data["items"]:
            self._empty(result.get("message") or f"Không tìm thấy trường phù hợp với “{keyword}”.")
            return
        self._results(data)

    def _message_card(self, title, description):
        card = tk.Frame(self.body, bg=theme.SURFACE, padx=24, pady=32)
        card.pack(fill="both", expand=True)
        content = tk.Frame(card, bg=theme.SURFACE)
        content.pack(expand=True)
        tk.Label(
            content, text="Hệ thống tra cứu tuyển sinh đại học quốc tế",
            bg=theme.BG, fg=theme.PRIMARY, padx=12, pady=5,
            font=theme.ui_font(self, theme.FONT_SMALL, "bold"),
        ).pack(pady=(0, 16))
        tk.Label(
            content, text="▣", bg=theme.PRIMARY, fg=theme.SURFACE,
            font=theme.ui_font(self, 25, "bold"), padx=16, pady=7,
        ).pack(pady=(0, 14))
        tk.Label(
            content, text=title, bg=theme.SURFACE, fg=theme.TEXT, wraplength=620,
            font=theme.ui_font(self, 27, "bold"),
        ).pack()
        tk.Label(
            content, text=description, bg=theme.SURFACE, fg=theme.MUTED,
            wraplength=540, justify="center", font=theme.ui_font(self),
        ).pack(pady=(8, 18))
        return content

    def _initial(self):
        content = self._message_card(
            "Hãy bắt đầu tìm kiếm trường…",
            "Nhập tên trường đại học, quốc gia hoặc ngành học vào thanh tìm kiếm "
            "để xem điều kiện đầu vào và so sánh trực quan.",
        )
        suggestions = tk.Frame(content, bg=theme.SURFACE)
        suggestions.pack()
        tk.Label(suggestions, text="Gợi ý nhanh", bg=theme.SURFACE, fg=theme.MUTED).pack(side="left")
        for item in self.controller.search_service.quick_suggestions():
            tb.Button(
                suggestions, text=item["label"], bootstyle="secondary outline",
                command=lambda term=item["keyword"]: self.controller.show_frame("search", keyword=term),
            ).pack(side="left", padx=(6, 0))

    def _empty(self, message):
        content = self._message_card("Không tìm thấy trường", message)
        tb.Button(
            content, text="Xóa bộ lọc / Thử lại", bootstyle="primary",
            command=self.controller.topbar.clear,
        ).pack()

    def _results(self, data):
        tk.Label(
            self.body, bg=theme.BG, fg=theme.TEXT,
            text=f"Tìm thấy {data['count']} trường phù hợp với “{data['keyword']}”.",
            font=theme.ui_font(self, theme.FONT_TITLE, "bold"),
        ).pack(anchor="w", pady=(0, 12))
        results = tb.ScrolledFrame(self.body, auto_hide=True)
        results.pack(fill="both", expand=True)
        for school in data["items"]:
            self._school_card(results, school)

    def _school_card(self, parent, school):
        uni_id = school["uni_id"]
        card = tk.Frame(parent, bg=theme.SURFACE, padx=18, pady=13)
        card.pack(fill="x", pady=(0, 10), padx=(0, 10))
        tk.Label(
            card, text=school["name"], bg=theme.SURFACE, fg=theme.TEXT,
            font=theme.ui_font(self, theme.FONT_TITLE, "bold"),
        ).pack(anchor="w")
        metadata = [
            school.get("location") or school.get("country"),
            school.get("type"),
            f"QS World #{school['qs_rank']}" if school.get("qs_rank") else None,
        ]
        tk.Label(
            card, text="  ·  ".join(filter(None, metadata)), bg=theme.SURFACE, fg=theme.MUTED,
        ).pack(anchor="w", pady=(4, 8))
        actions = tk.Frame(card, bg=theme.SURFACE)
        actions.pack(anchor="w")
        tb.Button(
            actions, text="Xem chi tiết", bootstyle="primary",
            command=lambda: self.controller.show_frame(
                "detail", university_id=uni_id, return_keyword=self.keyword,
            ),
        ).pack(side="left", padx=(0, 8))
        self.controller.compare_button(actions, uni_id).pack(side="left")
