import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as tb

from app import theme
from app.views.components.common import FormInput, PasswordInput

try:
    import app.services.auth_service as auth_service
except ModuleNotFoundError as error:
    if error.name not in {"app.services", "app.services.auth_service"}:
        raise
    auth_service = None

SECURITY_QUESTIONS = (
    "Tên thú cưng đầu tiên của bạn là gì?",
    "Trường tiểu học của bạn tên gì?",
    "Món ăn yêu thích nhất của bạn là gì?",
    "Thành phố nơi bạn sinh ra là gì?",
)

INTRO_COPY = {
    "login": (
        "Cổng tra cứu tuyển sinh đại học",
        "So sánh điểm chuẩn & Chọn trường phù hợp",
        "Tra cứu và so sánh điều kiện tuyển sinh của các trường đại học nước ngoài.",
    ),
    "register": (
        "Đăng ký miễn phí",
        "Bắt đầu hành trình chọn trường phù hợp",
        "Tạo tài khoản để lưu, so sánh trường và nhận gợi ý từ Chatbot.",
    ),
    "reset": (
        "Khôi phục tài khoản",
        "Đặt lại mật khẩu nhanh chóng & an toàn",
        "Nhập email đã đăng ký và trả lời câu hỏi bảo mật để đặt mật khẩu mới.",
    ),
}

AUTH_BACKGROUND = "#EEF4FF"
CARD_SHADOW_LAYERS = (
    ("#E9F0FE", 2, 8, 2),
    ("#E3EBFA", 3, 8, 5),
    ("#DCE6F8", 4, 7, 8),
    ("#D5E1F4", 5, 6, 11),
)


