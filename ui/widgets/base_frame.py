"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import queue
import customtkinter as ctk
from tkinter import filedialog, messagebox

try:
    from tkinterdnd2 import DND_FILES
    _HAS_DND = True
except ImportError:
    _HAS_DND = False


CLR_BG          = "#0f1117"
CLR_SURFACE     = "#181c27"
CLR_CARD        = "#1e2333"
CLR_CARD2       = "#232840"
CLR_BORDER      = "#2a3050"
CLR_BORDER_H    = "#3d4a70"
CLR_PRIMARY     = "#f59e0b"
CLR_PRIMARY_H   = "#d97706"
CLR_PRIMARY_DIM = "#78350f"
CLR_ACCENT      = "#fbbf24"
CLR_SUCCESS     = "#22c55e"
CLR_SUCCESS_H   = "#16a34a"
CLR_ERROR       = "#ef4444"
CLR_TEXT        = "#f1f5f9"
CLR_MUTED       = "#64748b"
CLR_DIM         = "#334155"

FONT_TITLE    = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_LABEL    = ("Segoe UI", 11, "bold")
FONT_BODY     = ("Segoe UI", 11)
FONT_SMALL    = ("Segoe UI", 10)
FONT_MONO     = ("Consolas",  10)


def _parse_dnd_path(data: str) -> str:
    """Extract the first file path from a tkinterdnd2 drop-event data string."""
    data = data.strip()
    if data.startswith("{"):
        end = data.find("}")
        return data[1:end] if end > 0 else data
    return data.split()[0] if data else data


