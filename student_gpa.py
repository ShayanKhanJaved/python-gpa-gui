#!/usr/bin/env python3
"""
Student GPA Calculator & Progress Tracker
Pure black theme · Marks-based GPA · Colorful charts
"""

import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
matplotlib.rcParams["font.family"] = ["DejaVu Sans", "sans-serif"]
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

# ── Appearance ─────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Pure black + white theme
BG          = "#000000"
CARD        = "#0a0a0a"
CARD_ALT    = "#111111"
INPUT_BG    = "#141414"
BORDER      = "#1e1e1e"
BORDER_LT   = "#2a2a2a"
SEPARATOR   = "#1a1a1a"
TEXT         = "#ffffff"
TEXT_DIM     = "#999999"
TEXT_MUTED   = "#555555"
ACCENT       = "#ffffff"
DANGER       = "#ff453a"

# Vivid course colors — each course gets its own
COURSE_COLORS = [
    "#ff5757",  # red
    "#5ce1e6",  # cyan
    "#7b61ff",  # purple
    "#ffde59",  # yellow
    "#ff914d",  # orange
    "#00bf63",  # green
    "#ff66c4",  # pink
    "#5271ff",  # blue
    "#cb6ce6",  # lavender
    "#38b6ff",  # sky blue
    "#ff5757",  # coral
    "#8c52ff",  # violet
    "#00c2cb",  # teal
    "#ffa726",  # amber
    "#66bb6a",  # mint
]


def pct_to_gpa(percentage):
    """Convert percentage to GPA on 4.0 scale."""
    if percentage >= 93: return 4.0
    if percentage >= 90: return 3.7
    if percentage >= 87: return 3.3
    if percentage >= 83: return 3.0
    if percentage >= 80: return 2.7
    if percentage >= 77: return 2.3
    if percentage >= 73: return 2.0
    if percentage >= 70: return 1.7
    if percentage >= 67: return 1.3
    if percentage >= 63: return 1.0
    if percentage >= 60: return 0.7
    return 0.0


def pct_to_letter(percentage):
    """Convert percentage to letter grade."""
    if percentage >= 93: return "A"
    if percentage >= 90: return "A-"
    if percentage >= 87: return "B+"
    if percentage >= 83: return "B"
    if percentage >= 80: return "B-"
    if percentage >= 77: return "C+"
    if percentage >= 73: return "C"
    if percentage >= 70: return "C-"
    if percentage >= 67: return "D+"
    if percentage >= 63: return "D"
    if percentage >= 60: return "D-"
    return "F"


def gpa_color(gpa):
    """Color based on GPA value."""
    if gpa >= 3.5: return "#00bf63"
    if gpa >= 2.5: return "#5ce1e6"
    if gpa >= 1.5: return "#ffde59"
    return "#ff5757"


