"""Matplotlib bar chart widget with 3 metric tabs for ComparePage (owned by P2)."""

import tkinter as tk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from app.views.components import p2_common as ui


METRICS = (
    ("gpa", "GPA"),
    ("ielts", "IELTS"),
    ("tuition", "Học phí"),
)


def _format_bar_value(value, metric, unit=""):
    """Format a numeric bar value cleanly for display above each column."""
    if metric == "tuition" or "$" in str(unit):
        return f"${value:,.0f}"
    if float(value).is_integer():
        return f"{int(value)}"
    return f"{value:.2f}".rstrip("0").rstrip(".")


class CompareChart(tk.Frame):
    """Embedded matplotlib bar chart with GPA / IELTS / Tuition tabs and comment box."""

    def __init__(self, master, on_metric_change=None):
        super().__init__(
            master,
            bg=ui.SURFACE,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=ui.SPACE_LG,
            pady=ui.SPACE_LG,
        )
        self.on_metric_change = on_metric_change
        self.active_metric = "gpa"
        self._tab_buttons = {}

        self._build_header()
        self._build_subtitle()
        self._build_canvas()
        self._build_missing_note()
        self._build_comment_box()
        self._refresh_tab_styles()

    def _build_header(self):
        header = tk.Frame(self, bg=ui.SURFACE)
        header.pack(fill="x", pady=(0, ui.SPACE_SM))
        header.columnconfigure(0, weight=1)

        title_wrap = tk.Frame(header, bg=ui.SURFACE)
        title_wrap.grid(row=0, column=0, sticky="w")
        tk.Label(
            title_wrap,
            text="📊",
            bg=ui.PRIMARY_SOFT,
            fg=ui.PRIMARY,
            font=ui.ui_font(title_wrap, ui.FONT_BODY, "bold"),
            padx=6,
            pady=3,
        ).pack(side="left", padx=(0, ui.SPACE_SM))
        tk.Label(
            title_wrap,
            text="Biểu đồ trực quan",
            bg=ui.SURFACE,
            fg=ui.TEXT,
            font=ui.ui_font(title_wrap, ui.FONT_SUBTITLE, "bold"),
            anchor="w",
        ).pack(side="left")

        tabs_bar = tk.Frame(
            header,
            bg=ui.MUTED_BG,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=3,
            pady=3,
        )
        tabs_bar.grid(row=0, column=1, sticky="e")

        for metric, label in METRICS:
            btn = tk.Button(
                tabs_bar,
                text=label,
                command=lambda m=metric: self.select_metric(m),
                font=ui.ui_font(tabs_bar, ui.FONT_SMALL, "bold"),
                relief="flat",
                bd=0,
                highlightthickness=0,
                padx=10,
                pady=4,
                cursor="hand2",
            )
            btn.pack(side="left", padx=1)
            self._tab_buttons[metric] = btn

    def _build_subtitle(self):
        self.subtitle_label = tk.Label(
            self,
            text="",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(self, ui.FONT_SMALL),
            justify="left",
            anchor="w",
            wraplength=320,
        )
        self.subtitle_label.pack(fill="x", pady=(0, ui.SPACE_SM))

    def _build_canvas(self):
        chart_frame = tk.Frame(self, bg=ui.SURFACE)
        chart_frame.pack(fill="both", expand=True)

        # Single reusable Figure/Axes — never recreate on tab or major switches.
        self.figure = Figure(figsize=(4.4, 3.0), dpi=100, facecolor=ui.SURFACE)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.configure(bg=ui.SURFACE, highlightthickness=0, bd=0)
        self.canvas_widget.pack(fill="both", expand=True)

    def _build_missing_note(self):
        self.missing_label = tk.Label(
            self,
            text="",
            bg=ui.SURFACE,
            fg=ui.MUTED,
            font=ui.ui_font(self, ui.FONT_SMALL),
            justify="left",
            anchor="w",
            wraplength=320,
        )
        self.missing_label.pack(fill="x", pady=(ui.SPACE_XS, 0))
        self.missing_label.pack_forget()

    def _build_comment_box(self):
        self.comment_box = tk.Frame(
            self,
            bg=ui.SURFACE_ALT,
            highlightbackground=ui.BORDER,
            highlightcolor=ui.BORDER,
            highlightthickness=1,
            padx=ui.SPACE_MD,
            pady=ui.SPACE_SM,
        )
        self.comment_box.pack(fill="x", pady=(ui.SPACE_MD, 0))

        self.comment_label = tk.Label(
            self.comment_box,
            text="",
            bg=ui.SURFACE_ALT,
            fg=ui.TEXT,
            font=ui.ui_font(self.comment_box, ui.FONT_SMALL),
            justify="left",
            anchor="w",
            wraplength=320,
        )
        self.comment_label.pack(fill="x")
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        wrap = max(200, event.width - ui.SPACE_XL * 2)
        self.subtitle_label.configure(wraplength=wrap)
        self.missing_label.configure(wraplength=wrap)
        self.comment_label.configure(wraplength=max(180, wrap - ui.SPACE_LG))

    def _refresh_tab_styles(self):
        for metric, btn in self._tab_buttons.items():
            if metric == self.active_metric:
                btn.configure(
                    bg=ui.SURFACE,
                    fg=ui.PRIMARY,
                    activebackground=ui.SURFACE,
                    activeforeground=ui.PRIMARY,
                )
            else:
                btn.configure(
                    bg=ui.MUTED_BG,
                    fg=ui.MUTED,
                    activebackground=ui.BG,
                    activeforeground=ui.TEXT,
                )

    def select_metric(self, metric):
        """Switch active tab and notify parent to fetch updated chart data."""
        if metric not in self._tab_buttons or metric == self.active_metric:
            return
        self.active_metric = metric
        self._refresh_tab_styles()
        if callable(self.on_metric_change):
            self.on_metric_change(metric)

    def update_chart(self, chart_data, comment_text=""):
        """Redraw the existing matplotlib Axes with new chart_data and comment."""
        data = chart_data if isinstance(chart_data, dict) else {}
        title = str(data.get("title") or "").strip()
        raw_labels = list(data.get("labels") or [])
        raw_values = list(data.get("values") or [])
        unit = str(data.get("unit") or "").strip()
        best_index = data.get("best_index", -1)
        missing = [str(item).strip() for item in (data.get("missing") or []) if str(item).strip()]

        self.subtitle_label.configure(text=title)

        labels = []
        values = []
        best_positions = set()
        if isinstance(best_index, (list, tuple, set)):
            raw_best = set(best_index)
        elif isinstance(best_index, int) and best_index >= 0:
            raw_best = {best_index}
        else:
            raw_best = set()

        for idx, (lbl, val) in enumerate(zip(raw_labels, raw_values)):
            try:
                num = float(val)
            except (TypeError, ValueError):
                continue
            if idx in raw_best:
                best_positions.add(len(values))
            labels.append(str(lbl))
            values.append(num)

        self.ax.clear()
        self.ax.set_facecolor(ui.SURFACE)

        if labels and values:
            colors = [
                ui.SUCCESS if i in best_positions else ui.PRIMARY
                for i in range(len(values))
            ]
            x_pos = list(range(len(labels)))
            bar_width = 0.42 if len(labels) <= 2 else 0.5
            bars = self.ax.bar(x_pos, values, width=bar_width, color=colors, zorder=3)

            max_val = max(values)
            upper = max_val * 1.22 if max_val > 0 else 1.0
            self.ax.set_ylim(0, upper)
            self.ax.set_xticks(x_pos)
            self.ax.set_xticklabels(labels, fontsize=9.5, fontfamily="Segoe UI", color=ui.TEXT)
            self.ax.tick_params(axis="x", length=0, pad=6)
            self.ax.tick_params(axis="y", left=False, labelleft=False)
            self.ax.yaxis.grid(True, linestyle="--", alpha=0.35, color=ui.BORDER, zorder=0)

            for spine in ("top", "right", "left"):
                self.ax.spines[spine].set_visible(False)
            self.ax.spines["bottom"].set_color(ui.BORDER)

            for bar, val in zip(bars, values):
                text = _format_bar_value(val, self.active_metric, unit)
                self.ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + upper * 0.03,
                    text,
                    ha="center",
                    va="bottom",
                    fontsize=9.5,
                    fontfamily="Segoe UI",
                    fontweight="bold",
                    color=ui.TEXT,
                )
        else:
            self.ax.axis("off")
            self.ax.text(
                0.5,
                0.5,
                "Chưa có dữ liệu biểu đồ cho tiêu chí này.",
                ha="center",
                va="center",
                fontsize=9.5,
                fontfamily="Segoe UI",
                color=ui.MUTED,
                transform=self.ax.transAxes,
            )

        self.figure.tight_layout(pad=1.0)
        self.canvas.draw_idle()

        if missing:
            note_lines = "\n".join(f"• {item}" for item in missing)
            self.missing_label.configure(text=f"Ghi chú:\n{note_lines}")
            self.missing_label.pack(fill="x", pady=(ui.SPACE_XS, 0), before=self.comment_box)
        else:
            self.missing_label.pack_forget()

        comment = str(comment_text or "").strip()
        if comment:
            self.comment_label.configure(text=f"💡 Nhận xét: {comment}")
            self.comment_box.pack(fill="x", pady=(ui.SPACE_MD, 0))
        else:
            self.comment_box.pack_forget()
