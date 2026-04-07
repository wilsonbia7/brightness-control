"""
Screen Brightness Control Tool v3.0
Created by Kaan Alkanlı (@wilsonbia7)
"""

import sys
import os
import threading

def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, rel)

import customtkinter as ctk
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ─── Config ──────────────────────────────────────────────────────────────────

APP_NAME = "Brightness Control"
APP_VER = "3.0"
PRESETS = [0, 25, 50, 75, 100]
WIN_W = 440

# ─── Palette ─────────────────────────────────────────────────────────────────

BG      = "#0b0b12"
SURF    = "#14141f"
SURF2   = "#1c1c2b"
BORD    = "#262638"
ACC     = "#f59e0b"
ACC_HV  = "#fbbf24"
ACC_DIM = "#5c3d08"
TXT     = "#e8ecf1"
TXT2    = "#8b95a5"
TXT3    = "#586070"
TRK     = "#1a1a2a"
PRE_BG  = "#191926"
PRE_HV  = "#282840"
RED     = "#ef4444"
RED_HV  = "#dc2626"

FONT = "Segoe UI"

_MFR = {
    "AUS": "ASUS", "SAM": "Samsung", "SAC": "Samsung", "DEL": "Dell",
    "ACR": "Acer", "BNQ": "BenQ", "LEN": "Lenovo", "HWP": "HP",
    "LGD": "LG", "VSC": "ViewSonic", "AOC": "AOC", "PHL": "Philips",
    "MSI": "MSI", "NEC": "NEC", "EIZ": "EIZO", "IVM": "Iiyama",
    "GSM": "LG", "SEC": "Samsung", "CMN": "Chi Mei", "BOE": "BOE",
    "AUO": "AU Optronics", "HSD": "HannStar",
}

# ─── Monitor backend ─────────────────────────────────────────────────────────

_sbc = None
_sbc_lock = threading.Lock()


def _get_sbc():
    global _sbc
    if _sbc is None:
        with _sbc_lock:
            if _sbc is None:
                import screen_brightness_control
                _sbc = screen_brightness_control
    return _sbc


def _edid_name(hex_str: str) -> str | None:
    try:
        raw = bytes.fromhex(hex_str)
        for off in range(54, 126, 18):
            if raw[off:off + 3] == b"\x00\x00\x00" and raw[off + 3] == 0xFC:
                return raw[off + 5:off + 18].decode("ascii", errors="ignore").strip().replace("\n", "")
    except Exception:
        pass
    return None


def detect_monitors() -> list[dict]:
    sbc = _get_sbc()
    results = []
    try:
        infos = sbc.list_monitors_info()
    except Exception:
        return results

    for info in infos:
        edid = info.get("edid", "") or ""
        mfr_id = info.get("manufacturer_id", "") or ""
        serial = info.get("serial", "") or ""
        model = info.get("model", "") or ""

        name = _edid_name(edid) if edid else None
        name = name or (model if model != "Generic Monitor" else "")
        mfr = _MFR.get(mfr_id, mfr_id)

        if mfr and name:
            label = f"{mfr} {name}"
        elif mfr:
            label = f"{mfr} Monitor"
        else:
            label = name or "Monitor"

        try:
            b = sbc.get_brightness(display=serial or info.get("index", 0))
            b = b[0] if isinstance(b, list) else b
            b = b if b is not None else 50
        except Exception:
            b = 50

        results.append({
            "label": label,
            "serial": serial,
            "index": info.get("index", 0),
            "brightness": max(0, min(100, int(b))),
        })
    return results


def apply_brightness(mon: dict, val: int):
    val = max(0, min(100, val))
    sbc = _get_sbc()
    serial = mon.get("serial", "")
    try:
        sbc.set_brightness(val, display=serial if serial else mon["index"])
    except Exception:
        try:
            sbc.set_brightness(val, display=mon["index"])
        except Exception:
            pass


def _win_height(n: int) -> int:
    """Calculate window height for n monitor cards."""
    h = 52 + 14 + n * 126 + 8 + 38
    if n > 1:
        h += 50
    return max(h, 260)


