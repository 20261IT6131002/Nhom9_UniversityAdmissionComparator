"""University comparison view owned by P2 (FE-B)."""

import tkinter as tk
from tkinter import ttk

from app.services import compare_service
from app.views.components import p2_common as ui
from app.views.components.compare_chart import CompareChart


QUICK_ADD_PROMPT = "+ Thêm nhanh trường..."
MAX_COMPARE = 3


class ComparePage(ttk.Frame):
    """Side-by-side comparison screen for 2 to 3 universities with bar charts."""

    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self._addable_map = {}

        self.scroll = ui.ScrollableFrame(self, bg=ui.BG)
        self.scroll.pack(fill="both", expand=True)
        self.body = tk.Frame(
            self.scroll.inner,
            bg=ui.BG,
            padx=ui.SPACE_LG,
            pady=ui.SPACE_LG,
        )
        self.body.pack(fill="both", expand=True)

        self._build_header_card()
        self._build_content_area()

    def _build_header_card(self):
        card = ui.create_card(self.body, padx=ui.SPACE_LG, pady=ui.SPACE_LG)
        card.pack(fill="x", pady=(0, ui.SPACE_MD))

        tk.Label(
            card,
            text="So sánh thông tin đầu vào các trường",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(card, ui.FONT_TITLE, "bold"),
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            card,
            text="Chọn từ 2 đến 3 trường để đối chiếu toàn diện & xem biểu đồ cột trực quan",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(card, ui.FONT_SMALL),
            anchor="w",
        ).pack(fill="x", pady=(ui.SPACE_XS, ui.SPACE_MD))

        controls = tk.Frame(card, bg=ui.SURFACE)
        controls.pack(fill="x")

        tk.Label(
            controls,
            text="Ngành đối chiếu:",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(controls, ui.FONT_SMALL, "bold"),
        ).pack(side="left", padx=(0, ui.SPACE_SM))

        self.major_var = tk.StringVar(master=self)
        self.major_combo = ttk.Combobox(
            controls,
            textvariable=self.major_var,
            state="readonly",
            width=28,
            font=ui.ui_font(controls, ui.FONT_BODY),
        )
        self.major_combo.pack(side="left", padx=(0, ui.SPACE_MD))
        self.major_combo.bind("<<ComboboxSelected>>", self._on_major_changed)

        self.quick_add_var = tk.StringVar(master=self, value=QUICK_ADD_PROMPT)
        self.quick_add_combo = ttk.Combobox(
            controls,
            textvariable=self.quick_add_var,
            state="readonly",
            width=30,
            font=ui.ui_font(controls, ui.FONT_BODY),
        )
        self.quick_add_combo.pack(side="left", padx=(0, ui.SPACE_MD))
        self.quick_add_combo.bind("<<ComboboxSelected>>", self._on_quick_add)

        self.clear_btn = tk.Button(
            controls,
            text="Xóa tất cả",
            command=self._clear_all,
            bg=ui.SURFACE,
            fg=ui.DANGER,
            activebackground=ui.DANGER_BG,
            activeforeground=ui.DANGER,
            disabledforeground=ui.MUTED,
            font=ui.ui_font(controls, ui.FONT_SMALL, "bold"),
            relief="solid",
            bd=1,
            highlightbackground=ui.DANGER_BORDER,
            highlightthickness=0,
            padx=ui.SPACE_MD,
            pady=6,
            cursor="hand2",
        )
        self.clear_btn.pack(side="left")

    def _build_content_area(self):
        self.content_area = tk.Frame(self.body, bg=ui.BG)
        self.content_area.pack(fill="both", expand=True)

        self.empty_container = tk.Frame(self.content_area, bg=ui.BG)

        self.split_frame = tk.Frame(self.content_area, bg=ui.BG)
        self.split_frame.columnconfigure(0, weight=13, uniform="compare_cols")
        self.split_frame.columnconfigure(1, weight=7, uniform="compare_cols")
        self.split_frame.rowconfigure(0, weight=1)

        self.table_card = ui.create_card(self.split_frame, padx=0, pady=0)
        self.table_card.grid(
            row=0, column=0, sticky="nsew", padx=(0, ui.SPACE_MD)
        )

        # Single reusable CompareChart instance to avoid recreating matplotlib Figures.
        self.chart = CompareChart(
            self.split_frame, on_metric_change=self._on_metric_changed
        )
        self.chart.grid(row=0, column=1, sticky="nsew")

    def refresh(self, **_kwargs):
        """Reload controls, comparison table, bar chart, and commentary."""
        self._load_controls()
        self._render_content()

    def _load_controls(self):
        majors = list(compare_service.common_majors() or [])
        current_major = self.major_var.get()
        self.major_combo.configure(values=majors)
        if not majors:
            self.major_var.set("")
            self.major_combo.configure(state="disabled")
        else:
            self.major_combo.configure(state="readonly")
            if current_major in majors:
                self.major_var.set(current_major)
            else:
                self.major_var.set(majors[0])

        selected_count = compare_service.count()
        options = list(compare_service.addable_options() or [])
        self._addable_map = {name: uni_id for uni_id, name in options}
        self.quick_add_combo.configure(values=[name for _, name in options])
        self.quick_add_var.set(QUICK_ADD_PROMPT)

        if selected_count >= MAX_COMPARE or not options:
            self.quick_add_combo.configure(state="disabled")
        else:
            self.quick_add_combo.configure(state="readonly")

        self.clear_btn.configure(
            state="normal" if selected_count > 0 else "disabled"
        )

    def _render_content(self):
        major_name = self.major_var.get()
        table_data = compare_service.build_table(major_name) or {}

        if table_data.get("state") != "ok":
            self.split_frame.pack_forget()
            self._show_need_more(table_data.get("message"))
            return

        self.empty_container.pack_forget()
        if not self.split_frame.winfo_manager():
            self.split_frame.pack(fill="both", expand=True)

        self._render_table(table_data)
        self._render_chart(major_name)

    def _show_need_more(self, message):
        for child in self.empty_container.winfo_children():
            child.destroy()

        text = str(message or "").strip() or (
            "Vui lòng chọn ít nhất 2 trường (tối đa 3 trường) để bắt đầu so sánh và xem biểu đồ."
        )
        ui.EmptyState(
            self.empty_container,
            "Chưa đủ trường để so sánh",
            text,
            icon="⚖",
            icon_bg=ui.WARNING_BG,
            icon_fg=ui.WARNING_TEXT,
            action_text="Tìm & thêm trường",
            action_command=self._go_to_search,
        ).pack(fill="both", expand=True)

        if not self.empty_container.winfo_manager():
            self.empty_container.pack(fill="both", expand=True)

    def _render_table(self, table_data):
        for child in self.table_card.winfo_children():
            child.destroy()

        columns = list(table_data.get("columns") or [])
        sections = list(table_data.get("sections") or [])
        col_count = 1 + len(columns)

        grid = tk.Frame(self.table_card, bg=ui.SURFACE)
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=4, minsize=185)
        for idx in range(1, col_count):
            grid.columnconfigure(idx, weight=5, minsize=160, uniform="school_cols")

        # Table header row
        tk.Label(
            grid,
            text="TIÊU CHÍ ĐỐI CHIẾU",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(grid, ui.FONT_SMALL, "bold"),
            anchor="w",
            padx=ui.SPACE_MD,
            pady=ui.SPACE_MD,
        ).grid(row=0, column=0, sticky="nsew")

        for idx, col in enumerate(columns, start=1):
            cell = tk.Frame(grid, bg=ui.SURFACE, padx=ui.SPACE_MD, pady=ui.SPACE_MD)
            cell.grid(row=0, column=idx, sticky="nsew")
            cell.columnconfigure(0, weight=1)

            uni_id = col.get("uni_id", "")
            tk.Label(
                cell,
                text=str(col.get("name") or ""),
                bg=ui.SURFACE,
                fg=ui.TEXT,
                font=ui.ui_font(cell, ui.FONT_BODY, "bold"),
                anchor="w",
                justify="left",
                wraplength=170,
            ).grid(row=0, column=0, sticky="w")

            tk.Button(
                cell,
                text="×",
                command=lambda uid=uni_id: self._remove_school(uid),
                bg=ui.SURFACE,
                fg=ui.MUTED,
                activebackground=ui.DANGER_BG,
                activeforeground=ui.DANGER,
                font=ui.ui_font(cell, ui.FONT_SUBTITLE, "bold"),
                relief="flat",
                bd=0,
                highlightthickness=0,
                padx=6,
                pady=0,
                cursor="hand2",
            ).grid(row=0, column=1, sticky="ne")

            tk.Label(
                cell,
                text=str(col.get("country") or ""),
                bg=ui.SURFACE,
                fg=ui.MUTED,
                font=ui.ui_font(cell, ui.FONT_SMALL),
                anchor="w",
            ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 0))

        row_idx = 1
        tk.Frame(grid, bg=ui.BORDER, height=1).grid(
            row=row_idx, column=0, columnspan=col_count, sticky="ew"
        )
        row_idx += 1

        if not sections:
            tk.Label(
                grid,
                text="Đang chờ dữ liệu chi tiết bảng so sánh.",
                bg=ui.SURFACE,
                fg=ui.MUTED,
                font=ui.ui_font(grid, ui.FONT_BODY),
                pady=ui.SPACE_XL,
            ).grid(row=row_idx, column=0, columnspan=col_count, sticky="nsew")
            return

        for section in sections:
            title = str(section.get("title") or "").strip()
            if title:
                banner = tk.Frame(
                    grid,
                    bg=ui.SURFACE_ALT,
                    padx=ui.SPACE_MD,
                    pady=ui.SPACE_SM,
                )
                banner.grid(
                    row=row_idx, column=0, columnspan=col_count, sticky="ew"
                )
                tk.Label(
                    banner,
                    text=title,
                    bg=ui.SURFACE_ALT,
                    fg=ui.PRIMARY,
                    font=ui.ui_font(banner, ui.FONT_SMALL, "bold"),
                    anchor="w",
                ).pack(fill="x")
                row_idx += 1

            for row in section.get("rows") or []:
                tk.Label(
                    grid,
                    text=str(row.get("label") or ""),
                    bg=ui.SURFACE,
                    fg=ui.MUTED,
                    font=ui.ui_font(grid, ui.FONT_SMALL),
                    anchor="w",
                    justify="left",
                    wraplength=175,
                    padx=ui.SPACE_MD,
                    pady=ui.SPACE_MD,
                ).grid(row=row_idx, column=0, sticky="nsew")

                cells = list(row.get("cells") or [])
                for c_idx in range(len(columns)):
                    cell_data = cells[c_idx] if c_idx < len(cells) else {}
                    self._render_cell(grid, row_idx, c_idx + 1, cell_data)

                row_idx += 1
                tk.Frame(grid, bg=ui.MUTED_BG, height=1).grid(
                    row=row_idx, column=0, columnspan=col_count, sticky="ew"
                )
                row_idx += 1

    def _render_cell(self, parent, row_idx, col_idx, cell_data):
        holder = tk.Frame(
            parent,
            bg=ui.SURFACE,
            padx=ui.SPACE_MD,
            pady=ui.SPACE_SM,
        )
        holder.grid(row=row_idx, column=col_idx, sticky="nsew")

        text = str((cell_data or {}).get("text") or "—").strip()
        is_star = bool((cell_data or {}).get("star"))
        tag = str((cell_data or {}).get("tag") or "").strip()

        if is_star:
            parts = [text]
            if tag:
                parts.append(tag)
            parts.append("★")
            ui.TagBadge(holder, " ".join(parts), variant="success").pack(
                anchor="w"
            )
        elif text == "Không đào tạo":
            ui.TagBadge(holder, text, variant="muted").pack(anchor="w")
        else:
            tk.Label(
                holder,
                text=text,
                bg=ui.SURFACE,
                fg=ui.TEXT,
                font=ui.ui_font(holder, ui.FONT_SMALL, "bold" if "$" in text or "/" in text else "normal"),
                anchor="w",
                justify="left",
                wraplength=170,
            ).pack(anchor="w")

    def _render_chart(self, major_name):
        metric = self.chart.active_metric
        chart_data = compare_service.build_chart_data(metric, major_name) or {}
        comment = compare_service.build_comment(metric, major_name) or ""
        self.chart.update_chart(chart_data, comment)

    def _on_major_changed(self, _event=None):
        self._render_content()

    def _on_metric_changed(self, _metric):
        self._render_chart(self.major_var.get())

    def _on_quick_add(self, _event=None):
        selected_name = self.quick_add_var.get()
        uni_id = self._addable_map.get(selected_name)
        self.quick_add_var.set(QUICK_ADD_PROMPT)
        if not uni_id:
            return
        result = compare_service.add(uni_id)
        self._notify(result)
        self._update_badge()
        self.refresh()

    def _remove_school(self, uni_id):
        if not uni_id:
            return
        result = compare_service.remove(uni_id)
        self._notify(result)
        self._update_badge()
        self.refresh()

    def _clear_all(self):
        result = compare_service.clear()
        self._notify(result)
        self._update_badge()
        self.refresh()

    def _go_to_search(self):
        show_page = getattr(self.controller, "show_page", None)
        if callable(show_page):
            show_page("search")

    def _notify(self, result):
        notify = getattr(self.controller, "notify", None)
        if callable(notify) and isinstance(result, dict) and result.get("message"):
            notify(result)

    def _update_badge(self):
        updater = getattr(self.controller, "update_compare_badge", None)
        if callable(updater):
            updater()
