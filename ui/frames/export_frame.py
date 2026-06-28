"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.image_exporter import export_pages
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class ExportFrame(BaseToolFrame):
    TITLE        = "Export as Images"
    SUBTITLE     = "Convert PDF pages to PNG or JPEG images"
    ICON         = "\U0001f5bc"
    BTN_TEXT     = "\U0001f5bc  Export Images"
    TITLE_KEY    = "exp.title"
    SUBTITLE_KEY = "exp.subtitle"
    BTN_KEY      = "exp.btn"

    def build_ui(self):
        row = 0

        self.input_entry  = self.file_row(row, "shared.select_input",     self.browse_input,  "shared.input_pdf")
        row += 2
        self.output_entry = self.file_row(row, "exp.select_output_folder", self.browse_output, "exp.output_folder", is_dir=True)
        row += 2

        self.lbl_settings = ctk.CTkLabel(self.body, text=i18n.t("exp.settings"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_settings.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        settings = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                 border_color=CLR_BORDER, border_width=1)
        settings.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))
        settings.grid_columnconfigure(1, weight=1)
        row += 1

        self.lbl_format = ctk.CTkLabel(settings, text=i18n.t("exp.format"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_format.grid(row=0, column=0, padx=(16, 10), pady=(14, 8), sticky="w")
        self.fmt_var = ctk.StringVar(value="png")
        fmt_row = ctk.CTkFrame(settings, fg_color="transparent")
        fmt_row.grid(row=0, column=1, sticky="w", pady=(14, 8))

        rb_style = dict(font=FONT_BODY, text_color=CLR_TEXT,
                        fg_color=CLR_ACCENT, hover_color=CLR_ACCENT,
                        border_color=CLR_BORDER)
        ctk.CTkRadioButton(fmt_row, text="PNG",  variable=self.fmt_var, value="png",  **rb_style).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(fmt_row, text="JPEG", variable=self.fmt_var, value="jpg",  **rb_style).pack(side="left")

        self.lbl_dpi = ctk.CTkLabel(settings, text=i18n.t("exp.dpi"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_dpi.grid(row=1, column=0, padx=(16, 10), pady=(8, 8), sticky="w")
        dpi_row = ctk.CTkFrame(settings, fg_color="transparent")
        dpi_row.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(8, 8))
        dpi_row.grid_columnconfigure(0, weight=1)
        self.dpi_lbl = ctk.CTkLabel(dpi_row, text="300 dpi", font=FONT_BODY, text_color=CLR_TEXT, width=65, anchor="e")
        self.dpi_lbl.grid(row=0, column=1)
        self.dpi_slider = ctk.CTkSlider(dpi_row, from_=72, to=600,
                                         fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT,
                                         command=lambda v: self.dpi_lbl.configure(text=f"{int(v)} dpi"))
        self.dpi_slider.set(300)
        self.dpi_slider.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.lbl_range = ctk.CTkLabel(settings, text=i18n.t("exp.range"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_range.grid(row=2, column=0, padx=(16, 10), pady=(8, 14), sticky="w")
        self.range_var = ctk.StringVar()
        self.entry_range = ctk.CTkEntry(settings, textvariable=self.range_var,
                     placeholder_text=i18n.t("exp.range_placeholder"),
                     fg_color=CLR_BORDER, border_width=0,
                     text_color=CLR_TEXT, font=FONT_BODY, height=34)
        self.entry_range.grid(row=2, column=1, sticky="ew", padx=(0, 16), pady=(8, 14))

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"

        self.lbl_settings.configure(text=i18n.t("exp.settings"), anchor=anchor)
        self.lbl_format.configure(text=i18n.t("exp.format"), anchor=anchor)
        self.lbl_dpi.configure(text=i18n.t("exp.dpi"), anchor=anchor)
        self.lbl_range.configure(text=i18n.t("exp.range"), anchor=anchor)
        self.entry_range.configure(placeholder_text=i18n.t("exp.range_placeholder"))

    def browse_input(self):
        p = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")])
        if p:
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, p)

    def browse_output(self):
        p = filedialog.askdirectory()
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        inp = self.input_entry.get().strip()
        out = self.output_entry.get().strip()
        if not inp or not out:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
            return
        page_range = self.range_var.get().strip() or "all"
        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)
        self.worker = Worker(target=export_pages, kwargs={
            "input_path": inp, "output_dir": out,
            "fmt": self.fmt_var.get(),
            "dpi": int(self.dpi_slider.get()),
            "page_range": page_range,
        })
        self.worker.start()
        self.poll_queue(i18n.t("exp.success"))