class BaseToolFrame(ctk.CTkFrame):
    """
    Base class for all tool frames.
    Provides a consistent, premium layout: compact header, scrollable body,
    sticky footer with progress bar, and built-in Drag & Drop support.
    """

    TITLE    = "Tool"
    SUBTITLE = ""
    ICON     = "\U0001f4c4"
    BTN_TEXT = "Run"

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app    = app
        self.worker = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_scrollable_body()
        self._build_footer()
        self.build_ui()

    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color=CLR_SURFACE, corner_radius=0)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkFrame(hdr, fg_color=CLR_PRIMARY, width=4, corner_radius=0
                     ).grid(row=0, column=0, sticky="nsew", rowspan=2)

        inner = ctk.CTkFrame(hdr, fg_color="transparent")
        inner.grid(row=0, column=1, sticky="ew", padx=(12, 12), pady=(8, 7))

        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(anchor="w")

        ctk.CTkLabel(
            title_row,
            text=self.ICON,
            font=("Segoe UI", 18),
            text_color=CLR_PRIMARY
        ).pack(side="left", padx=(0, 8))

        self._header_title_lbl = ctk.CTkLabel(
            title_row,
            text=self.TITLE,
            font=FONT_TITLE,
            text_color=CLR_TEXT
        )
        self._header_title_lbl.pack(side="left")

        if self.SUBTITLE:
            self._header_subtitle_lbl = ctk.CTkLabel(
                inner,
                text=self.SUBTITLE,
                font=FONT_SUBTITLE,
                text_color=CLR_MUTED,
                anchor="w"
            )
            self._header_subtitle_lbl.pack(anchor="w", pady=(1, 0))
        else:
            self._header_subtitle_lbl = None

        ctk.CTkFrame(hdr, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=1, column=0, columnspan=2, sticky="ew")

    def _build_scrollable_body(self):
        self.body = ctk.CTkScrollableFrame(
            self,
            fg_color=CLR_BG,
            scrollbar_button_color=CLR_BORDER,
            scrollbar_button_hover_color=CLR_BORDER_H,
            corner_radius=0
        )
        self.body.grid(row=1, column=0, sticky="nsew")
        self.body.grid_columnconfigure(0, weight=1)

    def _build_footer(self):
        footer = ctk.CTkFrame(self, fg_color=CLR_SURFACE, corner_radius=0)
        footer.grid(row=2, column=0, sticky="ew")
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(footer, fg_color=CLR_BORDER, height=1, corner_radius=0
                     ).grid(row=0, column=0, columnspan=2, sticky="ew")

        inner = ctk.CTkFrame(footer, fg_color="transparent")
        inner.grid(row=1, column=0, sticky="ew", padx=20, pady=12)
        inner.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(
            inner, height=6, corner_radius=3,
            fg_color=CLR_BORDER, progress_color=CLR_PRIMARY
        )
        self.progress_bar.grid(row=0, column=0, sticky="ew", padx=(0, 14))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            inner, text="Ready",
            font=FONT_SMALL, text_color=CLR_MUTED, anchor="w"
        )
        self.status_label.grid(row=1, column=0, sticky="w", pady=(3, 0))

        self.process_btn = ctk.CTkButton(
            inner, text=self.BTN_TEXT,
            command=self.start_processing,
            fg_color=CLR_PRIMARY, hover_color=CLR_PRIMARY_H,
            text_color="#0f1117",
            height=40, width=170,
            corner_radius=10,
            font=("Segoe UI", 13, "bold")
        )
        self.process_btn.grid(row=0, column=1, rowspan=2, sticky="e")

    def _attach_dnd(self, entry: ctk.CTkEntry, card: ctk.CTkFrame, is_dir: bool = False):
        """
        Register *card* and *entry* as DnD drop targets that populate *entry*.
        Does nothing if tkinterdnd2 is not installed.
        """
        if not _HAS_DND:
            return

        def _on_drop(event, _e=entry, _c=card):
            path = _parse_dnd_path(event.data)
            if path:
                _e.delete(0, "end")
                _e.insert(0, path)
                _c.configure(border_color=CLR_PRIMARY)
                _c.after(600, lambda: _c.configure(border_color=CLR_BORDER))
                self.set_status(f"\U0001f4c2  Dropped: {path.split('/')[-1].split(chr(92))[-1]}")
                if hasattr(self, "on_input_dropped"):
                    self.on_input_dropped(path)

        for widget in (card, entry):
            try:
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", _on_drop)
            except Exception:
                pass

    def section_label(self, text: str, row: int, pady=(14, 4)):
        ctk.CTkLabel(
            self.body, text=text,
            font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w"
        ).grid(row=row, column=0, sticky="w", padx=20, pady=pady)

    def file_row(self, row: int, placeholder_key: str, browse_cmd,
                 label_key: str, is_dir: bool = False) -> ctk.CTkEntry:
        """
        Labelled file-picker row with Drag & Drop support.
        Returns the CTkEntry widget.
        """
        from utils.i18n import i18n
        lbl_text = f"{i18n.t(label_key)}{i18n.t('shared.dnd_hint') if _HAS_DND else ''}"
        lbl = ctk.CTkLabel(
            self.body, text=lbl_text,
            font=FONT_LABEL, text_color=CLR_MUTED, anchor="w"
        )
        lbl.grid(row=row, column=0, sticky="w", padx=20, pady=(10, 2))

        card = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        card.grid(row=row + 1, column=0, sticky="ew", padx=20, pady=(0, 4))
        card.grid_columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            card,
            placeholder_text=i18n.t(placeholder_key),
            fg_color="transparent", border_width=0,
            text_color=CLR_TEXT, placeholder_text_color=CLR_MUTED,
            font=FONT_BODY, height=36
        )
        entry.grid(row=0, column=0, sticky="ew", padx=(12, 4), pady=6)

        if _HAS_DND:
            ctk.CTkLabel(
                card, text=i18n.t("shared.drop_icon"), font=("Segoe UI", 12),
                text_color=CLR_MUTED, width=20
            ).grid(row=0, column=1, padx=(0, 2))

        btn = ctk.CTkButton(
            card, text=i18n.t("shared.browse"),
            command=browse_cmd,
            fg_color=CLR_BORDER, hover_color=CLR_BORDER_H,
            text_color=CLR_TEXT,
            width=80, height=30, corner_radius=7,
            font=FONT_BODY
        )
        btn.grid(row=0, column=2 if _HAS_DND else 1, padx=(0, 6), pady=6)

        self._attach_dnd(entry, card, is_dir=is_dir)

        if not hasattr(self, "_file_rows"):
            self._file_rows = []
        self._file_rows.append({
            "label": lbl, "label_key": label_key,
            "entry": entry, "placeholder_key": placeholder_key,
            "btn": btn, "btn_key": "shared.browse"
        })

        return entry

    def info_card(self, row: int, text: str):
        card = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD2, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        card.grid(row=row, column=0, sticky="ew", padx=20, pady=(8, 4))
        ctk.CTkLabel(
            card, text=text,
            font=FONT_BODY, text_color=CLR_MUTED,
            wraplength=600, justify="left", anchor="w"
        ).pack(padx=14, pady=12, fill="both")

    def set_status(self, text: str, color: str = CLR_MUTED):
        self.status_label.configure(text=text, text_color=color)

    def set_ui_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        self.process_btn.configure(state=state)

    def auto_generate_output(self, input_path: str, suffix: str, ext: str = ".pdf"):
        """
        Safely generates and auto-fills an output path.
        Only overwrites the output entry if it is currently empty OR if its
        current text matches the previously auto-generated path.
        A user-typed custom path will never be overwritten.
        """
        import pathlib
        if getattr(self, "output_entry", None):
            current = self.output_entry.get().strip()
            last = getattr(self, "_last_auto_generated_path", None)
            if not current or (last and current == last):
                p = pathlib.Path(input_path)
                new_name = f"{p.stem}{suffix}{ext}"
                new_out = p.with_name(new_name)
                self._last_auto_generated_path = str(new_out)
                self.output_entry.delete(0, "end")
                self.output_entry.insert(0, str(new_out))

    def build_ui(self):
        """Populate self.body with tool-specific widgets."""
        pass

    def start_processing(self):
        """Override to start the background worker."""
        pass

    def apply_language(self):
        """
        Called by App.toggle_language() to live-update all text in this frame.
        Subclasses should override this to update their labels/buttons.
        The base implementation updates the shared header title, subtitle,
        status label, and the action button.
        """
        self._apply_base_language()

    def _apply_base_language(self):
        """Update the shared header/footer widgets to the current language."""
        from utils.i18n import i18n
        anchor = "e" if i18n.is_rtl() else "w"

        title_key = getattr(self, "TITLE_KEY", None)
        if title_key and getattr(self, "_header_title_lbl", None):
            self._header_title_lbl.configure(text=i18n.t(title_key))

        sub_key = getattr(self, "SUBTITLE_KEY", None)
        if sub_key and getattr(self, "_header_subtitle_lbl", None):
            self._header_subtitle_lbl.configure(
                text=i18n.t(sub_key),
                anchor=anchor
            )

        btn_key = getattr(self, "BTN_KEY", None)
        if btn_key:
            self.process_btn.configure(text=i18n.t(btn_key))

        self.status_label.configure(text=i18n.t("shared.ready"))

        for row_data in getattr(self, "_file_rows", []):
            lbl_text = f"{i18n.t(row_data['label_key'])}{i18n.t('shared.dnd_hint') if _HAS_DND else ''}"
            row_data["label"].configure(text=lbl_text, anchor=anchor)
            row_data["entry"].configure(placeholder_text=i18n.t(row_data["placeholder_key"]))
            row_data["btn"].configure(text=i18n.t(row_data["btn_key"]))

    def set_rtl_layout(self, is_rtl: bool):
        """Recursively update layout anchors based on RTL/LTR mode."""
        pass

    def poll_queue(self, success_msg: str = "Done!"):
        from utils.i18n import i18n
        try:
            while True:
                msg = self.worker.queue.get_nowait()
                if msg[0] == "progress":
                    _, cur, total, text = msg
                    self.progress_bar.set(cur / total if total else 0)
                    self.set_status(text)
                elif msg[0] == "done":
                    self.progress_bar.set(1)
                    self.set_status("Complete \u2713", CLR_SUCCESS)
                    messagebox.showinfo(i18n.t("shared.complete"), success_msg)
                    self.set_ui_enabled(True)
                    return
                elif msg[0] == "error":
                    _, err, tb = msg
                    self.progress_bar.set(0)
                    self.set_status(f"{i18n.t('shared.error')}: {err}", CLR_ERROR)
                    messagebox.showerror(i18n.t("shared.error"), str(err))
                    self.set_ui_enabled(True)
                    return
        except queue.Empty:
            pass
        self.app.after(100, lambda: self.poll_queue(success_msg))
