"""Add/Edit university modal and delete confirmation dialog for AdminPage (owned by P2)."""

import tkinter as tk

from app.services import admin_service
from app.views.components import p2_common as ui


def _parse_number(raw, *, as_int=False):
    """Convert numeric string to int/float; keep invalid text so BE validate() catches it."""
    text = str(raw or "").strip()
    if not text:
        return None
    cleaned = text.replace(",", "")
    try:
        num = float(cleaned)
    except ValueError:
        return text
    if as_int and num.is_integer():
        return int(num)
    return num


def _format_initial(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _center_over(window, parent, width, height):
    window.update_idletasks()
    px = parent.winfo_rootx()
    py = parent.winfo_rooty()
    pw = parent.winfo_width()
    ph = parent.winfo_height()
    x = max(20, px + (pw - width) // 2)
    y = max(20, py + (ph - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


class DeleteConfirmModal(tk.Toplevel):
    """Confirmation dialog before deleting a university and all its majors."""

    def __init__(self, master, university_name, on_confirm):
        super().__init__(master)
        self.on_confirm = on_confirm

        self.title("Xác nhận xóa trường")
        self.configure(bg=ui.SURFACE)
        self.resizable(False, False)
        self.transient(master.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self._close)

        body = tk.Frame(self, bg=ui.SURFACE, padx=ui.SPACE_XL, pady=ui.SPACE_XL)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="!",
            bg=ui.DANGER_BG,
            fg=ui.DANGER,
            font=ui.ui_font(body, 22, "bold"),
            width=3,
            pady=4,
        ).pack(pady=(0, ui.SPACE_MD))

        tk.Label(
            body,
            text="Xác nhận xóa trường",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(body, ui.FONT_TITLE, "bold"),
        ).pack(pady=(0, ui.SPACE_SM))

        tk.Label(
            body,
            text=(
                f"Bạn có chắc chắn muốn xóa trường {university_name} "
                "và toàn bộ danh sách ngành của trường này?"
            ),
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(body, ui.FONT_BODY),
            justify="center",
            wraplength=390,
        ).pack(pady=(0, ui.SPACE_LG))

        actions = tk.Frame(body, bg=ui.SURFACE)
        actions.pack()

        ui.create_button(
            actions,
            "Hủy",
            self._close,
            variant="secondary",
            padx=ui.SPACE_LG,
        ).pack(side="left", padx=(0, ui.SPACE_SM))

        ui.create_button(
            actions,
            "Xóa trường",
            self._confirm,
            variant="danger",
            padx=ui.SPACE_LG,
        ).pack(side="left")

        _center_over(self, master.winfo_toplevel(), 460, 270)
        self.grab_set()
        self.focus_force()

    def _confirm(self):
        self._close()
        if callable(self.on_confirm):
            self.on_confirm()

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        if self.winfo_exists():
            self.destroy()


class _MajorBlock(tk.Frame):
    """Editable major card inside the right column of UniversityFormModal."""

    def __init__(self, master, on_remove, initial=None):
        super().__init__(
            master,
            bg=ui.SURFACE_ALT,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=ui.SPACE_MD,
            pady=ui.SPACE_MD,
        )
        self.on_remove = on_remove
        self.columnconfigure(0, weight=1, uniform="major_cols")
        self.columnconfigure(1, weight=1, uniform="major_cols")
        self.columnconfigure(2, weight=0)

        self.name_field = ui.FormField(
            self, "Tên ngành *", placeholder="VD: Khoa học Máy tính & CNTT", bg=ui.SURFACE_ALT
        )
        self.name_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM), pady=(0, ui.SPACE_SM))

        self.faculty_field = ui.FormField(
            self, "Khoa trực thuộc", placeholder="VD: Khoa Kỹ thuật & CNTT", bg=ui.SURFACE_ALT
        )
        self.faculty_field.grid(row=0, column=1, sticky="nsew", padx=(0, ui.SPACE_SM), pady=(0, ui.SPACE_SM))

        tk.Button(
            self,
            text="×",
            command=lambda: self.on_remove(self),
            bg=ui.DANGER_BG,
            fg=ui.DANGER,
            activebackground=ui.DANGER_BORDER,
            activeforeground=ui.DANGER,
            font=ui.ui_font(self, ui.FONT_SUBTITLE, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=8,
            pady=2,
            cursor="hand2",
        ).grid(row=0, column=2, sticky="ne", pady=(18, 0))

        self.gpa_field = ui.FormField(
            self, "GPA tối thiểu (0-4.0)", placeholder="VD: 3.5", bg=ui.SURFACE_ALT
        )
        self.gpa_field.grid(row=1, column=0, sticky="nsew", padx=(0, ui.SPACE_SM), pady=(0, ui.SPACE_SM))

        self.tuition_field = ui.FormField(
            self, "Học phí / năm (USD)", placeholder="VD: 35500", bg=ui.SURFACE_ALT
        )
        self.tuition_field.grid(row=1, column=1, columnspan=2, sticky="nsew", pady=(0, ui.SPACE_SM))

        self.ielts_field = ui.FormField(
            self, "IELTS tối thiểu (0-9.0)", placeholder="VD: 6.5", bg=ui.SURFACE_ALT
        )
        self.ielts_field.grid(row=2, column=0, sticky="nsew", padx=(0, ui.SPACE_SM), pady=(0, ui.SPACE_SM))

        self.ielts_note_field = ui.FormField(
            self, "Ghi chú IELTS", placeholder="VD: không kỹ năng < 6.0", bg=ui.SURFACE_ALT
        )
        self.ielts_note_field.grid(row=2, column=1, columnspan=2, sticky="nsew", pady=(0, ui.SPACE_SM))

        self.sat_field = ui.FormField(
            self, "SAT tối thiểu (400-1600)", placeholder="VD: 1350 (để trống nếu không cần)", bg=ui.SURFACE_ALT
        )
        self.sat_field.grid(row=3, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))

        self.sat_note_field = ui.FormField(
            self, "Ghi chú SAT", placeholder="VD: Khuyến nghị / Portfolio", bg=ui.SURFACE_ALT
        )
        self.sat_note_field.grid(row=3, column=1, columnspan=2, sticky="nsew")

        self.fields = {
            "name": self.name_field,
            "faculty": self.faculty_field,
            "gpa_min": self.gpa_field,
            "gpa": self.gpa_field,
            "tuition_per_year": self.tuition_field,
            "tuition": self.tuition_field,
            "ielts_min": self.ielts_field,
            "ielts": self.ielts_field,
            "ielts_note": self.ielts_note_field,
            "sat_min": self.sat_field,
            "sat": self.sat_field,
            "sat_note": self.sat_note_field,
        }

        if isinstance(initial, dict):
            self.name_field.set_value(initial.get("name") or "")
            self.faculty_field.set_value(initial.get("faculty") or "")
            self.gpa_field.set_value(_format_initial(initial.get("gpa_min")))
            self.tuition_field.set_value(_format_initial(initial.get("tuition_per_year")))
            self.ielts_field.set_value(_format_initial(initial.get("ielts_min")))
            self.ielts_note_field.set_value(initial.get("ielts_note") or "")
            self.sat_field.set_value(_format_initial(initial.get("sat_min")))
            self.sat_note_field.set_value(initial.get("sat_note") or "")

    def clear_errors(self):
        for field in set(self.fields.values()):
            field.set_error("")

    def to_dict(self):
        return {
            "name": self.name_field.get_value(),
            "faculty": self.faculty_field.get_value(),
            "gpa_min": _parse_number(self.gpa_field.get_value()),
            "ielts_min": _parse_number(self.ielts_field.get_value()),
            "ielts_note": self.ielts_note_field.get_value(),
            "sat_min": _parse_number(self.sat_field.get_value(), as_int=True),
            "sat_note": self.sat_note_field.get_value(),
            "tuition_per_year": _parse_number(self.tuition_field.get_value()),
        }


class UniversityFormModal(tk.Toplevel):
    """Two-column modal for adding or editing a university and its majors."""

    def __init__(self, master, *, university=None, on_saved=None, on_notify=None):
        super().__init__(master)
        self.university = university if isinstance(university, dict) else None
        self.uni_id = self.university.get("_id") if self.university else None
        self.on_saved = on_saved
        self.on_notify = on_notify
        self.major_blocks = []

        is_edit = self.university is not None
        heading = (
            f"Chỉnh sửa thông tin: {self.university.get('name', '')}"
            if is_edit
            else "Thêm trường đại học mới"
        )
        self.title(heading)
        self.configure(bg=ui.SURFACE)
        self.minsize(920, 620)
        self.transient(master.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self._close)

        self._build_header(heading)
        tk.Frame(self, bg=ui.BORDER, height=1).pack(fill="x")

        self.form_error_label = tk.Label(
            self,
            text="",
            bg=ui.DANGER_BG,
            fg=ui.DANGER,
            font=ui.ui_font(self, ui.FONT_SMALL, "bold"),
            anchor="w",
            justify="left",
            padx=ui.SPACE_LG,
            pady=ui.SPACE_SM,
        )

        self._build_body()

        tk.Frame(self, bg=ui.BORDER, height=1).pack(fill="x")
        self._build_footer(is_edit)

        self._populate_initial()
        _center_over(self, master.winfo_toplevel(), 1120, 720)
        self.grab_set()
        self.focus_force()

    def _build_header(self, heading):
        bar = tk.Frame(self, bg=ui.SURFACE, padx=ui.SPACE_LG, pady=ui.SPACE_MD)
        bar.pack(fill="x")
        tk.Label(
            bar,
            text=heading,
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(bar, ui.FONT_TITLE, "bold"),
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        tk.Button(
            bar,
            text="×",
            command=self._close,
            bg=ui.SURFACE,
            fg=ui.MUTED,
            activebackground=ui.BG,
            activeforeground=ui.TEXT,
            font=ui.ui_font(bar, ui.FONT_TITLE, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=8,
            cursor="hand2",
        ).pack(side="right")

    def _build_body(self):
        self.scroll = ui.ScrollableFrame(self, bg=ui.BG)
        self.scroll.pack(fill="both", expand=True)

        grid = tk.Frame(
            self.scroll.inner, bg=ui.BG, padx=ui.SPACE_LG, pady=ui.SPACE_LG
        )
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=1, uniform="admin_form_cols")
        grid.columnconfigure(1, weight=1, uniform="admin_form_cols")

        self._build_left_column(grid)
        self._build_right_column(grid)

    def _build_left_column(self, parent):
        card = ui.create_card(parent, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_MD))

        tk.Label(
            card,
            text="1. THÔNG TIN ĐỊNH DANH & TUYỂN SINH CHUNG",
            bg=ui.SURFACE,
            fg=ui.PRIMARY,
            font=ui.ui_font(card, ui.FONT_SMALL, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, ui.SPACE_MD))

        def _row(cols):
            row = tk.Frame(card, bg=ui.SURFACE)
            row.pack(fill="x", pady=(0, ui.SPACE_SM))
            for idx in range(cols):
                row.columnconfigure(idx, weight=1, uniform=f"left_row_{cols}")
            return row

        r1 = _row(2)
        self.name_field = ui.FormField(r1, "Tên trường *", placeholder="VD: University of Melbourne")
        self.name_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.country_field = ui.FormField(r1, "Quốc gia *", placeholder="VD: Úc")
        self.country_field.grid(row=0, column=1, sticky="nsew")

        r2 = _row(2)
        self.location_field = ui.FormField(r2, "Địa điểm *", placeholder="VD: Melbourne, Victoria, Úc")
        self.location_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.type_field = ui.FormField(r2, "Loại hình trường", placeholder="VD: Đại học Công lập")
        self.type_field.grid(row=0, column=1, sticky="nsew")

        r3 = _row(2)
        self.qs_field = ui.FormField(r3, "Xếp hạng thế giới (QS)", placeholder="VD: 13")
        self.qs_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.website_field = ui.FormField(r3, "Website trường", placeholder="VD: https://www.unimelb.edu.au")
        self.website_field.grid(row=0, column=1, sticky="nsew")

        self.image_field = ui.FormField(card, "Đường dẫn ảnh trường (URL)", placeholder="https://...")
        self.image_field.pack(fill="x", pady=(0, ui.SPACE_SM))

        r4 = _row(3)
        self.founded_field = ui.FormField(r4, "Năm thành lập", placeholder="VD: 1853")
        self.founded_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.students_field = ui.FormField(r4, "Quy mô sinh viên", placeholder="VD: 54000")
        self.students_field.grid(row=0, column=1, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.acceptance_field = ui.FormField(r4, "Tỷ lệ chấp nhận (%)", placeholder="VD: 70")
        self.acceptance_field.grid(row=0, column=2, sticky="nsew")

        r5 = _row(2)
        self.gpa_field = ui.FormField(r5, "GPA đầu vào chung (0-4.0)", placeholder="VD: 3.4")
        self.gpa_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.tuition_field = ui.FormField(r5, "Học phí TB / năm (USD)", placeholder="VD: 34000")
        self.tuition_field.grid(row=0, column=1, sticky="nsew")

        r6 = _row(2)
        self.ielts_field = ui.FormField(r6, "IELTS đầu vào chung (0-9.0)", placeholder="VD: 6.5")
        self.ielts_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.ielts_note_field = ui.FormField(r6, "Ghi chú IELTS", placeholder="VD: không kỹ năng < 6.0")
        self.ielts_note_field.grid(row=0, column=1, sticky="nsew")

        r7 = _row(2)
        self.sat_field = ui.FormField(r7, "Điểm SAT chung (400-1600)", placeholder="VD: 1320 (tùy chọn)")
        self.sat_field.grid(row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_SM))
        self.sat_note_field = ui.FormField(r7, "Ghi chú SAT", placeholder="VD: khuyến nghị")
        self.sat_note_field.grid(row=0, column=1, sticky="nsew")

        self.deadline_field = ui.FormField(
            card, "Hạn nộp hồ sơ", placeholder="VD: 31/10 (Kỳ tháng 2) & 30/04 (Kỳ tháng 7)"
        )
        self.deadline_field.pack(fill="x", pady=(0, ui.SPACE_SM))

        self.overview_field = ui.MultilineField(
            card,
            "Giới thiệu về trường *",
            placeholder="Nhập đoạn giới thiệu tổng quan về lịch sử, thế mạnh đào tạo của trường...",
            height=4,
        )
        self.overview_field.pack(fill="x")

        self.field_map = {
            "name": self.name_field,
            "country": self.country_field,
            "location": self.location_field,
            "type": self.type_field,
            "qs_rank": self.qs_field,
            "website": self.website_field,
            "image_url": self.image_field,
            "founded": self.founded_field,
            "students": self.students_field,
            "acceptance_rate": self.acceptance_field,
            "overview": self.overview_field,
            "gpa": self.gpa_field,
            "gpa_min": self.gpa_field,
            "general.gpa_min": self.gpa_field,
            "ielts": self.ielts_field,
            "ielts_min": self.ielts_field,
            "general.ielts_min": self.ielts_field,
            "ielts_note": self.ielts_note_field,
            "general.ielts_note": self.ielts_note_field,
            "sat": self.sat_field,
            "sat_min": self.sat_field,
            "general.sat_min": self.sat_field,
            "sat_note": self.sat_note_field,
            "general.sat_note": self.sat_note_field,
            "avg_tuition": self.tuition_field,
            "tuition": self.tuition_field,
            "general.avg_tuition": self.tuition_field,
            "deadline": self.deadline_field,
            "general.deadline": self.deadline_field,
        }

    def _build_right_column(self, parent):
        card = ui.create_card(parent, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
        card.grid(row=0, column=1, sticky="nsew")

        header = tk.Frame(card, bg=ui.SURFACE)
        header.pack(fill="x", pady=(0, ui.SPACE_MD))

        tk.Label(
            header,
            text="2. DANH SÁCH NGÀNH & ĐIỀU KIỆN ĐẦU VÀO QUỐC TẾ",
            bg=ui.SURFACE,
            fg=ui.PRIMARY,
            font=ui.ui_font(header, ui.FONT_SMALL, "bold"),
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        ui.create_button(
            header,
            "+ Thêm ngành",
            lambda: self._add_major_block(),
            variant="secondary",
            font_size=ui.FONT_SMALL,
            padx=ui.SPACE_SM,
            pady=4,
        ).pack(side="right")

        self.majors_error_label = tk.Label(
            card,
            text="",
            bg=ui.SURFACE,
            fg=ui.DANGER,
            font=ui.ui_font(card, ui.FONT_SMALL, "bold"),
            anchor="w",
            justify="left",
        )

        self.majors_container = tk.Frame(card, bg=ui.SURFACE)
        self.majors_container.pack(fill="both", expand=True)

    def _build_footer(self, is_edit):
        footer = tk.Frame(self, bg=ui.SURFACE, padx=ui.SPACE_LG, pady=ui.SPACE_MD)
        footer.pack(fill="x")

        ui.create_button(
            footer,
            "Cập nhật thay đổi" if is_edit else "Thêm trường",
            self._submit,
            variant="primary",
            padx=ui.SPACE_LG,
        ).pack(side="right")

        ui.create_button(
            footer,
            "Hủy bỏ",
            self._close,
            variant="secondary",
            padx=ui.SPACE_LG,
        ).pack(side="right", padx=(0, ui.SPACE_SM))

    def _populate_initial(self):
        if self.university:
            u = self.university
            g = u.get("general") or {}
            self.name_field.set_value(u.get("name") or "")
            self.country_field.set_value(u.get("country") or "")
            self.location_field.set_value(u.get("location") or "")
            self.type_field.set_value(u.get("type") or "")
            self.qs_field.set_value(_format_initial(u.get("qs_rank")))
            self.website_field.set_value(u.get("website") or "")
            self.image_field.set_value(u.get("image_url") or "")
            self.founded_field.set_value(_format_initial(u.get("founded")))
            self.students_field.set_value(_format_initial(u.get("students")))
            self.acceptance_field.set_value(_format_initial(u.get("acceptance_rate")))
            self.overview_field.set_value(u.get("overview") or "")

            self.gpa_field.set_value(_format_initial(g.get("gpa_min")))
            self.tuition_field.set_value(_format_initial(g.get("avg_tuition")))
            self.ielts_field.set_value(_format_initial(g.get("ielts_min")))
            self.ielts_note_field.set_value(g.get("ielts_note") or "")
            self.sat_field.set_value(_format_initial(g.get("sat_min")))
            self.sat_note_field.set_value(g.get("sat_note") or "")
            self.deadline_field.set_value(g.get("deadline") or "")

            majors = list(u.get("majors") or [])
            if majors:
                for major in majors:
                    self._add_major_block(major)
                return

        self._add_major_block()

    def _add_major_block(self, initial=None):
        block = _MajorBlock(
            self.majors_container, on_remove=self._remove_major_block, initial=initial
        )
        block.pack(fill="x", pady=(0, ui.SPACE_MD))
        self.major_blocks.append(block)
        self._set_majors_error("")

    def _remove_major_block(self, block):
        if len(self.major_blocks) <= 1:
            msg = "Cần ít nhất 1 ngành đào tạo."
            self._set_majors_error(msg)
            if callable(self.on_notify):
                self.on_notify({"ok": False, "toast": "warning", "message": msg})
            return
        self.major_blocks.remove(block)
        block.destroy()
        self._set_majors_error("")

    def _set_majors_error(self, message):
        text = str(message or "").strip()
        self.majors_error_label.configure(text=text)
        if text:
            self.majors_error_label.pack(
                fill="x", pady=(0, ui.SPACE_SM), before=self.majors_container
            )
        else:
            self.majors_error_label.pack_forget()

    def _clear_all_errors(self):
        self.form_error_label.pack_forget()
        self._set_majors_error("")
        for field in set(self.field_map.values()):
            field.set_error("")
        for block in self.major_blocks:
            block.clear_errors()

    def _apply_errors(self, errors):
        unmapped = []
        for key, message in (errors or {}).items():
            text = str(message or "").strip()
            if not text:
                continue
            if key == "majors":
                self._set_majors_error(text)
            elif key in self.field_map:
                self.field_map[key].set_error(text)
            elif key.startswith("majors."):
                parts = key.split(".")
                if len(parts) >= 3 and parts[1].isdigit():
                    idx = int(parts[1])
                    field_key = parts[2]
                    if 0 <= idx < len(self.major_blocks) and field_key in self.major_blocks[idx].fields:
                        self.major_blocks[idx].fields[field_key].set_error(text)
                        continue
                unmapped.append(text)
            else:
                unmapped.append(text)

        if unmapped:
            self.form_error_label.configure(text=" • ".join(unmapped))
            self.form_error_label.pack(fill="x", before=self.scroll)

    def _collect_data(self):
        return {
            "name": self.name_field.get_value(),
            "country": self.country_field.get_value(),
            "location": self.location_field.get_value(),
            "type": self.type_field.get_value(),
            "qs_rank": _parse_number(self.qs_field.get_value(), as_int=True),
            "website": self.website_field.get_value(),
            "image_url": self.image_field.get_value(),
            "founded": _parse_number(self.founded_field.get_value(), as_int=True),
            "students": _parse_number(self.students_field.get_value(), as_int=True),
            "acceptance_rate": _parse_number(self.acceptance_field.get_value()),
            "overview": self.overview_field.get_value(),
            "general": {
                "gpa_min": _parse_number(self.gpa_field.get_value()),
                "ielts_min": _parse_number(self.ielts_field.get_value()),
                "ielts_note": self.ielts_note_field.get_value(),
                "sat_min": _parse_number(self.sat_field.get_value(), as_int=True),
                "sat_note": self.sat_note_field.get_value(),
                "avg_tuition": _parse_number(self.tuition_field.get_value()),
                "deadline": self.deadline_field.get_value(),
            },
            "majors": [block.to_dict() for block in self.major_blocks],
        }

    def _submit(self):
        self._clear_all_errors()
        data = self._collect_data()

        errors = admin_service.validate(data) or {}
        if errors:
            self._apply_errors(errors)
            if callable(self.on_notify):
                self.on_notify({
                    "ok": False,
                    "toast": "error",
                    "message": "Vui lòng điền đầy đủ và đúng định dạng các thông tin bắt buộc.",
                })
            return

        if self.uni_id:
            result = admin_service.update(self.uni_id, data) or {}
        else:
            result = admin_service.create(data) or {}

        if result.get("errors"):
            self._apply_errors(result["errors"])

        if callable(self.on_notify) and result.get("message"):
            self.on_notify(result)

        if result.get("ok"):
            self._close()
            if callable(self.on_saved):
                self.on_saved()

    def _close(self):
        try:
            self.grab_release()
        except tk.TclError:
            pass
        if self.winfo_exists():
            self.destroy()
