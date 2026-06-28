"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.image_to_pdf import images_to_pdf
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class ImgToPdfFrame(BaseToolFrame):
    TITLE        = "Images to PDF"
    SUBTITLE     = "Convert multiple images into a single PDF document"
    ICON         = "\U0001f4f8"
    BTN_TEXT     = "\U0001f4f8  Convert to PDF"
    TITLE_KEY    = "img2pdf.title"
    SUBTITLE_KEY = "img2pdf.subtitle"
    BTN_KEY      = "img2pdf.btn"

    def build_ui(self):
        self.image_list = []
        row = 0

        self.lbl_input = ctk.CTkLabel(self.body, text=i18n.t("img2pdf.input_images"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_input.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        in_card = ctk.CTkFrame(self.body, fg_color="transparent")
        in_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 14))
        in_card.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(in_card, placeholder_text=i18n.t("img2pdf.select_images"),
                                        fg_color=CLR_CARD, border_color=CLR_BORDER, border_width=1,
                                        text_color=CLR_TEXT, font=FONT_BODY, height=38, state="disabled")
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.btn_browse_in = ctk.CTkButton(in_card, text=i18n.t("shared.browse"), command=self.browse_input,
                                            fg_color=CLR_BORDER, hover_color="#3d4a70", text_color=CLR_TEXT,
                                            font=FONT_BODY, width=90, height=38, corner_radius=6)
        self.btn_browse_in.grid(row=0, column=1)
        row += 1

        self.output_entry = self.file_row(row, "shared.select_output", self.browse_output, "shared.output_pdf")
        row += 2

        self.lbl_settings = ctk.CTkLabel(self.body, text=i18n.t("img2pdf.settings"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_settings.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        settings = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                 border_color=CLR_BORDER, border_width=1)
        settings.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))
        settings.grid_columnconfigure(1, weight=1)
        row += 1

        self.keep_quality_var = ctk.BooleanVar(value=True)
        self.chk_keep_quality = ctk.CTkCheckBox(settings, text=i18n.t("img2pdf.keep_quality"),
                        variable=self.keep_quality_var, command=self._toggle_quality_slider,
                        font=FONT_BODY, text_color=CLR_TEXT,
                        fg_color=CLR_ACCENT, hover_color=CLR_ACCENT,
                        border_color=CLR_BORDER)
        self.chk_keep_quality.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(14, 8))

        self.lbl_quality = ctk.CTkLabel(settings, text=i18n.t("img2pdf.quality"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
        self.lbl_quality.grid(row=1, column=0, padx=(16, 10), pady=(8, 14), sticky="w")

        q_row = ctk.CTkFrame(settings, fg_color="transparent")
        q_row.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(8, 14))
        q_row.grid_columnconfigure(0, weight=1)

        self.quality_slider = ctk.CTkSlider(q_row, from_=10, to=100, command=self._update_quality,
                                              fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT,
                                              state="disabled")
        self.quality_slider.set(85)
        self.quality_slider.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.quality_lbl = ctk.CTkLabel(q_row, text="85%", font=FONT_BODY, text_color=CLR_MUTED, width=45, anchor="e")
        self.quality_lbl.grid(row=0, column=1)

    def _toggle_quality_slider(self):
        state = "disabled" if self.keep_quality_var.get() else "normal"
        text_color = CLR_MUTED if self.keep_quality_var.get() else CLR_TEXT
        self.quality_slider.configure(state=state)
        self.quality_lbl.configure(text_color=text_color)
        self.lbl_quality.configure(text_color=text_color)

    def _update_quality(self, v):
        self.quality_lbl.configure(text=f"{int(v)}%")

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"

        self.lbl_input.configure(text=i18n.t("img2pdf.input_images"), anchor=anchor)
        self.btn_browse_in.configure(text=i18n.t("shared.browse"))

        if not self.image_list:
            self.input_entry.configure(state="normal")
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, i18n.t("img2pdf.select_images"))
            self.input_entry.configure(state="disabled")
        else:
            self._update_entry_text()

        self.lbl_settings.configure(text=i18n.t("img2pdf.settings"), anchor=anchor)
        self.chk_keep_quality.configure(text=i18n.t("img2pdf.keep_quality"))
        self.lbl_quality.configure(text=i18n.t("img2pdf.quality"), anchor=anchor)

    def _update_entry_text(self):
        self.input_entry.configure(state="normal")
        self.input_entry.delete(0, "end")
        text = i18n.t("img2pdf.selected_count").format(len(self.image_list))
        self.input_entry.insert(0, text)
        self.input_entry.configure(state="disabled")

    def browse_input(self):
        paths = filedialog.askopenfilenames(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff")])
        if paths:
            self.image_list = list(paths)
            self._update_entry_text()
            self._auto_fill_output()

    def _auto_fill_output(self):
        if not self.image_list:
            return
        first_file = self.image_list[0]
        base_dir = os.path.dirname(first_file)
        name = os.path.splitext(os.path.basename(first_file))[0]
        new_out = os.path.join(base_dir, f"{name}_output.pdf").replace("\\", "/")

        self.output_entry.delete(0, "end")
        self.output_entry.insert(0, new_out)

    def browse_output(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        out = self.output_entry.get().strip()
        if not self.image_list or not out:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
            return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)
        self.worker = Worker(target=images_to_pdf, kwargs={
            "image_paths": self.image_list,
            "output_path": out,
            "keep_original_quality": self.keep_quality_var.get(),
            "quality_score": int(self.quality_slider.get()),
        })
        self.worker.start()
        self.poll_queue(i18n.t("img2pdf.success"))
