"""Admin university management view owned by P2 (FE-B)."""

from io import BytesIO
import queue
import threading
import tkinter as tk
from tkinter import ttk
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

from app import session, utils
from app.services import admin_service
from app.views.components import p2_common as ui
from app.views.components.admin_modals import DeleteConfirmModal, UniversityFormModal


SEARCH_PLACEHOLDER = "Tìm nhanh tên trường đại học nước ngoài hoặc quốc gia..."
THUMB_SIZE = (54, 54)


def _initials(text):
    words = [w for w in str(text or "").strip().split() if w]
    if not words:
        return "AD"
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[-1][0]).upper()


class AdminPage(ttk.Frame):
    """Admin dashboard with dedicated top bar, 6-column table, and CRUD modals."""

    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self._search_placeholder_active = False
        self._current_keyword = ""
        self._photo_refs = []
        self._image_bytes_cache = {}
        self._render_generation = 0
        self._thumb_queue = queue.Queue()

        self.root_frame = tk.Frame(self, bg=ui.BG)
        self.root_frame.pack(fill="both", expand=True)

        self._build_topbar()
        self._build_body()
        self._drain_thumbnail_queue()        

    def _build_topbar(self):
        bar = tk.Frame(
            self.root_frame,
            bg=ui.SURFACE,
            padx=ui.SPACE_LG,
            pady=ui.SPACE_MD,
        )
        bar.pack(fill="x")
        bar.columnconfigure(1, weight=1)

        tk.Frame(self.root_frame, bg=ui.BORDER, height=1).pack(fill="x")

        # Left: Brand + Admin badge
        brand = tk.Frame(bar, bg=ui.SURFACE)
        brand.grid(row=0, column=0, sticky="w", padx=(0, ui.SPACE_LG))

        tk.Label(
            brand,
            text="▣  UniCompare",
            bg=ui.SURFACE,
            fg=ui.PRIMARY,
            font=ui.ui_font(brand, 19, "bold"),
        ).pack(side="left", padx=(0, ui.SPACE_SM))

        ui.TagBadge(
            brand, "Quản trị viên (Admin)", variant="info", font_size=ui.FONT_SMALL
        ).pack(side="left")

        # Center: Quick search input
        search_wrap = tk.Frame(
            bar,
            bg=ui.SURFACE_ALT,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.PRIMARY,
            highlightthickness=1,
            padx=ui.SPACE_SM,
            pady=3,
        )
        search_wrap.grid(row=0, column=1, sticky="ew", padx=ui.SPACE_MD)
        search_wrap.columnconfigure(1, weight=1)

        tk.Label(
            search_wrap,
            text="🔍",
            bg=ui.SURFACE_ALT,
            fg=ui.MUTED,
            font=ui.ui_font(search_wrap, ui.FONT_SMALL),
        ).grid(row=0, column=0, padx=(0, ui.SPACE_XS))

        self.search_entry = tk.Entry(
            search_wrap,
            font=ui.ui_font(search_wrap, ui.FONT_BODY),
            bg=ui.SURFACE_ALT,
            fg=ui.TEXT,
            insertbackground=ui.TEXT,
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        self.search_entry.grid(row=0, column=1, sticky="ew", pady=3)
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_entry.bind("<Return>", lambda _e: self._run_search())
        self._apply_search_placeholder()

        tk.Button(
            search_wrap,
            text="×",
            command=self._clear_search,
            bg=ui.SURFACE_ALT,
            fg=ui.MUTED,
            activebackground=ui.BG,
            activeforeground=ui.TEXT,
            font=ui.ui_font(search_wrap, ui.FONT_BODY, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=6,
            cursor="hand2",
        ).grid(row=0, column=2)

        ui.create_button(
            search_wrap,
            "Tìm",
            self._run_search,
            variant="primary",
            font_size=ui.FONT_SMALL,
            padx=ui.SPACE_SM,
            pady=3,
        ).grid(row=0, column=3, padx=(ui.SPACE_XS, 0))

        # Right: Admin chip + Logout
        right = tk.Frame(bar, bg=ui.SURFACE)
        right.grid(row=0, column=2, sticky="e", padx=(ui.SPACE_LG, 0))

        self.avatar_label = tk.Label(
            right,
            text="AD",
            bg=ui.TEXT,
            fg=ui.SURFACE,
            font=ui.ui_font(right, ui.FONT_SMALL, "bold"),
            width=3,
            pady=4,
        )
        self.avatar_label.pack(side="left", padx=(0, ui.SPACE_SM))

        self.user_label = tk.Label(
            right,
            text="Admin",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(right, ui.FONT_SMALL, "bold"),
        )
        self.user_label.pack(side="left", padx=(0, ui.SPACE_MD))

        ui.create_button(
            right,
            "Đăng xuất",
            self._logout,
            variant="secondary",
            font_size=ui.FONT_SMALL,
            padx=ui.SPACE_SM,
            pady=4,
        ).pack(side="left")

    def _build_body(self):
        body = tk.Frame(
            self.root_frame,
            bg=ui.BG,
            padx=ui.SPACE_LG,
            pady=ui.SPACE_LG,
        )
        body.pack(fill="both", expand=True)

        # Page header bar
        header = tk.Frame(body, bg=ui.BG)
        header.pack(fill="x", pady=(0, ui.SPACE_MD))
        header.columnconfigure(0, weight=1)

        title_col = tk.Frame(header, bg=ui.BG)
        title_col.grid(row=0, column=0, sticky="w")
        tk.Label(
            title_col,
            text="Quản lý dữ liệu trường đại học nước ngoài",
            bg=ui.BG,
            fg=ui.TEXT,
            font=ui.ui_font(title_col, ui.FONT_TITLE, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            title_col,
            text="Thêm mới, chỉnh sửa hoặc xóa thông tin tuyển sinh quốc tế và điều kiện đầu vào từng ngành",
            bg=ui.BG,
            fg=ui.MUTED,
            font=ui.ui_font(title_col, ui.FONT_SMALL),
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        actions = tk.Frame(header, bg=ui.BG)
        actions.grid(row=0, column=1, sticky="e")

        self.count_badge = tk.Label(
            actions,
            text="Tổng số trường: 0",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(actions, ui.FONT_SMALL, "bold"),
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=ui.SPACE_MD,
            pady=7,
        )
        self.count_badge.pack(side="left", padx=(0, ui.SPACE_SM))

        ui.create_button(
            actions,
            "+ Thêm trường mới",
            self._open_add_modal,
            variant="primary",
            font_size=ui.FONT_SMALL,
            padx=ui.SPACE_MD,
            pady=7,
        ).pack(side="left")

        # Main table card
        self.table_card = ui.create_card(body, padx=0, pady=0)
        self.table_card.pack(fill="both", expand=True)
        self.table_card.columnconfigure(0, weight=1)
        self.table_card.rowconfigure(1, weight=1)

        self._build_table_header()

        self.table_scroll = ui.ScrollableFrame(self.table_card, bg=ui.SURFACE)
        self.table_scroll.grid(row=1, column=0, sticky="nsew")

    def _build_table_header(self):
        header_row = tk.Frame(
            self.table_card, bg=ui.SURFACE_ALT, padx=ui.SPACE_MD, pady=ui.SPACE_SM
        )
        header_row.grid(row=0, column=0, sticky="ew")
        self._configure_table_columns(header_row)

        titles = (
            "TRƯỜNG ĐẠI HỌC",
            "LOẠI HÌNH & XẾP HẠNG",
            "ĐIỀU KIỆN ĐẦU VÀO CHUNG",
            "HỌC PHÍ & HẠN NỘP",
            "DANH SÁCH NGÀNH & ĐIỀU KIỆN ĐẦU VÀO",
            "THAO TÁC",
        )
        for idx, text in enumerate(titles):
            tk.Label(
                header_row,
                text=text,
                bg=ui.SURFACE_ALT,
                fg=ui.MUTED,
                font=ui.ui_font(header_row, 11, "bold"),
                anchor="w" if idx < 5 else "center",
            ).grid(row=0, column=idx, sticky="ew", padx=ui.SPACE_XS)

    @staticmethod
    def _configure_table_columns(frame):
        weights = (
            (0, 22, 200),
            (1, 14, 130),
            (2, 18, 165),
            (3, 14, 125),
            (4, 24, 220),
            (5, 8, 105),
        )
        for col, weight, minsize in weights:
            frame.columnconfigure(
                col, weight=weight, minsize=minsize, uniform="admin_table"
            )

    def _apply_search_placeholder(self):
        if not self.search_entry.get():
            self._search_placeholder_active = True
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, SEARCH_PLACEHOLDER)
            self.search_entry.configure(fg=ui.MUTED)

    def _on_search_focus_in(self, _event=None):
        if self._search_placeholder_active:
            self._search_placeholder_active = False
            self.search_entry.delete(0, tk.END)
            self.search_entry.configure(fg=ui.TEXT)

    def _on_search_focus_out(self, _event=None):
        self._apply_search_placeholder()

    def _get_search_keyword(self):
        if self._search_placeholder_active:
            return ""
        return self.search_entry.get().strip()

    def _clear_search(self):
        self._search_placeholder_active = False
        self.search_entry.delete(0, tk.END)
        self._apply_search_placeholder()
        self._current_keyword = ""
        self._reload_table()

    def _run_search(self):
        self._current_keyword = self._get_search_keyword()
        self._reload_table()

    def refresh(self, **_kwargs):
        """Guard admin access and reload admin header + university table."""
        if not session.is_admin():
            show_page = getattr(self.controller, "show_page", None)
            if callable(show_page):
                show_page("search")
            return

        user = session.current_user or {}
        display_name = user.get("username") or user.get("email") or "Admin"
        self.avatar_label.configure(text=_initials(display_name))
        self.user_label.configure(text=f"{display_name} (Admin)")

        self._reload_table()

    def _reload_table(self):
        if self._current_keyword:
            result = admin_service.search(self._current_keyword) or {}
        else:
            result = admin_service.list_all() or {}

        items = list(result.get("data") or [])
        self.count_badge.configure(text=f"Tổng số trường: {len(items)}")
        self._render_rows(items, result.get("message") or "")

    def _render_rows(self, universities, empty_message=""):
        self._render_generation += 1
        generation = self._render_generation
        self._photo_refs.clear()

        container = self.table_scroll.inner
        for child in container.winfo_children():
            child.destroy()

        if not universities:
            if self._current_keyword:
                msg = empty_message or (
                    f"Không tìm thấy trường nào phù hợp với từ khóa '{self._current_keyword}'."
                )
                ui.EmptyState(
                    container,
                    "Không tìm thấy trường",
                    msg,
                    icon="🔍",
                    icon_bg=ui.INFO_BG,
                    icon_fg=ui.INFO_TEXT,
                    action_text="Xóa tìm kiếm",
                    action_command=self._clear_search,
                ).pack(fill="both", expand=True, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
            else:
                ui.EmptyState(
                    container,
                    "Chưa có dữ liệu trường đại học",
                    "Chưa có dữ liệu trường đại học nào. Bấm '+ Thêm trường mới' để bắt đầu.",
                    icon="🏫",
                    icon_bg=ui.PRIMARY_SOFT,
                    icon_fg=ui.PRIMARY,
                    action_text="+ Thêm trường mới",
                    action_command=self._open_add_modal,
                ).pack(fill="both", expand=True, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
            return

        for uni in universities:
            self._render_school_row(container, uni, generation)

    def _render_school_row(self, parent, uni, generation):
        row = tk.Frame(parent, bg=ui.SURFACE, padx=ui.SPACE_MD, pady=ui.SPACE_MD)
        row.pack(fill="x")
        self._configure_table_columns(row)

        uni_id = uni.get("_id", "")
        name = str(uni.get("name") or "")
        short = str(uni.get("short") or _initials(name))

        # Col 0: Image + Name + Location + Website
        c0 = tk.Frame(row, bg=ui.SURFACE)
        c0.grid(row=0, column=0, sticky="nsew", padx=ui.SPACE_XS)

        thumb = tk.Label(
            c0,
            text=short[:4],
            bg=ui.PRIMARY_SOFT,
            fg=ui.PRIMARY,
            font=ui.ui_font(c0, ui.FONT_SMALL, "bold"),
            width=6,
            height=3,
        )
        thumb.pack(side="left", anchor="n", padx=(0, ui.SPACE_SM))
        image_url = str(uni.get("image_url") or "").strip()
        if image_url:
            self._load_thumbnail_async(thumb, image_url, generation)

        info = tk.Frame(c0, bg=ui.SURFACE)
        info.pack(side="left", fill="x", expand=True)
        tk.Label(
            info,
            text=name,
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(info, ui.FONT_BODY, "bold"),
            anchor="w",
            justify="left",
            wraplength=160,
        ).pack(fill="x")

        sub_parts = [
            uni.get("location") or uni.get("country"),
            uni.get("website"),
        ]
        sub_text = " • ".join(str(p).strip() for p in sub_parts if str(p or "").strip())
        if sub_text:
            tk.Label(
                info,
                text=sub_text,
                bg=ui.SURFACE,
                fg=ui.MUTED,
                font=ui.ui_font(info, 11),
                anchor="w",
                justify="left",
                wraplength=160,
            ).pack(fill="x", pady=(2, 0))

        # Col 1: Type & QS Rank
        c1 = tk.Frame(row, bg=ui.SURFACE)
        c1.grid(row=0, column=1, sticky="nsew", padx=ui.SPACE_XS)
        tk.Label(
            c1,
            text=str(uni.get("type") or "—"),
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(c1, ui.FONT_SMALL, "bold"),
            anchor="w",
            justify="left",
            wraplength=120,
        ).pack(anchor="w")
        qs = uni.get("qs_rank")
        if qs is not None and qs != "":
            ui.TagBadge(c1, f"QS #{qs} Thế giới", variant="warning", font_size=11).pack(
                anchor="w", pady=(ui.SPACE_XS, 0)
            )

        # Col 2: General Admission Requirements
        g = uni.get("general") or {}
        c2 = tk.Frame(row, bg=ui.SURFACE)
        c2.grid(row=0, column=2, sticky="nsew", padx=ui.SPACE_XS)

        gpa_str = utils.fmt_gpa(g.get("gpa_min"))
        ielts_str = utils.fmt_ielts(g.get("ielts_min"))
        tk.Label(
            c2,
            text=f"GPA: >= {gpa_str} • {ielts_str}",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(c2, 12, "bold"),
            anchor="w",
            justify="left",
            wraplength=160,
        ).pack(fill="x")

        sat_val = g.get("sat_min")
        sat_note = str(g.get("sat_note") or "").strip()
        sat_text = utils.fmt_sat(sat_val) if sat_val is not None else "Không yêu cầu"
        if sat_note:
            sat_text = f"{sat_text} ({sat_note})"
        acc_text = utils.fmt_percent(uni.get("acceptance_rate"))
        tk.Label(
            c2,
            text=f"SAT: {sat_text} • Tỷ lệ đỗ: {acc_text}",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(c2, 11),
            anchor="w",
            justify="left",
            wraplength=160,
        ).pack(fill="x", pady=(3, 0))

        # Col 3: Tuition & Deadline
        c3 = tk.Frame(row, bg=ui.SURFACE)
        c3.grid(row=0, column=3, sticky="nsew", padx=ui.SPACE_XS)
        tuition_str = utils.fmt_money(
            g.get("avg_tuition"), uni.get("currency") or "USD"
        )
        tk.Label(
            c3,
            text=f"{tuition_str} / năm" if tuition_str != "—" else "—",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(c3, ui.FONT_SMALL, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            c3,
            text=f"Hạn: {g.get('deadline') or '—'}",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(c3, 11),
            anchor="w",
            justify="left",
            wraplength=120,
        ).pack(anchor="w", pady=(3, 0))

        # Col 4: Majors & Requirements
        c4 = tk.Frame(row, bg=ui.SURFACE)
        c4.grid(row=0, column=4, sticky="nsew", padx=ui.SPACE_XS)
        majors = list(uni.get("majors") or [])
        if not majors:
            tk.Label(
                c4, text="Chưa có ngành", bg=ui.SURFACE, fg=ui.MUTED,
                font=ui.ui_font(c4, 11), anchor="w",
            ).pack(anchor="w")
        else:
            for m in majors:
                m_name = str(m.get("name") or "")
                m_gpa = utils.fmt_gpa(m.get("gpa_min"))
                m_ielts = utils.fmt_ielts(m.get("ielts_min"))
                pill = tk.Label(
                    c4,
                    text=f"{m_name} (GPA {m_gpa} • {m_ielts})",
                    bg=ui.PRIMARY_SOFT,
                    fg=ui.INFO_TEXT,
                    font=ui.ui_font(c4, 11),
                    anchor="w",
                    justify="left",
                    wraplength=215,
                    padx=6,
                    pady=2,
                )
                pill.pack(anchor="w", fill="x", pady=(0, 4))

        # Col 5: Actions (Edit / Delete)
        c5 = tk.Frame(row, bg=ui.SURFACE)
        c5.grid(row=0, column=5, sticky="ne", padx=ui.SPACE_XS)

        tk.Button(
            c5,
            text="Sửa",
            command=lambda uid=uni_id: self._open_edit_modal(uid),
            bg=ui.PRIMARY_SOFT,
            fg=ui.PRIMARY,
            activebackground=ui.INFO_BORDER,
            activeforeground=ui.PRIMARY,
            font=ui.ui_font(c5, 12, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left", padx=(0, ui.SPACE_XS))

        tk.Button(
            c5,
            text="Xóa",
            command=lambda uid=uni_id, uname=name: self._open_delete_modal(uid, uname),
            bg=ui.DANGER_BG,
            fg=ui.DANGER,
            activebackground=ui.DANGER_BORDER,
            activeforeground=ui.DANGER,
            font=ui.ui_font(c5, 12, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        tk.Frame(parent, bg=ui.MUTED_BG, height=1).pack(fill="x")

    def _load_thumbnail_async(self, label, url, generation):
        if urlsplit(url).scheme not in {"http", "https"}:
            return
        if url in self._image_bytes_cache:
            raw = self._image_bytes_cache[url]
            if raw:
                self._apply_thumbnail(label, raw, generation)
            return

        def worker():
            try:
                with urlopen(url, timeout=3) as resp:
                    raw_bytes = resp.read(3 * 1024 * 1024)
            except (OSError, URLError, ValueError):
                raw_bytes = None
            self._image_bytes_cache[url] = raw_bytes
            if raw_bytes:
                self._thumb_queue.put((label, raw_bytes, generation))

        threading.Thread(target=worker, daemon=True).start()

    def _drain_thumbnail_queue(self):
        try:
            while True:
                label, raw_bytes, generation = self._thumb_queue.get_nowait()
                self._apply_thumbnail(label, raw_bytes, generation)
        except queue.Empty:
            pass

        if self.winfo_exists():
            self.after(150, self._drain_thumbnail_queue)

    def _apply_thumbnail(self, label, raw_bytes, generation):
        if generation != self._render_generation or not label.winfo_exists():
            return
        try:
            from PIL import Image, ImageOps, ImageTk

            with Image.open(BytesIO(raw_bytes)) as img:
                fitted = ImageOps.fit(img.convert("RGB"), THUMB_SIZE)
            photo = ImageTk.PhotoImage(fitted, master=label)
        except Exception:
            return
        self._photo_refs.append(photo)
        label.configure(image=photo, text="", width=THUMB_SIZE[0], height=THUMB_SIZE[1])

    def _open_add_modal(self):
        UniversityFormModal(
            self,
            university=None,
            on_saved=self._reload_table,
            on_notify=self._notify,
        )

    def _open_edit_modal(self, uni_id):
        uni = admin_service.get_for_edit(uni_id)
        if uni is None:
            self._notify({
                "ok": False,
                "toast": "error",
                "message": "Không tìm thấy thông tin trường để chỉnh sửa.",
            })
            return
        UniversityFormModal(
            self,
            university=uni,
            on_saved=self._reload_table,
            on_notify=self._notify,
        )

    def _open_delete_modal(self, uni_id, university_name):
        DeleteConfirmModal(
            self,
            university_name=university_name,
            on_confirm=lambda: self._delete_school(uni_id),
        )

    def _delete_school(self, uni_id):
        result = admin_service.delete(uni_id) or {}
        self._notify(result)
        if result.get("ok"):
            updater = getattr(self.controller, "update_compare_badge", None)
            if callable(updater):
                updater()
            self._reload_table()

    def _logout(self):
        logout = getattr(self.controller, "logout", None)
        if callable(logout):
            logout()

    def _notify(self, result):
        notify = getattr(self.controller, "notify", None)
        if callable(notify) and isinstance(result, dict) and result.get("message"):
            notify(result)
