"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.ocr import ocr_pdf
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class OCRFrame(BaseToolFrame):
    TITLE        = "OCR \u2014 Make Searchable"
    SUBTITLE     = "Convert scanned PDFs into text-searchable documents"
    ICON         = "\U0001f50d"
    BTN_TEXT     = "\U0001f50d  Run OCR"
    TITLE_KEY    = "ocr.title"
    SUBTITLE_KEY = "ocr.subtitle"
    BTN_KEY      = "ocr.btn"

    def build_ui(self):
        row = 0

        self.input_entry  = self.file_row(row, "ocr.select_input",   self.browse_input,  "shared.input_pdf")
        row += 2
        self.output_entry = self.file_row(row, "shared.select_output",   self.browse_output, "shared.output_pdf")
        row += 2

        self.lbl_settings = ctk.CTkLabel(self.body, text=i18n.t("ocr.settings"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_settings.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        settings = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                 border_color=CLR_BORDER, border_width=1)
        settings.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))
        settings.grid_columnconfigure(1, weight=1)
        row += 1

        self.lbl_lang = ctk.CTkLabel(settings, text=i18n.t("ocr.lang"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_lang.grid(row=0, column=0, padx=(16, 10), pady=(14, 8), sticky="w")
        self.lang_var = ctk.StringVar(value="eng")
        self.entry_lang = ctk.CTkEntry(settings, textvariable=self.lang_var,
                     placeholder_text=i18n.t("ocr.lang_placeholder"),
                     fg_color=CLR_BORDER, border_width=0,
                     text_color=CLR_TEXT, font=FONT_BODY, height=34)
        self.entry_lang.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=(14, 8))

        self.lbl_dpi = ctk.CTkLabel(settings, text=i18n.t("ocr.dpi"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_dpi.grid(row=1, column=0, padx=(16, 10), pady=(8, 14), sticky="w")
        dpi_row = ctk.CTkFrame(settings, fg_color="transparent")
        dpi_row.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(8, 14))
        dpi_row.grid_columnconfigure(0, weight=1)
        self.dpi_lbl = ctk.CTkLabel(dpi_row, text="300 dpi", font=FONT_BODY, text_color=CLR_TEXT, width=65, anchor="e")
        self.dpi_lbl.grid(row=0, column=1)
        self.dpi_var = ctk.IntVar(value=300)
        ctk.CTkSlider(dpi_row, from_=150, to=600, variable=self.dpi_var,
                       fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT,
                       command=lambda v: self.dpi_lbl.configure(text=f"{int(v)} dpi")
                       ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        info_card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10, border_color=CLR_BORDER, border_width=1)
        info_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(8, 4))
        self.lbl_hint = ctk.CTkLabel(info_card, text=i18n.t("ocr.hint"), font=FONT_BODY, text_color=CLR_MUTED, wraplength=600, justify="left", anchor="w")
        self.lbl_hint.pack(padx=14, pady=12, fill="both")

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"
        justify = "right" if i18n.is_rtl() else "left"

        self.lbl_settings.configure(text=i18n.t("ocr.settings"), anchor=anchor)
        self.lbl_lang.configure(text=i18n.t("ocr.lang"), anchor=anchor)
        self.entry_lang.configure(placeholder_text=i18n.t("ocr.lang_placeholder"))
        self.lbl_dpi.configure(text=i18n.t("ocr.dpi"), anchor=anchor)
        self.lbl_hint.configure(text=i18n.t("ocr.hint"), anchor=anchor, justify=justify)

    def browse_input(self):
        p = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if p:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, p)
            self.auto_generate_output(p, "_searchable")

    def on_input_dropped(self, path):
        self.auto_generate_output(path, "_searchable")

    def browse_output(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        inp = self.input_entry.get().strip()
        out = self.output_entry.get().strip()
        if not inp or not out:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
            return
        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)
        self.worker = Worker(target=ocr_pdf, kwargs={
            "input_path": inp, "output_path": out,
            "language": self.lang_var.get().strip() or "eng",
            "dpi": self.dpi_var.get(),
        })
        self.worker.start()
        self.poll_queue(i18n.t("ocr.success"))
