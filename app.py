import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import (
    SquareModuleDrawer, CircleModuleDrawer, RoundedModuleDrawer,
    GappedSquareModuleDrawer, HorizontalBarsDrawer, VerticalBarsDrawer,
)
from qrcode.image.styles.colormasks import (
    SolidFillColorMask, RadialGradiantColorMask, SquareGradiantColorMask,
    HorizontalGradiantColorMask, VerticalGradiantColorMask,
)
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import io

# ── Palette ────────────────────────────────────────────────────────────────
BG        = "#0d1117"
PANEL     = "#161b22"
CARD      = "#1c2333"
ACCENT    = "#e94560"
ACCENT2   = "#7c3aed"
TEXT      = "#f0f6fc"
SUBTEXT   = "#8b949e"
ENTRY_BG  = "#0d1117"
BORDER    = "#30363d"
BTN_HV    = "#ff6b6b"
SUCCESS   = "#3fb950"
CARD2     = "#21262d"

DRAWERS = {
    "Square":          SquareModuleDrawer,
    "Circle":          CircleModuleDrawer,
    "Rounded":         RoundedModuleDrawer,
    "Gapped Square":   GappedSquareModuleDrawer,
    "Horizontal Bars": HorizontalBarsDrawer,
    "Vertical Bars":   VerticalBarsDrawer,
}
MASKS = {
    "Solid":               "solid",
    "Radial Gradient":     "radial",
    "Square Gradient":     "square",
    "Horizontal Gradient": "horizontal",
    "Vertical Gradient":   "vertical",
}
EC_MAP = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}
BARCODE_TYPES = [
    "code128", "code39", "ean13", "ean8", "ean14",
    "upca", "isbn13", "isbn10", "issn", "itf", "gs1_128", "codabar", "pzn",
]


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def make_gradient_bg(w, h):
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)
    for i in range(h):
        ratio = i / h
        r = int(26 + (15 - 26) * ratio)
        g = int(26 + (33 - 26) * ratio)
        b = int(46 + (62 - 46) * ratio)
        draw.line([(0, i), (w, i)], fill=(r, g, b))
    return img


class StyledCombo(ttk.Combobox):
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self.configure(font=("Segoe UI", 10), foreground=TEXT)


class ColorSwatch(tk.Frame):
    """A clickable color swatch button."""
    def __init__(self, parent, initial="#000000", label="", **kw):
        super().__init__(parent, bg=PANEL, **kw)
        if label:
            tk.Label(self, text=label, bg=PANEL, fg=SUBTEXT,
                     font=("Segoe UI", 9)).pack(anchor="w")
        self.btn = tk.Button(
            self, width=4, height=1, relief="flat", cursor="hand2",
            bd=0, highlightthickness=2, highlightbackground=BORDER,
            command=self._pick
        )
        self.btn.pack(anchor="w", pady=2)
        self.color = initial
        self.btn.config(bg=initial)

    def _pick(self):
        result = colorchooser.askcolor(color=self.color, title="Pick Color")
        if result[1]:
            self.color = result[1]
            self.btn.config(bg=self.color)

    def get(self):
        return self.color

    def set(self, color):
        self.color = color
        self.btn.config(bg=color)