# ═══════════════════════════════════════════════════════════════════
class StudentGPA(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GPA Tracker")
        self.geometry("1300x820")
        self.minsize(1100, 700)
        self.configure(fg_color=BG)

        self.courses = []  # {name, obtained, max_marks, percentage, gpa, letter}
        self._build_ui()
        self._refresh()

    # ── Build ──────────────────────────────────────────────────────
    def _build_ui(self):
        self.grid_columnconfigure(0, weight=0, minsize=360)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ── SIDEBAR ───────────────────────────────────────────────
        sidebar = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0,
                               border_width=0)
        sidebar.grid(row=0, column=0, sticky="nsew")

        # Right-edge separator line
        sep_line = ctk.CTkFrame(sidebar, fg_color=BORDER_LT, width=1)
        sep_line.place(relx=1.0, rely=0, relheight=1, anchor="ne")

        # Title
        ctk.CTkLabel(sidebar, text="GPA Tracker",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXT).pack(anchor="w", padx=24, pady=(28, 0))
        ctk.CTkLabel(sidebar, text="Enter your marks to calculate GPA",
                     font=ctk.CTkFont(size=12),
                     text_color=TEXT_MUTED).pack(anchor="w", padx=24, pady=(2, 0))

        # ── Input Form ────────────────────────────────────────────
        form = ctk.CTkFrame(sidebar, fg_color="transparent")
        form.pack(fill="x", padx=24, pady=(20, 0))

        # Course name
        ctk.CTkLabel(form, text="COURSE NAME",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w")
        self.name_var = ctk.StringVar()
        ctk.CTkEntry(form, textvariable=self.name_var,
                     placeholder_text="e.g. Mathematics",
                     height=40, corner_radius=8,
                     fg_color=INPUT_BG, border_color=BORDER,
                     border_width=1, text_color=TEXT,
                     placeholder_text_color=TEXT_MUTED,
                     font=ctk.CTkFont(size=13)).pack(fill="x", pady=(4, 0))

        # Marks row
        marks_row = ctk.CTkFrame(form, fg_color="transparent")
        marks_row.pack(fill="x", pady=(14, 0))
        marks_row.grid_columnconfigure(0, weight=1)
        marks_row.grid_columnconfigure(1, weight=0)  # separator
        marks_row.grid_columnconfigure(2, weight=1)

        # Obtained marks
        left_col = ctk.CTkFrame(marks_row, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(left_col, text="OBTAINED MARKS",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w")
        self.obtained_var = ctk.StringVar()
        ctk.CTkEntry(left_col, textvariable=self.obtained_var,
                     placeholder_text="e.g. 85",
                     height=40, corner_radius=8,
                     fg_color=INPUT_BG, border_color=BORDER,
                     border_width=1, text_color=TEXT,
                     placeholder_text_color=TEXT_MUTED,
                     font=ctk.CTkFont(size=13)).pack(fill="x", pady=(4, 0))

        # Slash label
        ctk.CTkLabel(marks_row, text="/",
                     font=ctk.CTkFont(size=24, weight="bold"),
                     text_color=TEXT_MUTED).grid(row=0, column=1, padx=4, pady=(18, 0))

        # Max marks
        right_col = ctk.CTkFrame(marks_row, fg_color="transparent")
        right_col.grid(row=0, column=2, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(right_col, text="MAX MARKS",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=TEXT_MUTED).pack(anchor="w")
        self.max_var = ctk.StringVar(value="100")
        ctk.CTkEntry(right_col, textvariable=self.max_var,
                     placeholder_text="e.g. 100",
                     height=40, corner_radius=8,
                     fg_color=INPUT_BG, border_color=BORDER,
                     border_width=1, text_color=TEXT,
                     placeholder_text_color=TEXT_MUTED,
                     font=ctk.CTkFont(size=13)).pack(fill="x", pady=(4, 0))

        # Add button
        ctk.CTkButton(form, text="Add Course", height=42, corner_radius=8,
                      fg_color=TEXT, hover_color="#cccccc",
                      text_color=BG,
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=self._add_course).pack(fill="x", pady=(16, 0))

        # ── Separator ─────────────────────────────────────────────
        ctk.CTkFrame(sidebar, fg_color=SEPARATOR, height=1).pack(
            fill="x", padx=24, pady=(18, 0))

        # Course list header
        list_hdr = ctk.CTkFrame(sidebar, fg_color="transparent")
        list_hdr.pack(fill="x", padx=24, pady=(14, 0))
        ctk.CTkLabel(list_hdr, text="COURSES",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=TEXT_MUTED).pack(side="left")
        self.count_lbl = ctk.CTkLabel(list_hdr, text="0",
                                      font=ctk.CTkFont(size=10),
                                      text_color=TEXT_MUTED)
        self.count_lbl.pack(side="right")

        # Clear all
        ctk.CTkButton(sidebar, text="Clear All", height=34, corner_radius=8,
                      fg_color="transparent", hover_color=CARD_ALT,
                      border_width=1, border_color=BORDER,
                      text_color=DANGER,
                      font=ctk.CTkFont(size=12),
                      command=self._clear_all).pack(side="bottom", fill="x", padx=24, pady=(0, 20))

        # Course list
        self.course_list = ctk.CTkScrollableFrame(
            sidebar, fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=BORDER_LT)
        self.course_list.pack(side="top", fill="both", expand=True, padx=18, pady=(6, 8))

        # ── MAIN CONTENT ──────────────────────────────────────────
        content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_rowconfigure(1, weight=1)
        content.grid_columnconfigure(0, weight=1)

        # ── Stat Cards ────────────────────────────────────────────
        stats = ctk.CTkFrame(content, fg_color="transparent")
        stats.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        stats.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.stat_w = {}
        defs = [
            ("gpa",       "Cumulative GPA",   "0.00"),
            ("courses",   "Courses",          "0"),
            ("avg_pct",   "Average %",        "0 %"),
            ("highest",   "Highest GPA",      "—"),
        ]
        for i, (key, title, default) in enumerate(defs):
            card = ctk.CTkFrame(stats, fg_color=CARD, corner_radius=14,
                                border_width=1, border_color=BORDER)
            card.grid(row=0, column=i, sticky="nsew", padx=5, pady=4, ipady=6)

            val = ctk.CTkLabel(card, text=default,
                               font=ctk.CTkFont(size=30, weight="bold"),
                               text_color=TEXT)
            val.pack(pady=(16, 0))

            ctk.CTkLabel(card, text=title,
                         font=ctk.CTkFont(size=11),
                         text_color=TEXT_DIM).pack(pady=(2, 14))

            self.stat_w[key] = val

        # ── Charts (scrollable, stacked vertically) ─────────────
        self.chart_scroll = ctk.CTkScrollableFrame(
            content, fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=BORDER_LT)
        self.chart_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(12, 20))

        # We'll create chart widgets dynamically in _refresh_charts
        self.chart_canvases = []

    # ── Actions ────────────────────────────────────────────────────
    def _add_course(self):
        name = self.name_var.get().strip()
        if not name:
            name = f"Course {len(self.courses) + 1}"

        # Check for duplicates
        if any(c["name"].lower() == name.lower() for c in self.courses):
            self._toast("Course already exists!")
            return

        try:
            obtained = float(self.obtained_var.get())
            max_marks = float(self.max_var.get())
            if max_marks <= 0:
                raise ValueError("Max marks must be positive")
            if obtained < 0 or obtained > max_marks:
                raise ValueError("Obtained marks out of range")
        except ValueError:
            self._toast("Enter valid marks (obtained ≤ max)")
            return

        pct = (obtained / max_marks) * 100
        gpa = pct_to_gpa(pct)
        letter = pct_to_letter(pct)

        self.courses.append({
            "name": name,
            "obtained": obtained,
            "max_marks": max_marks,
            "percentage": pct,
            "gpa": gpa,
            "letter": letter,
        })

        self.name_var.set("")
        self.obtained_var.set("")
        self.max_var.set("100")
        self._refresh()

    def _remove_course(self, idx):
        if 0 <= idx < len(self.courses):
            self.courses.pop(idx)
            self._refresh()

    def _clear_all(self):
        self.courses.clear()
        self._refresh()

    def _toast(self, msg):
        t = ctk.CTkToplevel(self)
        t.overrideredirect(True)
        t.configure(fg_color=BG)
        t.attributes("-topmost", True)
        x = self.winfo_x() + self.winfo_width() // 2 - 160
        y = self.winfo_y() + 50
        t.geometry(f"320x44+{x}+{y}")
        fr = ctk.CTkFrame(t, fg_color=CARD_ALT, corner_radius=10,
                          border_width=1, border_color=BORDER)
        fr.pack(fill="both", expand=True, padx=2, pady=2)
        ctk.CTkLabel(fr, text=f"⚠  {msg}", text_color="#ffde59",
                     font=ctk.CTkFont(size=12)).pack(expand=True)
        t.after(2500, t.destroy)

    # ── Refresh ────────────────────────────────────────────────────
    def _refresh(self):
        self._refresh_list()
        self._refresh_stats()
        self._refresh_charts()

    def _refresh_list(self):
        for w in self.course_list.winfo_children():
            w.destroy()
        self.count_lbl.configure(text=str(len(self.courses)))

        if not self.courses:
            ctk.CTkLabel(self.course_list,
                         text="No courses added yet",
                         text_color=TEXT_MUTED,
                         font=ctk.CTkFont(size=12, slant="italic")).pack(pady=40)
            return

        for i, c in enumerate(self.courses):
            color = COURSE_COLORS[i % len(COURSE_COLORS)]
            row = ctk.CTkFrame(self.course_list, fg_color=CARD_ALT,
                               corner_radius=8, height=50)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            # Color dot
            ctk.CTkFrame(row, fg_color=color, width=8, height=8,
                         corner_radius=4).pack(side="left", padx=(10, 0))

            # Course info
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", padx=(8, 0), fill="y", expand=False)

            ctk.CTkLabel(info, text=c["name"],
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=TEXT).pack(anchor="w", pady=(6, 0))

            detail = f"{c['obtained']:.0f}/{c['max_marks']:.0f}  ·  {c['percentage']:.1f}%  ·  {c['letter']}"
            ctk.CTkLabel(info, text=detail,
                         font=ctk.CTkFont(size=10),
                         text_color=TEXT_DIM).pack(anchor="w")

            # GPA badge
            gpa_fr = ctk.CTkFrame(row, fg_color="transparent")
            gpa_fr.pack(side="right", padx=(0, 8))
            ctk.CTkLabel(gpa_fr, text=f"{c['gpa']:.1f}",
                         font=ctk.CTkFont(size=14, weight="bold"),
                         text_color=color).pack(side="right", padx=(0, 4))

            # Remove
            ctk.CTkButton(row, text="✕", width=24, height=24, corner_radius=12,
                          fg_color="transparent", hover_color=CARD,
                          text_color=TEXT_MUTED,
                          font=ctk.CTkFont(size=11),
                          command=lambda x=i: self._remove_course(x)).pack(
                              side="right", padx=(0, 2))

        # Bottom spacer to ensure full scrolling past the last course
        spacer = ctk.CTkLabel(self.course_list, text="", height=60)
        spacer.pack(fill="x")

    def _refresh_stats(self):
        if not self.courses:
            self.stat_w["gpa"].configure(text="0.00", text_color=TEXT)
            self.stat_w["courses"].configure(text="0")
            self.stat_w["avg_pct"].configure(text="0 %")
            self.stat_w["highest"].configure(text="—")
            return

        avg_gpa = sum(c["gpa"] for c in self.courses) / len(self.courses)
        avg_pct = sum(c["percentage"] for c in self.courses) / len(self.courses)
        highest = max(c["gpa"] for c in self.courses)

        self.stat_w["gpa"].configure(text=f"{avg_gpa:.2f}",
                                     text_color=gpa_color(avg_gpa))
        self.stat_w["courses"].configure(text=str(len(self.courses)))
        self.stat_w["avg_pct"].configure(text=f"{avg_pct:.1f} %")
        self.stat_w["highest"].configure(text=f"{highest:.2f}")

    # ── Chart Helpers ──────────────────────────────────────────────
    def _make_chart_card(self, title, fig_height=3.2):
        """Create a card frame with a title and a matplotlib figure inside."""
        card = ctk.CTkFrame(self.chart_scroll, fg_color=CARD, corner_radius=12,
                            border_width=1, border_color=BORDER)
        card.pack(fill="x", pady=(0, 10))

        # Title bar
        hdr = ctk.CTkFrame(card, fg_color="transparent", height=36)
        hdr.pack(fill="x", padx=20, pady=(14, 0))
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text=title,
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT).pack(side="left")

        fig = Figure(figsize=(8, fig_height), facecolor=self._hex_to_rgb_tuple(CARD))
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.get_tk_widget().configure(bg=CARD, highlightthickness=0, height=int(fig_height * 80))
        canvas.get_tk_widget().pack(fill="x", padx=12, pady=(4, 14))

        return fig, canvas

    @staticmethod
    def _hex_to_rgb_tuple(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

    def _style_axes(self, ax):
        """Apply consistent dark styling to axes."""
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(BORDER_LT)
        ax.spines["left"].set_color(BORDER_LT)
        ax.tick_params(axis="x", colors=TEXT_MUTED, labelsize=9)
        ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=9)

    def _refresh_charts(self):
        # Clear existing charts
        for w in self.chart_scroll.winfo_children():
            w.destroy()
        self.chart_canvases = []

        if not self.courses:
            ctk.CTkLabel(self.chart_scroll,
                         text="Add courses to view analytics",
                         text_color=TEXT_MUTED,
                         font=ctk.CTkFont(size=14, slant="italic")).pack(pady=60)
            return

        colors = [COURSE_COLORS[i % len(COURSE_COLORS)] for i in range(len(self.courses))]
        fig_bg = self._hex_to_rgb_tuple(CARD)

        # ── 1. Score Distribution (Donut) ──────────────────────────
        fig1, canvas1 = self._make_chart_card("Score Distribution", fig_height=3.5)
        ax1 = fig1.add_subplot(111, facecolor=fig_bg)

        names = [c["name"] for c in self.courses]
        pcts  = [c["percentage"] for c in self.courses]

        wedges, texts, autotexts = ax1.pie(
            pcts, labels=None, colors=colors,
            autopct=lambda p: f"{p:.0f}%" if p > 5 else "",
            startangle=90, pctdistance=0.78,
            wedgeprops=dict(width=0.4, edgecolor=CARD, linewidth=2.5))
        for t in autotexts:
            t.set_color("white")
            t.set_fontsize(9)
            t.set_fontweight("bold")

        avg_pct = sum(pcts) / len(pcts)
        ax1.text(0, 0.06, f"{avg_pct:.0f}%", ha="center", va="center",
                 fontsize=24, fontweight="bold", color=TEXT)
        ax1.text(0, -0.16, "average", ha="center", va="center",
                 fontsize=10, color=TEXT_DIM)

        ax1.legend(wedges, names, loc="center left",
                   bbox_to_anchor=(1.05, 0.5),
                   frameon=False, fontsize=10, labelcolor=TEXT_DIM)

        fig1.subplots_adjust(left=0.05, right=0.65, top=0.95, bottom=0.05)
        canvas1.draw()
        self.chart_canvases.append(canvas1)

        # ── 2. GPA by Course (Horizontal Bars) ────────────────────
        bar_h = max(2.5, len(self.courses) * 0.55 + 1.2)
        fig2, canvas2 = self._make_chart_card("GPA by Course", fig_height=bar_h)
        ax2 = fig2.add_subplot(111, facecolor=fig_bg)

        course_names = [c["name"] for c in self.courses]
        gpas = [c["gpa"] for c in self.courses]
        y_pos = np.arange(len(course_names))

        bars = ax2.barh(y_pos, gpas, color=colors, height=0.5, edgecolor="none")
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels(course_names, fontsize=10, color=TEXT_DIM)
        ax2.set_xlim(0, 4.5)
        ax2.set_xlabel("GPA (4.0 scale)", fontsize=10, color=TEXT_MUTED, labelpad=8)
        ax2.invert_yaxis()

        for bar, val in zip(bars, gpas):
            ax2.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                     f"{val:.1f}", va="center", fontsize=10,
                     fontweight="bold", color=TEXT_DIM)

        self._style_axes(ax2)
        ax2.tick_params(axis="y", length=0)
        fig2.subplots_adjust(left=0.22, right=0.92, top=0.92, bottom=0.18)
        canvas2.draw()
        self.chart_canvases.append(canvas2)

        # ── 3. Marks Breakdown (Grouped Bars) ─────────────────────
        fig3, canvas3 = self._make_chart_card("Marks Breakdown", fig_height=3.8)
        ax3 = fig3.add_subplot(111, facecolor=fig_bg)

        x = np.arange(len(self.courses))
        width = 0.3

        obtained = [c["obtained"] for c in self.courses]
        maxmarks = [c["max_marks"] for c in self.courses]

        ax3.bar(x - width / 2, maxmarks, width, color=BORDER_LT,
                edgecolor="none", label="Max Marks", alpha=0.45)
        ax3.bar(x + width / 2, obtained, width, color=colors,
                edgecolor="none")
        ax3.bar(0, 0, color=TEXT, label="Obtained") # Custom white legend entry

        ax3.set_xticks(x)
        ax3.set_xticklabels([c["name"] for c in self.courses],
                            fontsize=10, color=TEXT_DIM, rotation=25, ha="right")
        ax3.set_ylabel("Marks", fontsize=10, color=TEXT_MUTED, labelpad=8)

        self._style_axes(ax3)
        ax3.tick_params(axis="x", length=0)
        
        # Move legend outside the plot area to prevent overlap
        ax3.legend(frameon=False, fontsize=9, labelcolor=TEXT_DIM, 
                   loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2)
                   
        fig3.subplots_adjust(left=0.12, right=0.95, top=0.82, bottom=0.25)
        canvas3.draw()
        self.chart_canvases.append(canvas3)

        # Bottom spacer to ensure full scrolling past the last card
        # Using a label because empty frames can sometimes collapse
        spacer = ctk.CTkLabel(self.chart_scroll, text="", height=80)
        spacer.pack(fill="x")


# ═══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = StudentGPA()
    app.mainloop()