# ─── Close Dialog ─────────────────────────────────────────────────────────────

class CloseDialog(ctk.CTkToplevel):

    def __init__(self, parent):
        super().__init__(parent)
        self.result = None

        self.title("Brightness Control")
        self.configure(fg_color=BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        w, h = 340, 200
        px = parent.winfo_x() + (parent.winfo_width() - w) // 2
        py = parent.winfo_y() + (parent.winfo_height() - h) // 2
        self.geometry(f"{w}x{h}+{px}+{py}")

        icon = resource_path(os.path.join("assets", "icon.ico"))
        if os.path.exists(icon):
            self.after(10, lambda: self.iconbitmap(icon))

        self.protocol("WM_DELETE_WINDOW", self._cancel)

        ctk.CTkLabel(
            self, text="What would you like to do?",
            font=ctk.CTkFont(family=FONT, size=15, weight="bold"),
            text_color=TXT,
        ).pack(pady=(30, 22))

        bf = ctk.CTkFrame(self, fg_color="transparent")
        bf.pack(fill="x", padx=28)

        ctk.CTkButton(
            bf, text="Minimize to Taskbar",
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            fg_color=ACC, hover_color=ACC_HV, text_color=BG,
            height=40, corner_radius=10,
            command=self._do_min,
        ).pack(fill="x", pady=(0, 8))

        ctk.CTkButton(
            bf, text="Close Completely",
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            fg_color=RED, hover_color=RED_HV, text_color=TXT,
            height=40, corner_radius=10,
            command=self._do_close,
        ).pack(fill="x")

        self.focus_force()
        self.bind("<Escape>", lambda e: self._cancel())

    def _do_min(self):
        self.result = "minimize"
        self.grab_release()
        self.destroy()

    def _do_close(self):
        self.result = "close"
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()


# ─── Monitor Card ─────────────────────────────────────────────────────────────

class MonitorCard(ctk.CTkFrame):
    """
    Layout:
        [badge]  Monitor Name                 50%
        [==================slider==================]
        [ 0% ]  [ 25% ]  [ 50% ]  [ 75% ]  [ 100% ]
    """

    def __init__(self, master, monitor: dict, idx: int):
        super().__init__(master, fg_color=SURF, corner_radius=12,
                         border_width=1, border_color=BORD)
        self.monitor = monitor
        self._job = None

        # ── Row 1: badge + name + percentage ──
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(14, 0))

        ctk.CTkLabel(
            top, text=str(idx + 1), width=24, height=24,
            fg_color=ACC_DIM, corner_radius=6,
            font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
            text_color=ACC,
        ).pack(side="left")

        ctk.CTkLabel(
            top, text=monitor["label"],
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            text_color=TXT, anchor="w",
        ).pack(side="left", padx=(10, 0))

        self._pct = ctk.CTkLabel(
            top, text=f"{monitor['brightness']}%",
            font=ctk.CTkFont(family=FONT, size=20, weight="bold"),
            text_color=ACC, anchor="e",
        )
        self._pct.pack(side="right")

        # ── Row 2: full-width slider ──
        self._var = ctk.IntVar(value=monitor["brightness"])
        self._slider = ctk.CTkSlider(
            self, from_=0, to=100, number_of_steps=100,
            variable=self._var, command=self._slide,
            progress_color=ACC, button_color=TXT,
            button_hover_color=ACC_HV, fg_color=TRK, height=16,
        )
        self._slider.pack(fill="x", padx=18, pady=(10, 0))

        # ── Row 3: preset buttons ──
        row3 = ctk.CTkFrame(self, fg_color="transparent")
        row3.pack(fill="x", padx=16, pady=(8, 14))

        for v in PRESETS:
            ctk.CTkButton(
                row3, text=f"{v}%", height=28,
                font=ctk.CTkFont(family=FONT, size=11, weight="bold"),
                fg_color=PRE_BG, hover_color=PRE_HV, text_color=TXT2,
                border_width=1, border_color=BORD, corner_radius=7,
                command=lambda val=v: self._preset(val),
            ).pack(side="left", expand=True, fill="x", padx=3)

    def _slide(self, value):
        v = int(value)
        self._pct.configure(text=f"{v}%")
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(50, lambda: threading.Thread(
            target=apply_brightness, args=(self.monitor, v), daemon=True
        ).start())

    def _preset(self, v: int):
        self._var.set(v)
        self._slider.set(v)
        self._pct.configure(text=f"{v}%")
        threading.Thread(
            target=apply_brightness, args=(self.monitor, v), daemon=True
        ).start()


