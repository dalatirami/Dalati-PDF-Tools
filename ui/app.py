"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import sys
import ctypes
import webbrowser
import logging
import customtkinter as ctk
from PIL import Image, ImageTk

logger = logging.getLogger(__name__)

try:
    from tkinterdnd2 import TkinterDnD
    _HAS_DND = True
except ImportError:
    _HAS_DND = False

from utils.i18n import i18n

from ui.frames.compress_frame       import CompressFrame
from ui.frames.split_frame          import SplitFrame
from ui.frames.merge_frame          import MergeFrame
from ui.frames.watermark_frame      import WatermarkFrame
from ui.frames.encrypt_frame        import EncryptFrame
from ui.frames.export_frame         import ExportFrame
from ui.frames.text_only_frame      import TextOnlyFrame
from ui.frames.page_manager_frame   import PageManagerFrame
from ui.frames.img_to_pdf_frame     import ImgToPdfFrame

CLR_BG          = "#0f1117"
CLR_CARD        = "#1e2333"
CLR_SIDEBAR     = "#13161f"
CLR_SIDEBAR_H   = "#1a1f2e"
CLR_ACTIVE      = "#1e2440"
CLR_BORDER      = "#2a3050"
CLR_PRIMARY     = "#f59e0b"
CLR_PRIMARY_H   = "#d97706"
CLR_PRIMARY_DIM = "#78350f"
CLR_ACCENT      = "#fbbf24"
CLR_TEXT        = "#f1f5f9"
CLR_MUTED       = "#64748b"
CLR_DIM         = "#334155"
CLR_SUCCESS     = "#22c55e"
CLR_ERROR       = "#ef4444"
VERSION         = "1.0"

_HERE      = os.path.dirname(os.path.abspath(__file__))
_ICONS_DIR = os.path.normpath(os.path.join(_HERE, "..", "icons"))
ICO_PATH   = os.path.join(_ICONS_DIR, "app_icon.ico")
PNG_PATH   = os.path.join(_ICONS_DIR, "logo.png")

TOOL_DEFS = [
    ("compress",   CompressFrame),
    ("split",      SplitFrame),
    ("merge",      MergeFrame),
    ("watermark",  WatermarkFrame),
    ("encrypt",    EncryptFrame),
    ("export",     ExportFrame),
    ("text_only",  TextOnlyFrame),
    ("page_mgr",   PageManagerFrame),
    ("img2pdf",    ImgToPdfFrame),
]

if _HAS_DND:
    class _AppBase(ctk.CTk, TkinterDnD.DnDWrapper):
        TkVersion = 8.6
        def __init__(self):
            super().__init__()
            self.TkdndVersion = TkinterDnD._require(self)
else:
    class _AppBase(ctk.CTk):
        def __init__(self):
            super().__init__()


