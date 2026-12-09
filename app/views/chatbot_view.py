"""Chatbot advisor view owned by P2 (FE-B)."""

import tkinter as tk
from tkinter import ttk

from app.services import chatbot_service
from app.views.components import p2_common as ui


DEFAULT_CHAT_PLACEHOLDER = (
    "Nhập GPA, IELTS, ngành học, ngân sách hoặc tên trường muốn hỏi..."
)


class ChatbotPage(ttk.Frame):
    """Rule-based admission advisor screen with quick profile form and chat."""

    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.context = {}
        self._has_messages = False
        self._sample_buttons = []
        self._bubbles = []
        self._chat_placeholder_active = False

        self.root_frame = tk.Frame(self, bg=ui.BG)
        self.root_frame.pack(fill="both", expand=True)
        self.root_frame.columnconfigure(0, weight=0, minsize=380)
        self.root_frame.columnconfigure(1, weight=1)
        self.root_frame.rowconfigure(0, weight=1)

        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        left_scroll = ui.ScrollableFrame(self.root_frame, bg=ui.BG)
        left_scroll.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(ui.SPACE_LG, ui.SPACE_MD),
            pady=ui.SPACE_LG,
        )
        container = left_scroll.inner

        self._build_profile_card(container)
        self._build_samples_card(container)

    def _build_profile_card(self, parent):
        card = ui.create_card(parent, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
        card.pack(fill="x", pady=(0, ui.SPACE_MD))

        header = tk.Frame(card, bg=ui.SURFACE)
        header.pack(fill="x", pady=(0, ui.SPACE_MD))

        badge = tk.Label(
            header,
            text="AI",
            bg=ui.PRIMARY,
            fg=ui.SURFACE,
            font=ui.ui_font(header, ui.FONT_SMALL, "bold"),
            width=3,
            pady=6,
        )
        badge.pack(side="left", padx=(0, ui.SPACE_SM))

        title_box = tk.Frame(header, bg=ui.SURFACE)
        title_box.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_box,
            text="Nhập nhanh hồ sơ",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(title_box, ui.FONT_SUBTITLE, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            title_box,
            text="Điền thông tin để AI gợi ý tức thì",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(title_box, ui.FONT_SMALL),
            anchor="w",
        ).pack(fill="x")

        score_row = tk.Frame(card, bg=ui.SURFACE)
        score_row.pack(fill="x", pady=(0, ui.SPACE_SM))
        score_row.columnconfigure(0, weight=1, uniform="profile_scores")
        score_row.columnconfigure(1, weight=1, uniform="profile_scores")

        self.gpa_field = ui.FormField(
            score_row, "GPA (0 - 4.0)", placeholder="VD: 3.6"
        )
        self.gpa_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))

        self.ielts_field = ui.FormField(
            score_row, "IELTS (0 - 9.0)", placeholder="VD: 7.0"
        )
        self.ielts_field.grid(row=0, column=1, sticky="nsew")

        self.major_field = ui.SelectField(
            card, "Ngành quan tâm", values=("Tất cả các ngành",)
        )
        self.major_field.pack(fill="x", pady=(0, ui.SPACE_SM))

        self.budget_field = ui.FormField(
            card, "Ngân sách tối đa (USD/năm)", placeholder="VD: 40000"
        )
        self.budget_field.pack(fill="x", pady=(0, ui.SPACE_MD))

        self.profile_fields = {
            "gpa": self.gpa_field,
            "ielts": self.ielts_field,
            "major": self.major_field,
            "budget": self.budget_field,
        }

        ui.create_button(
            card,
            "✦ Gợi ý trường phù hợp",
            self._submit_profile,
            variant="primary",
        ).pack(fill="x")

    def _build_samples_card(self, parent):
        card = ui.create_card(parent, padx=ui.SPACE_LG, pady=ui.SPACE_MD)
        card.pack(fill="x")

        tk.Label(
            card,
            text="GỢI Ý CÂU HỎI",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(card, ui.FONT_SMALL, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, ui.SPACE_SM))

        self.samples_container = tk.Frame(card, bg=ui.SURFACE)
        self.samples_container.pack(fill="x")

    def _build_right_panel(self):
        chat_card = ui.create_card(self.root_frame, padx=0, pady=0)
        chat_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(0, ui.SPACE_LG),
            pady=ui.SPACE_LG,
        )
        chat_card.columnconfigure(0, weight=1)
        chat_card.rowconfigure(2, weight=1)

        self._build_chat_header(chat_card)

        tk.Frame(chat_card, bg=ui.BORDER, height=1).grid(
            row=1, column=0, sticky="ew"
        )

        self.chat_scroll = ui.ScrollableFrame(chat_card, bg=ui.SURFACE)
        self.chat_scroll.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=ui.SPACE_MD,
            pady=ui.SPACE_SM,
        )
        self.chat_scroll.canvas.bind("<Configure>", self._on_chat_resize, add="+")

        tk.Frame(chat_card, bg=ui.BORDER, height=1).grid(
            row=3, column=0, sticky="ew"
        )

        self._build_chat_input(chat_card)

    def _build_chat_header(self, parent):
        header = tk.Frame(parent, bg=ui.SURFACE, padx=ui.SPACE_LG, pady=ui.SPACE_MD)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)

        tk.Label(
            header,
            text="🤖",
            bg=ui.PRIMARY,
            fg=ui.SURFACE,
            font=ui.ui_font(header, ui.FONT_SUBTITLE, "bold"),
            width=3,
            pady=4,
        ).grid(row=0, column=0, rowspan=2, padx=(0, ui.SPACE_SM))

        tk.Label(
            header,
            text="UniCompare AI Advisor",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(header, ui.FONT_SUBTITLE, "bold"),
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        tk.Label(
            header,
            text="● Sẵn sàng tư vấn tuyển sinh quốc tế",
            bg=ui.SURFACE,
            fg=ui.SUCCESS,
            font=ui.ui_font(header, ui.FONT_SMALL),
            anchor="w",
        ).grid(row=1, column=1, sticky="w")

        ui.create_button(
            header,
            "Làm mới hội thoại",
            self._reset_conversation,
            variant="ghost",
            font_size=ui.FONT_SMALL,
            padx=ui.SPACE_SM,
            pady=ui.SPACE_XS,
        ).grid(row=0, column=2, rowspan=2, sticky="e")

    def _build_chat_input(self, parent):
        bar = tk.Frame(parent, bg=ui.SURFACE, padx=ui.SPACE_LG, pady=ui.SPACE_MD)
        bar.grid(row=4, column=0, sticky="ew")
        bar.columnconfigure(0, weight=1)

        input_box = tk.Frame(
            bar,
            bg=ui.SURFACE_ALT,
            highlightthickness=1,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.PRIMARY,
        )
        input_box.grid(row=0, column=0, sticky="ew", padx=(0, ui.SPACE_SM))
        input_box.columnconfigure(0, weight=1)

        self.chat_entry = tk.Entry(
            input_box,
            font=ui.ui_font(input_box, ui.FONT_BODY),
            bg=ui.SURFACE_ALT,
            fg=ui.TEXT,
            insertbackground=ui.TEXT,
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        self.chat_entry.grid(
            row=0, column=0, sticky="ew", padx=ui.SPACE_MD, pady=ui.SPACE_SM
        )
        self.chat_entry.bind("<FocusIn>", self._on_chat_focus_in)
        self.chat_entry.bind("<FocusOut>", self._on_chat_focus_out)
        self.chat_entry.bind("<Return>", lambda _event: self._submit_message())
        self._apply_chat_placeholder()

        ui.create_button(
            bar,
            "Gửi ➤",
            self._submit_message,
            variant="primary",
            padx=ui.SPACE_LG,
            pady=ui.SPACE_SM,
        ).grid(row=0, column=1, sticky="e")

    def _apply_chat_placeholder(self):
        if not self.chat_entry.get():
            self._chat_placeholder_active = True
            self.chat_entry.delete(0, tk.END)
            self.chat_entry.insert(0, DEFAULT_CHAT_PLACEHOLDER)
            self.chat_entry.configure(fg=ui.MUTED)

    def _on_chat_focus_in(self, _event=None):
        if self._chat_placeholder_active:
            self._chat_placeholder_active = False
            self.chat_entry.delete(0, tk.END)
            self.chat_entry.configure(fg=ui.TEXT)

    def _on_chat_focus_out(self, _event=None):
        self._apply_chat_placeholder()

    def _read_chat_input(self):
        if self._chat_placeholder_active:
            return ""
        return self.chat_entry.get().strip()

    def _clear_chat_input(self):
        self._chat_placeholder_active = False
        self.chat_entry.delete(0, tk.END)
        if self.focus_get() != self.chat_entry:
            self._apply_chat_placeholder()

    def _on_chat_resize(self, event):
        wrap = max(220, int(event.width * 0.72))
        for label in self._bubbles:
            if label.winfo_exists():
                label.configure(wraplength=wrap)

    def refresh(self, university_id=None, **_kwargs):
        """Reload dropdown/sample data and handle optional school starter prompt."""
        self._load_majors()
        self._load_sample_questions()

        if not self._has_messages:
            self._reset_conversation()

        if university_id:
            starter = chatbot_service.starter_for_school(university_id)
            if starter:
                self._send_text(starter)

    def _load_majors(self):
        majors = chatbot_service.majors_for_dropdown() or ["Tất cả các ngành"]
        self.major_field.set_values(majors, keep_current=True)

    def _load_sample_questions(self):
        for child in self.samples_container.winfo_children():
            child.destroy()
        self._sample_buttons.clear()

        questions = chatbot_service.sample_questions() or []
        for idx, item in enumerate(questions):
            text = str(item.get("text") or "").strip()
            if not text:
                continue
            kind = item.get("kind", "happy")
            self._render_sample_card(text, kind, idx)

    def _render_sample_card(self, text, _kind, _index):
        card = tk.Frame(
            self.samples_container,
            bg=ui.SURFACE_ALT,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=ui.SPACE_MD,
            pady=ui.SPACE_SM,
            cursor="hand2",
        )
        card.pack(fill="x", pady=(0, ui.SPACE_SM))

        msg_label = tk.Label(
            card,
            text=f"💬  {text}",
            bg=ui.SURFACE_ALT,
            fg=ui.TEXT,
            font=ui.ui_font(card, ui.FONT_SMALL),
            anchor="w",
            justify="left",
            wraplength=310,
            cursor="hand2",
        )
        msg_label.pack(fill="x")

        for widget in (card, msg_label):
            widget.bind("<Button-1>", lambda _e, q=text: self._on_sample_click(q))

        self._sample_buttons.append(card)

    def _on_sample_click(self, question):
        self._send_text(question)

    def _reset_conversation(self):
        for child in self.chat_scroll.inner.winfo_children():
            child.destroy()
        self._bubbles.clear()
        self._has_messages = False

        greeting = chatbot_service.greeting() or {}
        self.context = dict(greeting.get("context") or {})
        welcome_text = greeting.get("text") or (
            "Xin chào! Tôi có thể giúp bạn tìm hiểu và lựa chọn trường đại học phù hợp."
        )
        self._append_bubble("bot", welcome_text)

    def _submit_message(self):
        message = self._read_chat_input()
        self._clear_chat_input()
        self._send_text(message)

    def _send_text(self, message):
        text = str(message or "").strip()
        if text:
            self._append_bubble("user", text)

        response = chatbot_service.reply(text, context=self.context) or {}
        self.context = dict(response.get("context") or self.context)
        reply_text = response.get("text") or "Xin lỗi, tôi chưa có câu trả lời phù hợp."
        self._append_bubble("bot", reply_text)

    def _submit_profile(self):
        for field in self.profile_fields.values():
            field.set_error("")

        profile = {
            "gpa": self.gpa_field.get_value(),
            "ielts": self.ielts_field.get_value(),
            "major": self.major_field.get_value(),
            "budget": self.budget_field.get_value(),
        }

        result = chatbot_service.recommend(profile) or {}
        errors = result.get("errors") or {}
        for key, field in self.profile_fields.items():
            if key in errors:
                field.set_error(errors[key])

        if not result.get("ok"):
            self._notify(result)
            return

        summary_parts = []
        if profile["gpa"]:
            summary_parts.append(f"GPA {profile['gpa']}")
        if profile["ielts"]:
            summary_parts.append(f"IELTS {profile['ielts']}")
        if profile["major"]:
            summary_parts.append(profile["major"])
        if profile["budget"]:
            summary_parts.append(f"ngân sách {profile['budget']} USD/năm")

        if summary_parts:
            self._append_bubble("user", "Gợi ý trường theo hồ sơ: " + ", ".join(summary_parts))

        data = result.get("data") or {}
        if isinstance(data, dict):
            self.context = dict(data.get("context") or self.context)
            bot_text = data.get("text") or result.get("message")
        else:
            bot_text = str(data or result.get("message") or "")

        if bot_text:
            self._append_bubble("bot", bot_text)

        if result.get("message"):
            self._notify(result)

    def _notify(self, result):
        notify = getattr(self.controller, "notify", None)
        if callable(notify) and isinstance(result, dict) and result.get("message"):
            notify(result)

    def _append_bubble(self, sender, text):
        self._has_messages = True
        parent = self.chat_scroll.inner
        row = tk.Frame(parent, bg=ui.SURFACE)
        row.pack(fill="x", padx=ui.SPACE_SM, pady=ui.SPACE_XS)

        canvas_width = self.chat_scroll.canvas.winfo_width()
        wrap = max(220, int((canvas_width if canvas_width > 100 else 560) * 0.72))

        if sender == "user":
            bubble = tk.Frame(row, bg=ui.PRIMARY, padx=ui.SPACE_MD, pady=ui.SPACE_SM)
            bubble.pack(side="right", anchor="e", padx=(ui.SPACE_XL, 0))
            label = tk.Label(
                bubble,
                text=text,
                bg=ui.PRIMARY,
                fg=ui.SURFACE,
                font=ui.ui_font(bubble, ui.FONT_BODY),
                justify="left",
                anchor="w",
                wraplength=wrap,
            )
            label.pack()
        else:
            avatar = tk.Label(
                row,
                text="🤖",
                bg=ui.PRIMARY_SOFT,
                fg=ui.PRIMARY,
                font=ui.ui_font(row, ui.FONT_SMALL, "bold"),
                width=3,
                pady=4,
            )
            avatar.pack(side="left", anchor="n", padx=(0, ui.SPACE_SM))

            bubble = tk.Frame(
                row,
                bg=ui.SURFACE_ALT,
                highlightbackground=ui.BORDER,
                highlightcolor=ui.BORDER,
                highlightthickness=1,
                padx=ui.SPACE_MD,
                pady=ui.SPACE_SM,
            )
            bubble.pack(side="left", anchor="w", padx=(0, ui.SPACE_XL))
            label = tk.Label(
                bubble,
                text=text,
                bg=ui.SURFACE_ALT,
                fg=ui.TEXT,
                font=ui.ui_font(bubble, ui.FONT_BODY),
                justify="left",
                anchor="w",
                wraplength=wrap,
            )
            label.pack()

        self._bubbles.append(label)
        self.chat_scroll.scroll_to_bottom()
