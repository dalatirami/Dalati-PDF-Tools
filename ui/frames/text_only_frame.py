"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import queue
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.text_only import strip_images_from_pdf, extract_text
from utils.async_worker import Worker
from ui.widgets.base_frame import (
    BaseToolFrame, CLR_CARD, CLR_BORDER, CLR_BORDER_H,
    CLR_MUTED, CLR_TEXT, CLR_ACCENT, CLR_SUCCESS, CLR_ERROR,
    CLR_PRIMARY, CLR_PRIMARY_H, FONT_LABEL, FONT_BODY
)
from utils.i18n import i18n


class TextOnlyFrame(BaseToolFrame):
    TITLE        = "Text-Only PDF"
    SUBTITLE     = "Strip images or extract plain text from any PDF"
    ICON         = "\U0001f4dd"
    BTN_TEXT     = "\U0001f4dd  Process"
    TITLE_KEY    = "txt.title"
    SUBTITLE_KEY = "txt.subtitle"
    BTN_KEY      = "txt.btn"

    MODE_PDF = "pdf"
    MODE_TXT = "txt"

    def build_ui(self):
        row = 0

        self.input_entry = self.file_row(
            row, "shared.select_input", self.browse_input, "shared.input_pdf"
        )
        row += 2

        self.lbl_mode = ctk.CTkLabel(
            self.body, text=i18n.t("txt.mode_label"),
            font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w"
        )
        self.lbl_mode.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        mode_card = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        mode_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 6))
        mode_card.grid_columnconfigure((0, 1), weight=1)
        row += 1

        self._mode_var = ctk.StringVar(value=self.MODE_PDF)

        self.rb_pdf = ctk.CTkRadioButton(
            mode_card,
            text=i18n.t("txt.mode_pdf"),
            variable=self._mode_var,
            value=self.MODE_PDF,
            command=self._on_mode_change,
            font=FONT_BODY, text_color=CLR_TEXT,
            fg_color=CLR_PRIMARY, hover_color=CLR_PRIMARY_H,
            border_color=CLR_BORDER
        )
        self.rb_pdf.grid(row=0, column=0, sticky="w", padx=20, pady=14)

        self.rb_txt = ctk.CTkRadioButton(
            mode_card,
            text=i18n.t("txt.mode_txt"),
            variable=self._mode_var,
            value=self.MODE_TXT,
            command=self._on_mode_change,
            font=FONT_BODY, text_color=CLR_TEXT,
            fg_color=CLR_PRIMARY, hover_color=CLR_PRIMARY_H,
            border_color=CLR_BORDER
        )
        self.rb_txt.grid(row=0, column=1, sticky="w", padx=20, pady=14)

        self.output_entry = self.file_row(
            row, "shared.select_output", self.browse_output, "shared.output_pdf"
        )
        row += 2

        info_card = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        info_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(8, 4))
        self.lbl_hint = ctk.CTkLabel(
            info_card, text=i18n.t("txt.hint_pdf"),
            font=FONT_BODY, text_color=CLR_MUTED,
            wraplength=600, justify="left", anchor="w"
        )
        self.lbl_hint.pack(padx=14, pady=12, fill="both")

    def apply_language(self):
        super().apply_language()
        anchor  = "e" if i18n.is_rtl() else "w"
        justify = "right" if i18n.is_rtl() else "left"

        self.lbl_mode.configure(text=i18n.t("txt.mode_label"), anchor=anchor)
        self.rb_pdf.configure(text=i18n.t("txt.mode_pdf"))
        self.rb_txt.configure(text=i18n.t("txt.mode_txt"))
        self._update_hint_label()
        self.lbl_hint.configure(anchor=anchor, justify=justify)

    def _is_pdf_mode(self) -> bool:
        return self._mode_var.get() == self.MODE_PDF

    def _update_hint_label(self):
        key = "txt.hint_pdf" if self._is_pdf_mode() else "txt.hint_txt"
        self.lbl_hint.configure(text=i18n.t(key))

    def _on_mode_change(self):
        """When the user switches mode, clear the output entry and re-generate it."""
        self._update_hint_label()
        inp = self.input_entry.get().strip()
        if inp:
            self.output_entry.delete(0, "end")
            if self._is_pdf_mode():
                self.auto_generate_output(inp, "_textonly", ext=".pdf")
            else:
                self.auto_generate_output(inp, "_text", ext=".txt")

    def browse_input(self):
        p = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if p:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, p)
            if self._is_pdf_mode():
                self.auto_generate_output(p, "_textonly", ext=".pdf")
            else:
                self.auto_generate_output(p, "_text", ext=".txt")

    def on_input_dropped(self, path):
        if self._is_pdf_mode():
            self.auto_generate_output(path, "_textonly", ext=".pdf")
        else:
            self.auto_generate_output(path, "_text", ext=".txt")

    def browse_output(self):
        if self._is_pdf_mode():
            p = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF Document", "*.pdf")]
            )
        else:
            p = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text file", "*.txt")]
            )
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        inp = self.input_entry.get().strip()
        out = self.output_entry.get().strip()
        if not inp or not out:
            messagebox.showwarning(
                i18n.t("shared.missing_fields"),
                i18n.t("shared.missing_fields_msg")
            )
            return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

        if self._is_pdf_mode():
            self.worker = Worker(
                target=strip_images_from_pdf,
                kwargs={"input_path": inp, "output_path": out}
            )
            self.worker.start()
            self.poll_queue(i18n.t("txt.success_pdf"))
        else:
            # extract_text returns a (bool, message) tuple — requires custom queue handler
            self.worker = Worker(
                target=extract_text,
                kwargs={"input_path": inp, "output_path": out}
            )
            self.worker.start()
            self._poll_text_queue()

    def _poll_text_queue(self):
        """Custom queue handler for extract_text's (success, message) tuple."""
        try:
            while True:
                msg = self.worker.queue.get_nowait()
                if msg[0] == "progress":
                    _, cur, total, text = msg
                    self.progress_bar.set(cur / total if total else 0)
                    self.set_status(text)
                elif msg[0] == "done":
                    result = msg[1]
                    self.set_ui_enabled(True)
                    if isinstance(result, tuple):
                        success, detail_msg = result
                        if success:
                            self.progress_bar.set(1)
                            self.set_status(i18n.t("txt.success_txt"), CLR_SUCCESS)
                            messagebox.showinfo(i18n.t("txt.success_txt"), detail_msg)
                        else:
                            self.progress_bar.set(0)
                            self.set_status(i18n.t("txt.no_text_found"), CLR_ERROR)
                            messagebox.showwarning(i18n.t("txt.extraction_failed"), detail_msg)
                    else:
                        self.progress_bar.set(1)
                        self.set_status(i18n.t("txt.success_txt"), CLR_SUCCESS)
                        messagebox.showinfo(i18n.t("txt.success"), i18n.t("txt.success_txt"))
                    return
                elif msg[0] == "error":
                    _, err, tb = msg
                    self.progress_bar.set(0)
                    self.set_status(f"Error: {err}", CLR_ERROR)
                    messagebox.showerror(i18n.t("shared.error"), str(err))
                    self.set_ui_enabled(True)
                    return
        except queue.Empty:
            pass
        self.app.after(100, self._poll_text_queue)