class AuthPage(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, bg=AUTH_BACKGROUND)
        self.controller = controller

        # Khung cha giữ chỗ cho bóng ở cạnh phải và cạnh dưới.
        card_area = tk.Frame(self, bg=AUTH_BACKGROUND)
        card_area.pack(
            fill="x", expand=True,
            padx=theme.SPACE_XL * 2, pady=theme.SPACE_XL,
        )
        card_area.columnconfigure(0, weight=1)
        card_area.rowconfigure(0, weight=1)

        # Các lớp nằm chung ô grid, từ màu nhạt bên ngoài tới màu đậm sát thẻ.
        for color, left, top, trailing in CARD_SHADOW_LAYERS:
            shadow = tk.Frame(card_area, bg=color)
            shadow.grid(
                row=0, column=0, sticky="nsew",
                padx=(left, trailing), pady=(top, trailing),
            )

        self.card = tk.Frame(card_area, bg=theme.SURFACE)
        self.card.grid(row=0, column=0, sticky="nsew", padx=(0, 16), pady=(0, 16))
        self.card.columnconfigure(0, weight=51, uniform="auth")
        self.card.columnconfigure(1, weight=49, uniform="auth")
        self.card.rowconfigure(0, weight=1)

        self.mode = "login"
        self._build_intro()
        self._build_form_panel()
        self.show_form("login")

    def _build_intro(self):
        self.intro = tk.Canvas(
            self.card, width=360, height=390,
            highlightthickness=0, borderwidth=0,
        )
        self.intro.grid(row=0, column=0, sticky="nsew")
        self.intro.bind(
            "<Configure>",
            lambda event: self._draw_intro(event.width, event.height),
        )

    def _draw_intro(self, width, height):
        canvas = self.intro
        badge, heading, description = INTRO_COPY[self.mode]
        content = (
            ("UniCompare", 18, "bold", 34),
            (badge, 12, "normal", 8),
            (heading, 22, "bold", 8),
            (description, 14, "normal", 24),
            ("✓  Tìm kiếm và xem chi tiết từng trường", 13, "normal", 8),
            ("✓  So sánh các trường bằng biểu đồ", 13, "normal", 8),
            ("✓  Nhận gợi ý trường qua Chatbot", 13, "normal", 0),
        )
        canvas.delete("all")
        colors = ("#202E73", "#355ED4", "#5543D9")
        stops = [tuple(channel // 257 for channel in canvas.winfo_rgb(color))
                 for color in colors]

        # Vẽ từng dải ngang và nội suy qua ba màu theo chiều cao.
        for y in range(height):
            position = 2 * y / max(1, height - 1)
            segment = min(int(position), 1)
            amount = position - segment
            red, green, blue = (
                round(start + (end - start) * amount)
                for start, end in zip(stops[segment], stops[segment + 1])
            )
            canvas.create_line(0, y, width, y, fill=f"#{red:02x}{green:02x}{blue:02x}")

        padding = theme.SPACE_XL
        y = padding
        for text, size, weight, bottom in content:
            item = canvas.create_text(
                padding, y, text=text, fill=theme.SURFACE,
                font=theme.ui_font(canvas, size, weight),
                anchor="nw", width=max(1, width - 2 * padding),
            )
            y = canvas.bbox(item)[3] + bottom

    def _build_form_panel(self):
        right = tk.Frame(
            self.card,
            bg=theme.SURFACE,
            padx=theme.SPACE_XL,
            pady=theme.SPACE_XL,
        )
        right.grid(row=0, column=1, sticky="nsew")

        self.tab_bar = tk.Frame(right, bg=theme.SURFACE)
        self.tabs = {}

        for mode, title in (("login", "Đăng nhập"), ("register", "Đăng ký")):
            button = tb.Button(
                self.tab_bar, text=title, bootstyle="secondary outline",
                command=lambda selected=mode: self.show_form(selected),
            )
            button.pack(side="left", fill="x", expand=True, padx=2, pady=2)
            self.tabs[mode] = button

        self.form = tk.Frame(right, bg=theme.SURFACE)
        self.form.pack(fill="x")

    def show_form(self, mode):
        self.mode = mode
        if mode == "reset":
            self.tab_bar.pack_forget()
        elif not self.tab_bar.winfo_manager():
            self.tab_bar.pack(fill="x", pady=(0, theme.SPACE_LG), before=self.form)

        for widget in self.form.winfo_children():
            widget.destroy()

        for tab_mode, button in self.tabs.items():
            button.configure(
                bootstyle="primary" if tab_mode == mode else "secondary outline"
            )

        title = {
            "login": "Chào mừng trở lại",
            "register": "Đăng ký tài khoản",
            "reset": "Quên mật khẩu",
        }[mode]
        tb.Label(
            self.form, text=title, background=theme.SURFACE, foreground=theme.TEXT,
            font=theme.ui_font(self.form, theme.FONT_TITLE, "bold"),
        ).pack(anchor="w")

        builders = {
            "login": self._build_login,
            "register": self._build_register,
            "reset": self._build_reset,
        }
        builders[mode]()
        self._draw_intro(self.intro.winfo_width(), self.intro.winfo_height())

    def _build_login(self):
        tb.Label(
            self.form, text="Nhập Gmail và mật khẩu để truy cập hệ thống",
            background=theme.SURFACE, foreground=theme.MUTED,
            font=theme.ui_font(self.form, theme.FONT_SMALL),
        ).pack(anchor="w", pady=(0, theme.SPACE_MD))

        self.email = FormInput(self.form, "Gmail")
        self.password = PasswordInput(self.form)
        for field in (self.email, self.password):
            field.pack(fill="x", pady=(0, theme.SPACE_SM))

        options = tk.Frame(self.form, bg=theme.SURFACE)
        options.pack(fill="x", pady=(0, theme.SPACE_MD))
        self.remember = tk.BooleanVar(master=self, value=False)

        tb.Checkbutton(
            options, text="Ghi nhớ đăng nhập", variable=self.remember,
            bootstyle="primary",
        ).pack(side="left")

        tb.Button(
            options, text="Quên mật khẩu?", bootstyle="primary link",
            command=lambda: self.show_form("reset"),
        ).pack(side="right")

        tb.Button(
            self.form, text="Đăng nhập",
            bootstyle="primary",
            command=self._submit_login,
        ).pack(fill="x")

        tb.Button(
            self.form, text="Đăng ký tài khoản mới",
            bootstyle="secondary outline",
            command=lambda: self.show_form("register"),
        ).pack(fill="x", pady=(theme.SPACE_SM, 0))

    def _submit_login(self):
        # Kiểm tra hiển thị lỗi khi chạy thử giao diện.
        self.email.set_error(
            "" if self.email.get().strip() else "Vui lòng nhập Gmail."
        )
        self.password.set_error(
            "" if self.password.get() else "Vui lòng nhập mật khẩu."
        )
        
        result = auth_service.login(self.email.get().strip(), self.password.get())
        # print(result)
        self.controller.notify(result)
        if not result["ok"]:
            return
        user = result.get("data") or {}
        destination = "admin" if user.get("role") == "admin" else "search"
        print(destination)
        self.controller.show_page(destination)
        
    def _form_note(self, text):
        tb.Label(
            self.form, text=text, background=theme.SURFACE,
            foreground=theme.MUTED, font=theme.ui_font(self.form, theme.FONT_SMALL),
            wraplength=360, justify="left",
        ).pack(anchor="w", pady=(0, theme.SPACE_MD))

    def _field_pair(self, left_type, left_label, right_type, right_label):
        row = tk.Frame(self.form, bg=theme.SURFACE)
        row.pack(fill="x", pady=(0, theme.SPACE_SM))
        row.columnconfigure((0, 1), weight=1, uniform="fields")
        left = left_type(row, left_label)
        right = right_type(row, right_label)
        left.grid(row=0, column=0, sticky="ew", padx=(0, theme.SPACE_XS))
        right.grid(row=0, column=1, sticky="ew", padx=(theme.SPACE_XS, 0))
        return left, right

    def _form_actions(self, submit_text, submit):
        tb.Button(
            self.form, text=submit_text, bootstyle="primary", command=submit,
        ).pack(fill="x", pady=(theme.SPACE_XS, 0))
        tb.Button(
            self.form, text="← Quay lại đăng nhập", bootstyle="primary link",
            command=lambda: self.show_form("login"),
        ).pack(anchor="center", pady=(theme.SPACE_SM, 0))

    def _build_register(self):
        self._form_note("Điền đầy đủ thông tin bên dưới để tạo tài khoản mới.")
        username, email = self._field_pair(FormInput, "Tên đăng nhập *", FormInput, "Email *")
        password, confirm = self._field_pair(
            PasswordInput, "Mật khẩu *", PasswordInput, "Nhập lại mật khẩu *",
        )

        security = tk.Frame(self.form, bg=theme.BG, padx=theme.SPACE_SM, pady=theme.SPACE_SM)
        security.pack(fill="x", pady=(0, theme.SPACE_SM))
        tk.Label(
            security, text="Câu hỏi bảo mật *", bg=theme.BG, fg=theme.TEXT,
            font=theme.ui_font(security, weight="bold"),
        ).pack(anchor="w")
        questions = auth_service.security_questions() if auth_service else SECURITY_QUESTIONS
        question = tb.Combobox(security, values=questions, state="readonly")
        question.pack(fill="x", pady=(theme.SPACE_XS, 0))
        question_error = tk.Label(security, bg=theme.BG, fg=theme.DANGER, wraplength=360)
        answer = FormInput(security, "Câu trả lời bảo mật *", background=theme.BG)
        answer.pack(fill="x", pady=(theme.SPACE_SM, 0))
        fields = {
            "username": username, "email": email, "password": password,
            "confirm": confirm, "answer": answer,
        }

        def submit():
            errors = self._required_errors(
                fields, password_key="password", confirmation_key="confirm",
            )
            if not question.get():
                errors["question"] = "Vui lòng chọn câu hỏi bảo mật."
            message = errors.get("question", "")
            question_error.configure(text=message)
            if message:
                question_error.pack(before=answer, anchor="w")
            else:
                question_error.pack_forget()
            self._show_field_errors(fields, errors)
            if errors or not self._has_auth_service():
                return

            result = auth_service.register(
                username.get().strip(), email.get().strip(), password.get(),
                confirm.get(), question.get(), answer.get().strip(),
            )
            message = result.get("errors", {}).get("question", "")
            if message:
                question_error.configure(text=message)
                question_error.pack(before=answer, anchor="w")
            self._finish_auth_action(result, fields)

        self._form_actions("Đăng ký", submit)

    def _build_reset(self):
        self._form_note("Xác minh bằng email và câu hỏi bảo mật để đặt lại mật khẩu.")
        email = FormInput(self.form, "Email đã đăng ký *")
        email.pack(fill="x", pady=(0, theme.SPACE_SM))

        security = tk.Frame(self.form, bg=theme.BG, padx=theme.SPACE_SM, pady=theme.SPACE_SM)
        security.pack(fill="x", pady=(0, theme.SPACE_SM))
        tk.Label(
            security, text="Câu hỏi bảo mật của tài khoản", bg=theme.BG,
            fg=theme.TEXT, font=theme.ui_font(security, weight="bold"),
        ).pack(anchor="w")
        waiting = "Nhập email đã đăng ký để hiện câu hỏi bảo mật…"
        question_text = tk.StringVar(master=security, value=waiting)
        tb.Entry(security, textvariable=question_text, state="readonly").pack(
            fill="x", pady=(theme.SPACE_XS, 0),
        )
        answer = FormInput(security, "Câu trả lời bảo mật *", background=theme.BG)
        answer.pack(fill="x", pady=(theme.SPACE_SM, 0))
        password, confirm = self._field_pair(
            PasswordInput, "Mật khẩu mới *", PasswordInput, "Nhập lại mật khẩu mới *",
        )
        fields = {"email": email, "answer": answer, "new_password": password, "confirm": confirm}
        checked_email = None
        found_question = None

        def clear_question(*_):
            nonlocal checked_email, found_question
            checked_email = found_question = None
            question_text.set(waiting)
            answer.set("")
            answer.set_error()
            email.set_error()

        def lookup_question(_event=None):
            nonlocal checked_email, found_question
            address = email.get().strip()
            if not address or not auth_service:
                return
            if address != checked_email:
                found_question = auth_service.get_security_question(address)
                checked_email = address
            question_text.set(found_question or "Chưa tìm thấy câu hỏi bảo mật.")
            email.set_error("" if found_question else "Không tìm thấy câu hỏi bảo mật cho email này.")

        email.value.trace_add("write", clear_question)
        email.entry.bind("<FocusOut>", lookup_question, add="+")
        email.entry.bind("<Return>", lookup_question)

        def submit():
            errors = self._required_errors(
                fields, password_key="new_password", confirmation_key="confirm",
            )
            self._show_field_errors(fields, errors)
            if errors or not self._has_auth_service():
                return
            lookup_question()
            if not found_question:
                return

            result = auth_service.reset_password(
                email.get().strip(), answer.get().strip(), password.get(), confirm.get(),
            )
            self._finish_auth_action(result, fields)

        self._form_actions("Xác nhận đặt lại mật khẩu", submit)

    @staticmethod
    def _required_errors(fields, *, password_key, confirmation_key):
        errors = {
            key: "Vui lòng điền trường này."
            for key, field in fields.items()
            if not (field.get() if key in (password_key, confirmation_key) else field.get().strip())
        }
        password = fields[password_key].get()
        confirm = fields[confirmation_key].get()
        if password and not 6 <= len(password) <= 50:
            errors[password_key] = "Mật khẩu phải có từ 6 đến 50 ký tự."
        if password and confirm and password != confirm:
            errors[confirmation_key] = "Mật khẩu nhập lại không khớp."
        return errors

    @staticmethod
    def _show_field_errors(fields, errors):
        for key, field in fields.items():
            field.set_error(errors.get(key, ""))

    def _has_auth_service(self):
        if auth_service is not None:
            return True
        messagebox.showinfo(
            "UniCompare", "Bản xem trước chưa kết nối dịch vụ xác thực.", parent=self,
        )
        return False

    def _finish_auth_action(self, result, fields):
        self._show_field_errors(fields, result.get("errors", {}))
        notify = getattr(self.controller, "notify", None)
        if callable(notify):
            notify(result)
        elif result.get("message"):
            show_message = messagebox.showinfo if result["ok"] else messagebox.showerror
            show_message("UniCompare", result["message"], parent=self)

        if result["ok"]:
            self.show_form("login")