class App(_AppBase):
    def __init__(self):
        if sys.platform == "win32":
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("dalati.pdf.tools.1_0")
            except Exception:
                pass

        super().__init__()
        ctk.set_appearance_mode("dark")

        i18n.load_language("en")

        self.withdraw()

        splash = self._create_splash()
        splash.update()

        try:
            self.title(i18n.t("app.title"))
            self.resizable(True, True)
            self.minsize(960, 600)

            if os.path.isfile(ICO_PATH):
                try:
                    self.iconbitmap(os.path.abspath(ICO_PATH))
                except Exception:
                    pass
            self._apply_icon(self)

            self.grid_columnconfigure(0, weight=0, minsize=215)
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(0, weight=1)

            self._build_sidebar()
            self._build_content()

            self.frames: dict = {}
            for key, frame_cls in TOOL_DEFS:
                frame = frame_cls(self.content_area, self)
                frame.grid(row=0, column=0, sticky="nsew")
                self.frames[frame_cls] = frame

            self.show_frame(TOOL_DEFS[0][1])

            for frame in self.frames.values():
                if hasattr(frame, "apply_language"):
                    frame.apply_language()
        except Exception:
            logger.exception("UI initialization failed — showing main window anyway.")
        finally:
            self.after(2500, lambda: self.show_main_app(splash))

    def _apply_icon(self, window):
        if sys.platform == "win32":
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                    "dalati.pdf.tools.1_0"
                )
            except Exception:
                pass
        if os.path.isfile(ICO_PATH):
            try:
                window.iconbitmap(os.path.abspath(ICO_PATH))
            except Exception:
                pass
        if os.path.isfile(PNG_PATH):
            try:
                img   = Image.open(PNG_PATH).resize((64, 64), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                window.wm_iconphoto(True, photo)
                if window is self:
                    self._icon_photo = photo
                else:
                    window._icon_photo = photo  # type: ignore[attr-defined]
            except Exception:
                pass

    @staticmethod
    def center_window(window, w: int, h: int):
        """
        Position *window* at the centre of the screen without visual flicker.
        Sequences: withdraw → calculate geometry → apply → deiconify.
        Safe to call on both the root CTk window and CTkToplevel dialogs.
        """
        window.withdraw()
        window.update_idletasks()
        sw = window.winfo_screenwidth()
        sh = window.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        window.geometry(f"{w}x{h}+{x}+{y}")
        window.deiconify()

    def _create_splash(self):
        """
        Build a borderless, centred splash window.
        logo, app name, version, copyright.
        """
        W, H = 500, 320
        splash = ctk.CTkToplevel(self)
        splash.overrideredirect(True)
        splash.attributes("-topmost", True)
        splash.geometry(f"{W}x{H}")
        splash.update_idletasks()
        splash.tk.eval(f'tk::PlaceWindow {splash._w} center')

        container = ctk.CTkFrame(splash, fg_color=CLR_CARD, corner_radius=0)
        container.pack(fill="both", expand=True)

        container.grid_rowconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=0)
        container.grid_rowconfigure(2, weight=0)
        container.grid_rowconfigure(3, weight=0)
        container.grid_rowconfigure(4, weight=0)
        container.grid_rowconfigure(5, weight=0)
        container.grid_rowconfigure(6, weight=1)
        container.grid_columnconfigure(0, weight=1)

        logo_lbl = None
        if os.path.isfile(PNG_PATH):
            try:
                pil      = Image.open(PNG_PATH)
                logo_img = ctk.CTkImage(pil, size=(96, 96))
                logo_lbl = ctk.CTkLabel(container, image=logo_img, text="")
                self._splash_logo = logo_img
            except Exception:
                pass
        if logo_lbl is None:
            logo_lbl = ctk.CTkLabel(container, text="\U0001f4c4",
                                    font=("Segoe UI", 56))
        logo_lbl.grid(row=1, column=0)

        ctk.CTkLabel(container, text=i18n.t("app.title"),
                     font=("Segoe UI", 20, "bold"),
                     text_color=CLR_TEXT
                     ).grid(row=2, column=0, pady=(10, 2))

        ctk.CTkLabel(container,
                     text=f"{i18n.t('about.version')} {VERSION}",
                     font=("Segoe UI", 11),
                     text_color=CLR_MUTED
                     ).grid(row=3, column=0, pady=(0, 16))

        sep = ctk.CTkFrame(container, fg_color=CLR_DIM, height=1, corner_radius=0)
        sep.grid(row=4, column=0, sticky="ew", padx=80, pady=(0, 12))

        ctk.CTkLabel(container, text=i18n.t("about.copyright"),
                     font=("Segoe UI", 9),
                     text_color=CLR_DIM
                     ).grid(row=5, column=0)

        splash.protocol("WM_DELETE_WINDOW", lambda: None)

        return splash

    def show_main_app(self, splash):
        """Destroy the splash, centre the main window, and reveal it."""
        try:
            splash.destroy()
        except Exception:
            pass
        self.center_window(self, 1100, 700)
        self.after(200, lambda: self.lift())
        self.after(200, lambda: self.focus_force())

    def toggle_language(self):
        """Switch between English (LTR) and Arabic (RTL) and refresh all UI text."""
        new_lang = "ar" if i18n.current_lang == "en" else "en"
        i18n.load_language(new_lang)
        is_rtl = i18n.is_rtl()

        if is_rtl:
            self.content_area.grid(row=0, column=0, sticky="nsew")
            self._sidebar_frame.grid(row=0, column=1, sticky="nsew")
            self.grid_columnconfigure(0, weight=1)
            self.grid_columnconfigure(1, weight=0, minsize=215)
        else:
            self._sidebar_frame.grid(row=0, column=0, sticky="nsew")
            self.content_area.grid(row=0, column=1, sticky="nsew")
            self.grid_columnconfigure(0, weight=0, minsize=215)
            self.grid_columnconfigure(1, weight=1)

        self.title(i18n.t("app.title"))
        self._app_name_lbl.configure(text=i18n.t("app.title"))
        self._v_badge_lbl.configure(text=f"  {i18n.t('about.version')} {VERSION}  ")

        for key, frame_cls in TOOL_DEFS:
            btn = self._nav_buttons.get(frame_cls)
            if btn:
                btn.configure(
                    text=i18n.t(f"nav.{key}"),
                    anchor="e" if is_rtl else "w"
                )

        self._about_btn.configure(
            text=i18n.t("sidebar.about"),
            anchor="e" if is_rtl else "w"
        )
        self._lang_btn.configure(text=i18n.t("sidebar.lang_toggle"))

        for frame in self.frames.values():
            if hasattr(frame, "apply_language"):
                frame.apply_language()

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, fg_color=CLR_SIDEBAR, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(2, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)
        self._sidebar_frame = sidebar

        ctk.CTkFrame(sidebar, fg_color=CLR_PRIMARY, height=3, corner_radius=0
                     ).grid(row=0, column=0, sticky="ew")

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.grid(row=1, column=0, pady=(18, 10), padx=14, sticky="ew")

        if os.path.isfile(PNG_PATH):
            try:
                pil     = Image.open(PNG_PATH)
                ctk_img = ctk.CTkImage(pil, size=(52, 52))
                ctk.CTkLabel(brand, image=ctk_img, text="").pack()
                self._sidebar_logo = ctk_img
            except Exception:
                pass

        self._app_name_lbl = ctk.CTkLabel(brand, text=i18n.t("app.title"),
                                          font=("Segoe UI", 13, "bold"),
                                          text_color=CLR_TEXT)
        self._app_name_lbl.pack(pady=(4, 0))

        v_badge = ctk.CTkFrame(brand, fg_color=CLR_PRIMARY_DIM, corner_radius=6)
        v_badge.pack(pady=(4, 0))
        self._v_badge_lbl = ctk.CTkLabel(v_badge, text=f"  {i18n.t('about.version')} {VERSION}  ",
                                         font=("Segoe UI", 9, "bold"),
                                         text_color=CLR_ACCENT)
        self._v_badge_lbl.pack(pady=3)

        ctk.CTkFrame(sidebar, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=1, column=0, sticky="sew")

        nav = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav.grid(row=2, column=0, sticky="nsew", padx=8, pady=8)
        nav.grid_columnconfigure(0, weight=1)

        self._nav_buttons: dict = {}
        for i, (key, frame_cls) in enumerate(TOOL_DEFS):
            btn = ctk.CTkButton(
                nav,
                text=i18n.t(f"nav.{key}"),
                anchor="w",
                command=lambda fc=frame_cls: self.show_frame(fc),
                fg_color="transparent",
                hover_color=CLR_SIDEBAR_H,
                text_color=CLR_MUTED,
                height=38,
                corner_radius=8,
                font=("Segoe UI", 11)
            )
            btn.grid(row=i, column=0, sticky="ew", pady=2)
            self._nav_buttons[frame_cls] = btn

        ctk.CTkFrame(sidebar, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=3, column=0, sticky="ew")

        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.grid(row=4, column=0, sticky="ew", padx=8, pady=(6, 10))
        bottom.grid_columnconfigure(0, weight=1)

        self._about_btn = ctk.CTkButton(
            bottom,
            text=i18n.t("sidebar.about"),
            command=self._show_about,
            fg_color="transparent",
            hover_color=CLR_SIDEBAR_H,
            text_color=CLR_MUTED,
            height=34,
            corner_radius=8,
            anchor="w",
            font=("Segoe UI", 11)
        )
        self._about_btn.pack(fill="x", pady=(0, 2))

        self._lang_btn = ctk.CTkButton(
            bottom,
            text=i18n.t("sidebar.lang_toggle"),
            command=self.toggle_language,
            fg_color=CLR_PRIMARY_DIM,
            hover_color="#92400e",
            text_color=CLR_ACCENT,
            height=34,
            corner_radius=8,
            anchor="w",
            font=("Segoe UI", 11, "bold")
        )
        self._lang_btn.pack(fill="x")

    def _build_content(self):
        self.content_area = ctk.CTkFrame(self, fg_color=CLR_BG, corner_radius=0)
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

    def show_frame(self, frame_cls):
        for fc, btn in self._nav_buttons.items():
            if fc == frame_cls:
                btn.configure(fg_color=CLR_ACTIVE, text_color=CLR_ACCENT,
                               font=("Segoe UI", 11, "bold"))
            else:
                btn.configure(fg_color="transparent", text_color=CLR_MUTED,
                               font=("Segoe UI", 11))
        for frame in self.frames.values():
            frame.grid_forget()
        self.frames[frame_cls].grid(row=0, column=0, sticky="nsew")

    def _show_about(self):
        AW, AH = 520, 680
        about   = ctk.CTkToplevel(self)
        is_rtl  = i18n.is_rtl()

        about.title(i18n.t("about.title"))
        about.resizable(False, False)
        about.transient(self)
        self._apply_icon(about)
        about.after(0, lambda: self.center_window(about, AW, AH))
        about.after(50, about.grab_set)
        about.after(50, about.lift)

        about.grid_rowconfigure(3, weight=1)
        about.grid_columnconfigure(0, weight=1)

        acc = ctk.CTkFrame(about, fg_color=CLR_PRIMARY, height=4, corner_radius=0)
        acc.grid(row=0, column=0, sticky="ew")
        acc.grid_propagate(False)

        hero       = ctk.CTkFrame(about, fg_color="#13161f", corner_radius=0)
        hero.grid(row=1, column=0, sticky="ew")
        hero_inner = ctk.CTkFrame(hero, fg_color="transparent")
        hero_inner.pack(pady=18)

        if os.path.isfile(PNG_PATH):
            try:
                pil      = Image.open(PNG_PATH)
                logo_img = ctk.CTkImage(pil, size=(76, 76))
                ctk.CTkLabel(hero_inner, image=logo_img, text="").pack()
                about._logo_ref = logo_img
            except Exception:
                pass

        ctk.CTkLabel(hero_inner, text=i18n.t("app.title"),
                     font=("Segoe UI", 22, "bold"), text_color=CLR_TEXT).pack(pady=(8, 0))

        v_badge = ctk.CTkFrame(hero_inner, fg_color=CLR_PRIMARY_DIM, corner_radius=6)
        v_badge.pack(pady=(6, 0))
        ctk.CTkLabel(v_badge, text=f"  {i18n.t('about.version')} {VERSION}  ",
                     font=("Segoe UI", 10, "bold"), text_color=CLR_ACCENT).pack(pady=3)

        ctk.CTkLabel(hero_inner, text=i18n.t("about.subtitle"),
                     font=("Segoe UI", 11), text_color=CLR_MUTED).pack(pady=(8, 0))

        ctk.CTkFrame(about, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=2, column=0, sticky="ew")

        body = ctk.CTkScrollableFrame(about, fg_color=CLR_BG,
                                       scrollbar_button_color=CLR_BORDER,
                                       scrollbar_button_hover_color="#3d4a70",
                                       corner_radius=0)
        body.grid(row=3, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)

        anchor = "e" if is_rtl else "w"

        def _card():
            c = ctk.CTkFrame(body, fg_color="#1e2333", corner_radius=10,
                              border_color=CLR_BORDER, border_width=1)
            c.pack(fill="x", padx=20, pady=(10, 0))
            return c

        def _card_title(card, text):
            ctk.CTkLabel(card, text=text, font=("Segoe UI", 11, "bold"),
                         text_color=CLR_ACCENT, anchor=anchor
                         ).pack(anchor=anchor, padx=16, pady=(12, 4))

        desc = _card()
        _card_title(desc, i18n.t("about.program"))
        ctk.CTkLabel(desc, text=i18n.t("about.program_desc"),
           font=("Segoe UI", 11), text_color=CLR_MUTED,
           wraplength=440, justify="right" if is_rtl else "left", anchor=anchor
        ).pack(anchor=anchor, padx=16, pady=(0, 14))

        feat = _card()
        _card_title(feat, i18n.t("about.features"))
        features = [
            ("\U0001f5dc", i18n.t("about.f1")),
            ("\u2702",  i18n.t("about.f2")),
            ("\U0001f517", i18n.t("about.f3")),
            ("\U0001f4a7", i18n.t("about.f4")),
            ("\U0001f510", i18n.t("about.f5")),
            ("\U0001f5bc", i18n.t("about.f6")),
            ("\U0001f4dd", i18n.t("about.f7")),
            ("\U0001f4f8", i18n.t("about.f9")),
        ]
        feat_inner = ctk.CTkFrame(feat, fg_color="transparent")
        feat_inner.pack(fill="x", padx=16, pady=(0, 14))
        for i, (ico, txt) in enumerate(features):
            ctk.CTkLabel(feat_inner, text=f"{ico}  {txt}",
                         font=("Segoe UI", 11), text_color=CLR_TEXT, anchor=anchor
                         ).grid(row=i, column=0, sticky=anchor, pady=2)

        tech = _card()
        _card_title(tech, i18n.t("about.tech"))
        ctk.CTkLabel(tech, text=(
            i18n.t("about.tech_desc_dnd") if _HAS_DND else i18n.t("about.tech_desc_nodnd")
        ), font=("Segoe UI", 11), text_color=CLR_MUTED, anchor=anchor
        ).pack(anchor=anchor, padx=16, pady=(0, 14))

        dev = _card()
        _card_title(dev, i18n.t("about.dev"))
        dev_inner = ctk.CTkFrame(dev, fg_color="transparent")
        dev_inner.pack(anchor=anchor, padx=16, pady=(0, 14))
        ctk.CTkLabel(dev_inner, text=i18n.t("about.dev_name"),
                     font=("Segoe UI", 13, "bold"), text_color=CLR_TEXT).pack(anchor=anchor)
        ctk.CTkLabel(dev_inner, text=i18n.t("about.dev_desc"),
                     font=("Segoe UI", 10), text_color=CLR_MUTED).pack(anchor=anchor, pady=(2, 4))

        ctk.CTkLabel(body, text=i18n.t("about.copyright"),
                     font=("Segoe UI", 9), text_color=CLR_DIM
                     ).pack(pady=(12, 8))

        ctk.CTkFrame(about, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=4, column=0, sticky="ew")
        footer = ctk.CTkFrame(about, fg_color="#13161f", corner_radius=0)
        footer.grid(row=5, column=0, sticky="ew")
        btns = ctk.CTkFrame(footer, fg_color="transparent")
        btns.pack(padx=20, pady=12)

        ctk.CTkButton(btns, text="\U0001f310  dalati.org",
                      command=lambda: webbrowser.open("https://dalati.org"),
                      fg_color=CLR_PRIMARY, hover_color=CLR_PRIMARY_H, text_color="#0f1117",
                      height=36, width=190, corner_radius=9,
                      font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 10))

        ctk.CTkButton(btns, text=i18n.t("about.close"), command=about.destroy,
                      fg_color=CLR_BORDER, hover_color="#3d4a70", text_color=CLR_TEXT,
                      height=36, width=100, corner_radius=9,
                      font=("Segoe UI", 12)).pack(side="left")
