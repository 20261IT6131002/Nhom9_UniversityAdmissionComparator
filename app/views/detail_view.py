import tkinter as tk
from io import BytesIO
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

import ttkbootstrap as tb

from app import theme


def number(value):
    return "—" if value is None else f"{value:,g}" if isinstance(value, float) else f"{value:,}"


def tuition(value, currency):
    return "—" if value is None else f"{number(value)} {currency}".strip()


class DetailPage(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, bg=theme.BG)
        self.controller = controller
        self.scroll = tb.ScrolledFrame(self, auto_hide=True)
        self.scroll.pack(fill="both", expand=True)
        self.body = tk.Frame(self.scroll, bg=theme.BG, padx=24, pady=16)
        self.body.pack(fill="x")
        self.return_keyword = None

    def refresh(self, university_id=None, return_keyword=None, **_kwargs):
        self.return_keyword = return_keyword
        self.university_id = university_id
        self.controller.topbar.set_error()
        for child in self.body.winfo_children():
            child.destroy()

        service = self.controller.detail_service
        self.university = service.get_detail(university_id) if university_id is not None else None
        self._navigation(service.list_university_options())
        if self.university is None:
            self._label(self.body, "Không tìm thấy thông tin trường.", size=18, bold=True).pack(pady=28)
            return

        self._overview()
        lower = tk.Frame(self.body, bg=theme.BG)
        lower.pack(fill="x", pady=(14, 0))
        lower.columnconfigure(0, weight=2, uniform="detail")
        lower.columnconfigure(1, weight=1, uniform="detail")
        self._majors(lower)
        self._admissions(lower)

    def _label(self, parent, text, *, size=14, bold=False, muted=False, wrap=0):
        return tk.Label(
            parent, text=text, bg=parent.cget("bg"),
            fg=theme.MUTED if muted else theme.TEXT,
            font=theme.ui_font(self, size, "bold" if bold else "normal"),
            wraplength=wrap, justify="left", anchor="w",
        )

    def _navigation(self, options):
        row = tk.Frame(self.body, bg=theme.BG)
        row.pack(fill="x", pady=(0, 12))
        tb.Button(
            row, text="← Quay lại tìm kiếm", bootstyle="secondary link",
            command=lambda: self.controller.show_frame("search", keyword=self.return_keyword),
        ).pack(side="left")
        picker = tb.Combobox(row, values=[name for _, name in options], state="readonly", width=31)
        picker.pack(side="right")
        self._label(row, "Chuyển nhanh trường", size=12, muted=True).pack(side="right", padx=8)
        current = next((i for i, (key, _) in enumerate(options) if key == self.university_id), None)
        if current is not None:
            picker.current(current)

        def choose(_event):
            index = picker.current()
            if index >= 0:
                self.controller.show_frame(
                    "detail", university_id=options[index][0], return_keyword=self.return_keyword,
                )

        picker.bind("<<ComboboxSelected>>", choose)

    def _overview(self):
        school = self.university
        general = school.get("general") or {}
        hero = tk.Frame(self.body, bg=theme.SURFACE, padx=14, pady=14)
        hero.pack(fill="x")
        cover = tk.Frame(hero, bg="#354BD5")
        cover.pack(side="left", fill="y", padx=(0, 18))
        self._cover(cover, school)
        info = tk.Frame(hero, bg=theme.SURFACE)
        info.pack(side="left", fill="both", expand=True)
        self._label(info, school["name"], size=23, bold=True, wrap=540).pack(anchor="w")
        self._label(
            info, school.get("overview") or "Chưa có mô tả.", size=13, muted=True, wrap=530,
        ).pack(anchor="w", pady=(5, 8))
        self.controller.compare_button(info, self.university_id).pack(anchor="w")
        metrics = tk.Frame(info, bg=theme.SURFACE)
        metrics.pack(fill="x", pady=(10, 0))
        rate = school.get("acceptance_rate")
        for label, value in (
                ("Năm thành lập", number(school.get("founded")).replace(",", "")),
                ("Quy mô sinh viên", number(school.get("students"))),
                ("Tỷ lệ chấp nhận", "—" if rate is None else f"{rate:g}%"),
                ("Học phí TB/năm", tuition(general.get("avg_tuition"), school.get("currency", ""))),
        ):
            tile = tk.Frame(metrics, bg=theme.BG, padx=8, pady=6)
            tile.pack(side="left", fill="x", expand=True, padx=(0, 6))
            self._label(tile, label, size=11, muted=True).pack(anchor="w")
            self._label(tile, value, size=13, bold=True).pack(anchor="w")

    def _cover(self, cover, school):
        canvas = tk.Canvas(cover, width=285, height=154, bg="#354BD5", highlightthickness=0)
        canvas.pack(fill="x")
        canvas.create_polygon(58, 66, 142, 34, 226, 66, fill="#B7C7FF")
        for x in (74, 107, 140, 173, 206):
            canvas.create_rectangle(x, 72, x + 8, 107, fill="#DCE5FF", outline="")
        canvas.create_rectangle(60, 107, 224, 115, fill="#B7C7FF", outline="")
        rank = school.get("qs_rank")
        tags = "  ·  ".join(filter(None, [f"QS World #{rank}" if rank else "", school.get("type")]))
        caption = tk.Label(
            cover, text=f"{tags}\n{school.get('location') or school.get('country', '')}".strip(),
            bg="#354BD5", fg="white", justify="left", wraplength=265, padx=10, pady=7,
        )
        caption.pack(fill="x")
        url = school.get("image_url")
        if url:
            canvas.after_idle(lambda: self._load_cover(canvas, url))

    def _load_cover(self, canvas, url):
        if not canvas.winfo_exists() or urlsplit(url).scheme not in {"http", "https"}:
            return
        try:
            from PIL import Image, ImageOps, ImageTk
        except ImportError:
            return
        try:
            with urlopen(url, timeout=2) as response:
                with Image.open(BytesIO(response.read(5 * 1024 * 1024))) as original:
                    image = ImageOps.fit(original.convert("RGB"), (285, 154))
            canvas.photo = ImageTk.PhotoImage(image, master=canvas)
        except (OSError, URLError, ValueError, Image.DecompressionBombError):
            return
        canvas.create_image(0, 0, anchor="nw", image=canvas.photo)

    def _majors(self, parent):
        card = tk.Frame(parent, bg=theme.SURFACE, padx=14, pady=12)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self._label(card, "Danh sách ngành & Điều kiện đầu vào", size=17, bold=True).pack(anchor="w")
        query = tk.StringVar(master=card)
        search_row = tk.Frame(card, bg=theme.SURFACE)
        search_row.pack(fill="x", pady=(8, 6))
        self._label(search_row, "Lọc ngành hoặc chứng chỉ", size=12, muted=True).pack(side="left")
        tb.Entry(search_row, textvariable=query, width=22).pack(side="right")
        columns = (
            ("major", "Ngành đào tạo", 170), ("gpa", "GPA tối thiểu", 83),
            ("ielts", "IELTS", 58), ("sat", "SAT", 70), ("tuition", "Học phí/năm", 95),
        )
        table_area = tk.Frame(card, bg=theme.SURFACE)
        table_area.pack(fill="both", expand=True)
        table = tb.Treeview(table_area, columns=[c[0] for c in columns], show="headings", height=6)
        bar = tb.Scrollbar(table_area, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        for key, title, width in columns:
            table.heading(key, text=title)
            table.column(key, width=width, minwidth=48, anchor="w")
        status = self._label(card, "", size=12, muted=True, wrap=450)
        status.pack(fill="x")

        def update(*_):
            keyword = query.get().strip()
            items = self.controller.detail_service.filter_majors(self.university, keyword)
            table.delete(*table.get_children())
            for item in items:
                table.insert("", "end", values=(
                    item["name"], number(item.get("gpa_min")), number(item.get("ielts_min")),
                    number(item.get("sat_min")) if item.get("sat_min") is not None
                    else item.get("sat_note") or "—",
                    tuition(item.get("tuition_per_year"), self.university.get("currency", "")),
                ))
            status.configure(text="" if items else (
                f"Không tìm thấy ngành “{keyword}” tại trường này." if keyword
                else "Chưa có thông tin ngành đào tạo."
            ))

        query.trace_add("write", update)
        update()

    def _admissions(self, parent):
        data = self.university.get("general") or {}
        card = tk.Frame(parent, bg=theme.SURFACE, padx=14, pady=12)
        card.grid(row=0, column=1, sticky="nsew")
        self._label(card, "Điều kiện tuyển sinh chung", size=17, bold=True).pack(anchor="w")
        for title, value in (
                ("GPA tối thiểu", f"{number(data['gpa_min'])} / 4.0" if data.get("gpa_min") is not None else "—"),
                ("Tiếng Anh IELTS", f"{number(data.get('ielts_min'))}  {data.get('ielts_note') or ''}".strip()),
                ("Điểm chuẩn SAT", f"{number(data.get('sat_min'))}  {data.get('sat_note') or ''}".strip()),
                ("Hạn nộp hồ sơ", data.get("deadline") or "—"),
                ("Hồ sơ yêu cầu", data.get("required_docs") or "—"),
        ):
            self._label(card, title, size=12, muted=True).pack(anchor="w", pady=(7, 0))
            self._label(card, value, size=13, bold=True, wrap=265).pack(anchor="w")
        tb.Button(
            card, text="Hỏi Chatbot về trường này", bootstyle="primary outline",
            command=lambda: self.controller.show_frame("chatbot", university_id=self.university_id),
        ).pack(fill="x", pady=(12, 0))