# ─── Application ──────────────────────────────────────────────────────────────

class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.configure(fg_color=BG)
        self.resizable(False, False)

        self.geometry(f"{WIN_W}x{_win_height(2)}")
        self._center()

        icon = resource_path(os.path.join("assets", "icon.ico"))
        if os.path.exists(icon):
            self.iconbitmap(icon)

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._cards: list[MonitorCard] = []
        self._all_frame = None
        self._status_frame = None
        self._is_loading = False
        self._dot_n = 0
        self._dot_job = None
        self._refs = []  # prevent image garbage collection

        self._build()
        self.after(10, self._load_monitors)

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"{w}x{h}+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")

    def _on_close(self):
        dlg = CloseDialog(self)
        self.wait_window(dlg)
        if dlg.result == "minimize":
            self.iconify()
        elif dlg.result == "close":
            self._stop_dots()
            self.destroy()

    def _build(self):
        # ── Header ──
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=22, pady=(18, 0))

        icon_path = resource_path(os.path.join("assets", "icon_512.png"))
        if os.path.exists(icon_path):
            from PIL import Image
            img = Image.open(icon_path)
            ci = ctk.CTkImage(light_image=img, dark_image=img, size=(28, 28))
            ctk.CTkLabel(hdr, image=ci, text="").pack(side="left", padx=(0, 10))
            self._refs.append(ci)

        ctk.CTkLabel(
            hdr, text=APP_NAME,
            font=ctk.CTkFont(family=FONT, size=17, weight="bold"),
            text_color=TXT,
        ).pack(side="left")

        ctk.CTkLabel(
            hdr, text=f"v{APP_VER}",
            font=ctk.CTkFont(family=FONT, size=10),
            text_color=TXT3,
        ).pack(side="left", padx=(8, 0), pady=(4, 0))

        ctk.CTkButton(
            hdr, text="Refresh", width=72, height=30,
            font=ctk.CTkFont(family=FONT, size=12),
            fg_color=SURF, hover_color=SURF2,
            text_color=TXT2, corner_radius=8,
            border_width=1, border_color=BORD,
            command=self._refresh,
        ).pack(side="right")

        # ── Separator ──
        ctk.CTkFrame(self, fg_color=BORD, height=1).pack(fill="x", padx=22, pady=(14, 0))

        # ── Content ──
        self._content = ctk.CTkFrame(self, fg_color="transparent")
        self._content.pack(fill="both", expand=True, padx=14, pady=(10, 0))

        # ── Bottom (all monitors bar) ──
        self._bottom = ctk.CTkFrame(self, fg_color="transparent")
        self._bottom.pack(fill="x")

        # ── Footer ──
        ftr = ctk.CTkFrame(self, fg_color="transparent")
        ftr.pack(fill="x", padx=22, pady=(6, 14))

        ctk.CTkLabel(
            ftr, text="Kaan Alkanl\u0131  |  @wilsonbia7",
            font=ctk.CTkFont(family=FONT, size=10), text_color=TXT3,
        ).pack(side="left")

        ctk.CTkLabel(
            ftr, text="Free & Open Source",
            font=ctk.CTkFont(family=FONT, size=10), text_color=TXT3,
        ).pack(side="right")

        self._show_loading()

    # ── Loading ──

    def _show_loading(self):
        self._clear()
        f = ctk.CTkFrame(self._content, fg_color="transparent")
        f.pack(expand=True)
        self._status_frame = f

        icon_path = resource_path(os.path.join("assets", "icon_512.png"))
        if os.path.exists(icon_path):
            from PIL import Image
            img = Image.open(icon_path)
            ci = ctk.CTkImage(light_image=img, dark_image=img, size=(44, 44))
            ctk.CTkLabel(f, image=ci, text="").pack(pady=(0, 14))
            self._refs.append(ci)

        self._dot_label = ctk.CTkLabel(
            f, text="Detecting monitors",
            font=ctk.CTkFont(family=FONT, size=13), text_color=TXT2,
        )
        self._dot_label.pack()
        self._dot_n = 0
        self._animate()

    def _animate(self):
        if self._dot_label is None:
            return
        self._dot_n = (self._dot_n + 1) % 4
        try:
            self._dot_label.configure(text="Detecting monitors" + "." * self._dot_n)
        except Exception:
            return
        self._dot_job = self.after(400, self._animate)

    def _stop_dots(self):
        if self._dot_job is not None:
            self.after_cancel(self._dot_job)
            self._dot_job = None
        self._dot_label = None

    # ── Content ──

    def _clear(self):
        self._stop_dots()

        if self._status_frame is not None:
            try:
                self._status_frame.destroy()
            except Exception:
                pass
            self._status_frame = None

        for c in self._cards:
            try:
                c.destroy()
            except Exception:
                pass
        self._cards.clear()

        if self._all_frame is not None:
            try:
                self._all_frame.destroy()
            except Exception:
                pass
            self._all_frame = None

    def _load_monitors(self):
        if self._is_loading:
            return
        self._is_loading = True

        def work():
            mons = detect_monitors()
            self.after(0, lambda: self._populate(mons))

        threading.Thread(target=work, daemon=True).start()

    def _populate(self, monitors):
        self._is_loading = False
        self._clear()

        if not monitors:
            f = ctk.CTkFrame(self._content, fg_color="transparent")
            f.pack(expand=True)
            self._status_frame = f

            ctk.CTkLabel(
                f, text="No compatible monitors detected.",
                font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
                text_color=TXT2,
            ).pack(pady=(0, 6))

            ctk.CTkLabel(
                f, text="Make sure DDC/CI is enabled\nin your monitor's OSD menu.",
                font=ctk.CTkFont(family=FONT, size=11),
                text_color=TXT3, justify="center",
            ).pack()

            self._fit(_win_height(1))
            return

        for i, mon in enumerate(monitors):
            card = MonitorCard(self._content, mon, i)
            card.pack(fill="x", padx=4, pady=4)
            self._cards.append(card)

        if len(self._cards) > 1:
            bar = ctk.CTkFrame(
                self._bottom, fg_color=SURF, corner_radius=12,
                border_width=1, border_color=BORD,
            )
            bar.pack(fill="x", padx=18, pady=(6, 0))
            self._all_frame = bar

            row = ctk.CTkFrame(bar, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=10)

            ctk.CTkLabel(
                row, text="All Monitors",
                font=ctk.CTkFont(family=FONT, size=12, weight="bold"),
                text_color=TXT2,
            ).pack(side="left")

            for v in reversed(PRESETS):
                ctk.CTkButton(
                    row, text=f"{v}%", width=48, height=26,
                    font=ctk.CTkFont(family=FONT, size=10, weight="bold"),
                    fg_color=PRE_BG, hover_color=ACC, text_color=TXT2,
                    border_width=1, border_color=BORD, corner_radius=7,
                    command=lambda val=v: [c._preset(val) for c in self._cards],
                ).pack(side="right", padx=2)

        self._fit(_win_height(len(monitors)))

    def _fit(self, h: int):
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{WIN_W}x{h}+{(sw-WIN_W)//2}+{(sh-h)//2}")

    def _refresh(self):
        if self._is_loading:
            return
        self._show_loading()
        self.after(10, self._load_monitors)


if __name__ == "__main__":
    App().mainloop()