class AnimatedButton(tk.Button):
    def __init__(self, parent, **kw):
        kw.setdefault("relief", "flat")
        kw.setdefault("cursor", "hand2")
        kw.setdefault("bd", 0)
        kw.setdefault("padx", 20)
        kw.setdefault("pady", 10)
        kw.setdefault("font", ("Segoe UI", 11, "bold"))
        self._bg = kw.get("bg", ACCENT)
        self._hover = kw.pop("hover_bg", BTN_HV)
        super().__init__(parent, **kw)
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class CodeGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR & Barcode Studio")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.minsize(780, 560)
        # Center window
        self.root.update_idletasks()
        w, h = 860, 620
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.current_image = None
        self._apply_theme()
        self._build_ui()

    def _apply_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=PANEL, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TFrame", background=PANEL)
        style.configure("TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TLabelframe", background=PANEL, foreground=ACCENT, bordercolor=BORDER)
        style.configure("TLabelframe.Label", background=PANEL, foreground=ACCENT,
                        font=("Segoe UI", 10, "bold"))
        style.configure("TCombobox", fieldbackground=ENTRY_BG, background=ENTRY_BG,
                        foreground=TEXT, arrowcolor=ACCENT, bordercolor=BORDER,
                        lightcolor=BORDER, darkcolor=BORDER)
        style.map("TCombobox", fieldbackground=[("readonly", ENTRY_BG)],
                  foreground=[("readonly", TEXT)])
        style.configure("TSpinbox", fieldbackground=ENTRY_BG, foreground=TEXT,
                        background=ENTRY_BG, arrowcolor=ACCENT, bordercolor=BORDER)
        style.configure("TNotebook", background=BG, bordercolor=BORDER)
        style.configure("TNotebook.Tab", background=CARD2, foreground=SUBTEXT,
                        padding=[16, 7], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", TEXT)])
        style.configure("TScrollbar", background=CARD, troughcolor=BG,
                        arrowcolor=SUBTEXT, bordercolor=BORDER)
        self.root.option_add("*TCombobox*Listbox.background", ENTRY_BG)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", TEXT)

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=CARD, pady=0)
        header.pack(fill="x")
        # Accent top bar
        tk.Frame(header, bg=ACCENT, height=3).pack(fill="x")
        inner_h = tk.Frame(header, bg=CARD, pady=12)
        inner_h.pack(fill="x")
        tk.Label(inner_h, text="◈", bg=CARD, fg=ACCENT,
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=(20, 6))
        tk.Label(inner_h, text="QR & Barcode Studio", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 17, "bold")).pack(side="left")
        tk.Label(inner_h, text=" · ", bg=CARD, fg=BORDER,
                 font=("Segoe UI", 14)).pack(side="left")
        tk.Label(inner_h, text="Generate · Style · Export", bg=CARD, fg=SUBTEXT,
                 font=("Segoe UI", 10)).pack(side="left")
        # Dev credit
        tk.Label(inner_h, text="by 7Sindhu Team", bg=CARD, fg=SUBTEXT,
                 font=("Segoe UI", 9, "italic")).pack(side="right", padx=(0, 12))
        # Version badge
        badge = tk.Label(inner_h, text=" v2.0 ", bg=ACCENT2, fg=TEXT,
                         font=("Segoe UI", 8, "bold"), padx=6, pady=2)
        badge.pack(side="right", padx=20)

        # ── Body ────────────────────────────────────────────────────────────
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # Left sidebar with scrollbar
        sidebar_outer = tk.Frame(body, bg=PANEL, bd=0, highlightthickness=1,
                                 highlightbackground=BORDER, width=310)
        sidebar_outer.pack(side="left", fill="y", padx=(0, 12))
        sidebar_outer.pack_propagate(False)

        sb_canvas = tk.Canvas(sidebar_outer, bg=PANEL, bd=0,
                              highlightthickness=0, width=308)
        scrollbar = ttk.Scrollbar(sidebar_outer, orient="vertical",
                                  command=sb_canvas.yview)
        sb_canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        sb_canvas.pack(side="left", fill="both", expand=True)

        sidebar = tk.Frame(sb_canvas, bg=PANEL)
        sb_win = sb_canvas.create_window((0, 0), window=sidebar, anchor="nw")

        def _on_frame_configure(e):
            sb_canvas.configure(scrollregion=sb_canvas.bbox("all"))
        def _on_canvas_configure(e):
            sb_canvas.itemconfig(sb_win, width=e.width)
        sidebar.bind("<Configure>", _on_frame_configure)
        sb_canvas.bind("<Configure>", _on_canvas_configure)
        sb_canvas.bind_all("<MouseWheel>", lambda e: sb_canvas.yview_scroll(
            int(-1 * (e.delta / 120)), "units"))

        self._build_sidebar(sidebar)

        # Right preview
        right = tk.Frame(body, bg=PANEL, bd=0, highlightthickness=1,
                         highlightbackground=BORDER)
        right.pack(side="left", fill="both", expand=True)
        self._build_preview(right)

    def _section(self, parent, title):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=14, pady=(14, 3))
        tk.Label(f, text="▸ ", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(f, text=title.upper(), bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14)

    def _row(self, parent, label, widget_fn):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=14, pady=3)
        tk.Label(f, text=label, bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 9), width=14, anchor="w").pack(side="left")
        w = widget_fn(f)
        w.pack(side="left", fill="x", expand=True)
        return w

    def _entry(self, parent):
        e = tk.Entry(parent, bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                     relief="flat", font=("Segoe UI", 10),
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=ACCENT)
        return e

    def _combo(self, parent, values, var, width=14):
        c = StyledCombo(parent, textvariable=var, values=values,
                        state="readonly", width=width)
        return c

    def _spinbox(self, parent, var, from_, to):
        return ttk.Spinbox(parent, from_=from_, to=to, textvariable=var, width=6)

    def _build_sidebar(self, parent):
        # ── Input ──
        self._section(parent, "Input")
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=14, pady=4)
        tk.Label(f, text="Data", bg=PANEL, fg=SUBTEXT, font=("Segoe UI", 9)).pack(anchor="w")
        self.entry = tk.Entry(f, bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Segoe UI", 10),
                              highlightthickness=1, highlightbackground=BORDER,
                              highlightcolor=ACCENT)
        self.entry.pack(fill="x", pady=2, ipady=5)

        # ── Code Type ──
        self._section(parent, "Code Type")
        self.code_type = tk.StringVar(value="QR Code")
        nb = ttk.Notebook(parent)
        nb.pack(fill="x", padx=14, pady=6)

        self.qr_tab = tk.Frame(nb, bg=PANEL)
        self.bar_tab = tk.Frame(nb, bg=PANEL)
        nb.add(self.qr_tab, text="  QR Code  ")
        nb.add(self.bar_tab, text="  Barcode  ")
        nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

        self._build_qr_tab(self.qr_tab)
        self._build_bar_tab(self.bar_tab)

        # ── Actions ──
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14, pady=8)
        btn_frame = tk.Frame(parent, bg=PANEL)
        btn_frame.pack(fill="x", padx=14, pady=4)

        self.gen_btn = AnimatedButton(btn_frame, text="⚡  Generate", bg=ACCENT,
                                      fg=TEXT, hover_bg=BTN_HV, command=self.generate)
        self.gen_btn.pack(fill="x", pady=(2, 4))

        self.save_btn = AnimatedButton(btn_frame, text="💾  Save Image", bg=ACCENT2,
                                       fg=TEXT, hover_bg="#9d5cf6", command=self.save)
        self.save_btn.pack(fill="x", pady=2)

        # Status bar
        status_frame = tk.Frame(parent, bg=CARD2, highlightthickness=1,
                                highlightbackground=BORDER)
        status_frame.pack(fill="x", padx=14, pady=(10, 6))
        self.status_dot = tk.Label(status_frame, text="●", bg=CARD2, fg=SUBTEXT,
                                   font=("Segoe UI", 9))
        self.status_dot.pack(side="left", padx=(8, 4), pady=4)
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(status_frame, textvariable=self.status_var, bg=CARD2, fg=SUBTEXT,
                 font=("Segoe UI", 9, "italic")).pack(side="left", pady=4)

    def _build_qr_tab(self, parent):
        # Error correction + box size + border
        r1 = tk.Frame(parent, bg=PANEL)
        r1.pack(fill="x", padx=8, pady=6)

        self._mini_label(r1, "Error Correction")
        self.ec_level = tk.StringVar(value="M")
        self._mini_combo(r1, ["L", "M", "Q", "H"], self.ec_level, 4)

        self._mini_label(r1, "Box Size")
        self.box_size = tk.IntVar(value=10)
        self._mini_spin(r1, self.box_size, 4, 30)

        self._mini_label(r1, "Border")
        self.border = tk.IntVar(value=4)
        self._mini_spin(r1, self.border, 0, 10)

        # Module style
        r2 = tk.Frame(parent, bg=PANEL)
        r2.pack(fill="x", padx=8, pady=2)
        self._mini_label(r2, "Module Style")
        self.drawer_var = tk.StringVar(value="Square")
        self._mini_combo(r2, list(DRAWERS.keys()), self.drawer_var, 14)

        # Color mask
        r3 = tk.Frame(parent, bg=PANEL)
        r3.pack(fill="x", padx=8, pady=2)
        self._mini_label(r3, "Color Mask")
        self.mask_var = tk.StringVar(value="Solid")
        mc = self._mini_combo(r3, list(MASKS.keys()), self.mask_var, 16)
        mc.bind("<<ComboboxSelected>>", self._on_mask_change)

        # Solid colors
        self.solid_frame = tk.Frame(parent, bg=PANEL)
        self.solid_frame.pack(fill="x", padx=8, pady=4)
        sf = tk.Frame(self.solid_frame, bg=PANEL)
        sf.pack(fill="x")
        self.front_color = ColorSwatch(sf, "#000000", "Front Color")
        self.front_color.pack(side="left", padx=(0, 16))
        self.back_color = ColorSwatch(sf, "#ffffff", "Back Color")
        self.back_color.pack(side="left")

        # Gradient colors
        self.grad_frame = tk.Frame(parent, bg=PANEL)
        self.grad_frame.pack(fill="x", padx=8, pady=4)
        gf = tk.Frame(self.grad_frame, bg=PANEL)
        gf.pack(fill="x")
        self.center_color = ColorSwatch(gf, "#000000", "Center")
        self.center_color.pack(side="left", padx=(0, 10))
        self.edge_color = ColorSwatch(gf, "#444444", "Edge")
        self.edge_color.pack(side="left", padx=(0, 10))
        self.grad_back_color = ColorSwatch(gf, "#ffffff", "Background")
        self.grad_back_color.pack(side="left")
        self.grad_frame.pack_forget()

        # Logo overlay
        self._section_inline(parent, "Logo (optional)")
        logo_f = tk.Frame(parent, bg=PANEL)
        logo_f.pack(fill="x", padx=8, pady=4)

        self.logo_path = tk.StringVar(value="")
        logo_entry = tk.Entry(logo_f, textvariable=self.logo_path, bg=ENTRY_BG,
                              fg=TEXT, insertbackground=TEXT, relief="flat",
                              font=("Segoe UI", 9), highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=ACCENT,
                              state="readonly", readonlybackground=ENTRY_BG)
        logo_entry.pack(side="left", fill="x", expand=True, ipady=4)

        tk.Button(logo_f, text="Browse", bg=CARD, fg=TEXT, relief="flat",
                  font=("Segoe UI", 9), cursor="hand2", padx=8,
                  command=self._pick_logo).pack(side="left", padx=(4, 0))
        tk.Button(logo_f, text="✕", bg=CARD, fg=SUBTEXT, relief="flat",
                  font=("Segoe UI", 9), cursor="hand2", padx=6,
                  command=lambda: self.logo_path.set("")).pack(side="left", padx=(2, 0))

        size_f = tk.Frame(parent, bg=PANEL)
        size_f.pack(fill="x", padx=8, pady=(2, 6))
        tk.Label(size_f, text="Logo size", bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 9), width=9, anchor="w").pack(side="left")
        self.logo_size = tk.IntVar(value=25)
        tk.Scale(size_f, from_=10, to=40, orient="horizontal",
                 variable=self.logo_size, bg=PANEL, fg=TEXT,
                 troughcolor=ENTRY_BG, highlightthickness=0,
                 activebackground=ACCENT, sliderrelief="flat",
                 font=("Segoe UI", 8)).pack(side="left", fill="x", expand=True)
        tk.Label(size_f, textvariable=self.logo_size, bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 9), width=3).pack(side="left")
        tk.Label(size_f, text="%", bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 9)).pack(side="left")

    def _section_inline(self, parent, title):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=8, pady=(10, 3))
        tk.Label(f, text="▸ ", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(f, text=title.upper(), bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=8)

    def _pick_logo(self):
        path = filedialog.askopenfilename(
            title="Select Logo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.webp")]
        )
        if path:
            self.logo_path.set(path)

    def _build_bar_tab(self, parent):
        f = tk.Frame(parent, bg=PANEL)
        f.pack(fill="x", padx=8, pady=8)
        self._mini_label(f, "Format")
        self.bar_type = tk.StringVar(value="code128")
        self._mini_combo(f, BARCODE_TYPES, self.bar_type, 14)

        # Input hint
        self.bar_hint = tk.StringVar(value="Any alphanumeric string")
        tk.Label(parent, textvariable=self.bar_hint, bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 8, "italic")).pack(anchor="w", padx=8)
        self.bar_type.trace_add("write", self._update_bar_hint)

    def _mini_label(self, parent, text):
        tk.Label(parent, text=text, bg=PANEL, fg=SUBTEXT,
                 font=("Segoe UI", 9), width=13, anchor="w").pack(side="left")

    def _mini_combo(self, parent, values, var, width):
        c = StyledCombo(parent, textvariable=var, values=values,
                        state="readonly", width=width)
        c.pack(side="left", padx=(0, 8))
        return c

    def _mini_spin(self, parent, var, from_, to):
        s = ttk.Spinbox(parent, from_=from_, to=to, textvariable=var, width=4)
        s.pack(side="left", padx=(0, 8))
        return s

    def _build_preview(self, parent):
        hdr = tk.Frame(parent, bg=PANEL)
        hdr.pack(fill="x", padx=14, pady=(12, 3))
        tk.Label(hdr, text="▸ ", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Label(hdr, text="PREVIEW", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14)

        canvas_frame = tk.Frame(parent, bg=CARD2, highlightthickness=1,
                                highlightbackground=BORDER)
        canvas_frame.pack(padx=14, pady=14, fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg=ENTRY_BG, bd=0,
                                highlightthickness=0, width=400, height=400)
        self.canvas.pack(padx=2, pady=2, fill="both", expand=True)
        self._draw_placeholder()

    def _draw_placeholder(self):
        self.canvas.delete("all")
        w, h = 400, 400
        # Subtle dot grid
        for xi in range(20, w, 22):
            for yi in range(20, h, 22):
                self.canvas.create_oval(xi, yi, xi+2, yi+2, fill=BORDER, outline="")
        # Dashed border
        self.canvas.create_rectangle(30, 30, w-30, h-30,
                                     outline=BORDER, dash=(8, 5), width=1)
        # Center icon
        self.canvas.create_text(w//2, h//2 - 28, text="◈",
                                font=("Segoe UI", 48), fill=CARD)
        self.canvas.create_text(w//2, h//2 + 30, text="Your code will appear here",
                                font=("Segoe UI", 11), fill=SUBTEXT)
        self.canvas.create_text(w//2, h//2 + 52, text="Enter data and click Generate",
                                font=("Segoe UI", 9), fill=BORDER)

    def _on_tab_change(self, _=None):
        pass  # tabs handle their own visibility

    def _on_mask_change(self, _=None):
        if MASKS[self.mask_var.get()] == "solid":
            self.grad_frame.pack_forget()
            self.solid_frame.pack(fill="x", padx=8, pady=4)
        else:
            self.solid_frame.pack_forget()
            self.grad_frame.pack(fill="x", padx=8, pady=4)

    def _update_bar_hint(self, *_):
        hints = {
            "ean13": "12–13 digits", "ean8": "7–8 digits",
            "ean14": "13–14 digits", "upca": "11–12 digits",
            "isbn13": "12–13 digits", "isbn10": "9–10 digits",
            "issn": "7–8 digits", "itf": "Even number of digits",
            "pzn": "6–7 digits",
        }
        self.bar_hint.set(hints.get(self.bar_type.get(), "Any alphanumeric string"))

    def _is_qr(self):
        return self.qr_tab.winfo_ismapped() or \
               self.root.nametowidget(self.root.focus_get().winfo_parent() if self.root.focus_get() else ".") == self.qr_tab

    def _active_tab_is_qr(self):
        nb = None
        for w in self.qr_tab.master.winfo_children():
            if isinstance(w, ttk.Notebook):
                nb = w
                break
        if nb:
            return nb.index(nb.select()) == 0
        return True

    def _build_color_mask(self):
        mask_key = MASKS[self.mask_var.get()]
        if mask_key == "solid":
            return SolidFillColorMask(
                front_color=hex_to_rgb(self.front_color.get()),
                back_color=hex_to_rgb(self.back_color.get())
            )
        center = hex_to_rgb(self.center_color.get())
        edge   = hex_to_rgb(self.edge_color.get())
        back   = hex_to_rgb(self.grad_back_color.get())
        cls = {"radial": RadialGradiantColorMask, "square": SquareGradiantColorMask,
               "horizontal": HorizontalGradiantColorMask, "vertical": VerticalGradiantColorMask}[mask_key]
        return cls(back_color=back, center_color=center, edge_color=edge)

    def generate(self):
        data = self.entry.get().strip()
        if not data:
            self.status_var.set("Please enter data first")
            self.status_dot.config(fg=ACCENT)
            return
        self.status_var.set("Generating…")
        self.status_dot.config(fg=SUBTEXT)
        self.root.update_idletasks()
        try:
            if self._active_tab_is_qr():
                qr = qrcode.QRCode(
                    error_correction=EC_MAP[self.ec_level.get()],
                    box_size=self.box_size.get(),
                    border=self.border.get()
                )
                qr.add_data(data)
                qr.make(fit=True)
                img = qr.make_image(
                    image_factory=StyledPilImage,
                    module_drawer=DRAWERS[self.drawer_var.get()](),
                    color_mask=self._build_color_mask()
                ).convert("RGBA")

                # Overlay logo if provided
                logo_src = self.logo_path.get()
                if logo_src:
                    logo = Image.open(logo_src).convert("RGBA")
                    max_logo = int(min(img.size) * self.logo_size.get() / 100)
                    logo.thumbnail((max_logo, max_logo), Image.LANCZOS)
                    # White padded background for logo
                    pad = 6
                    bg_size = (logo.width + pad * 2, logo.height + pad * 2)
                    logo_bg = Image.new("RGBA", bg_size, (255, 255, 255, 255))
                    logo_bg.paste(logo, (pad, pad), logo)
                    lx = (img.width - logo_bg.width) // 2
                    ly = (img.height - logo_bg.height) // 2
                    img.paste(logo_bg, (lx, ly), logo_bg)

                img = img.convert("RGB")
            else:
                buf = io.BytesIO()
                barcode.get(self.bar_type.get(), data, writer=ImageWriter()).write(buf)
                buf.seek(0)
                img = Image.open(buf).convert("RGB")

            # Fit to canvas with padding
            img.thumbnail((380, 380))
            self.current_image = img

            # Center on canvas
            cw, ch = 400, 400
            iw, ih = img.size
            x, y = (cw - iw) // 2, (ch - ih) // 2

            # Soft shadow
            shadow = Image.new("RGB", (cw, ch), ENTRY_BG)
            sw = iw + 8
            sh = ih + 8
            shadow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 120))
            shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(6))
            shadow.paste(shadow_layer.convert("RGB"), (x + 2, y + 2))
            shadow.paste(img, (x, y))

            self.tk_img = ImageTk.PhotoImage(shadow)
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)
            self.status_var.set("Generated successfully")
            self.status_dot.config(fg=SUCCESS)
        except Exception as e:
            self.status_var.set(f"Error: {e}")
            self.status_dot.config(fg=ACCENT)
            messagebox.showerror("Error", str(e))

    def save(self):
        if not self.current_image:
            self.status_var.set("Generate a code first")
            self.status_dot.config(fg=ACCENT)
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")]
        )
        if path:
            self.current_image.save(path)
            self.status_var.set(f"Saved → {path.split('/')[-1]}")
            self.status_dot.config(fg=SUCCESS)


if __name__ == "__main__":
    root = tk.Tk()
    CodeGeneratorApp(root)
    root.mainloop()
