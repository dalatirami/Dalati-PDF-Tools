"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.merger import merge_pdfs
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_CARD2, CLR_BORDER,
                                    CLR_BORDER_H, CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    CLR_ERROR, FONT_LABEL, FONT_BODY, FONT_MONO)
from utils.i18n import i18n


class MergeFrame(BaseToolFrame):
    TITLE        = "Merge PDFs"
    SUBTITLE     = "Combine multiple PDF files into one"
    ICON         = "\U0001f517"
    BTN_TEXT     = "\U0001f517  Merge PDFs"
    TITLE_KEY    = "merge.title"
    SUBTITLE_KEY = "merge.subtitle"
    BTN_KEY      = "merge.btn"

    def build_ui(self):
        self.file_list = []
        row = 0

        self.lbl_section = ctk.CTkLabel(self.body, text=i18n.t("merge.section"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_section.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        list_card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                  border_color=CLR_BORDER, border_width=1)
        list_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 4))
        list_card.grid_columnconfigure(0, weight=1)
        row += 1

        self.listbox = ctk.CTkTextbox(list_card, height=170, fg_color="transparent",
                                       font=FONT_MONO, text_color=CLR_TEXT,
                                       border_width=0, state="disabled")
        self.listbox.pack(fill="both", padx=12, pady=(10, 0))

        ctrl = ctk.CTkFrame(list_card, fg_color="transparent")
        ctrl.pack(fill="x", padx=12, pady=(6, 12))

        def _small_btn(parent, text, cmd, fg, hv):
            return ctk.CTkButton(parent, text=text, command=cmd, fg_color=fg, hover_color=hv,
                                 text_color=CLR_TEXT, height=28, corner_radius=7,
                                 font=FONT_BODY)

        self.btn_add    = _small_btn(ctrl, i18n.t("merge.add"),    self.add_files,   CLR_BORDER,  CLR_BORDER_H)
        self.btn_add.pack(side="left", padx=(0, 5))

        self.btn_up     = _small_btn(ctrl, i18n.t("merge.up"),     self.move_up,     CLR_CARD2,   CLR_BORDER)
        self.btn_up.pack(side="left", padx=(0, 5))

        self.btn_down   = _small_btn(ctrl, i18n.t("merge.down"),   self.move_down,   CLR_CARD2,   CLR_BORDER)
        self.btn_down.pack(side="left", padx=(0, 5))

        self.btn_remove = _small_btn(ctrl, i18n.t("merge.remove"), self.remove_last, CLR_ERROR,   "#dc2626")
        self.btn_remove.pack(side="right")

        self.output_entry = self.file_row(row, "shared.select_output", self.browse_output, "shared.output_pdf")

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"
        self.lbl_section.configure(text=i18n.t("merge.section"), anchor=anchor)
        self.btn_add.configure(text=i18n.t("merge.add"))
        self.btn_up.configure(text=i18n.t("merge.up"))
        self.btn_down.configure(text=i18n.t("merge.down"))
        self.btn_remove.configure(text=i18n.t("merge.remove"))

    def _refresh(self):
        self.listbox.configure(state="normal")
        self.listbox.delete("0.0", "end")
        for i, p in enumerate(self.file_list, 1):
            self.listbox.insert("end", f"  {i:02d}.  {p}\n")
        self.listbox.configure(state="disabled")

    def add_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if paths:
            was_empty = len(self.file_list) == 0
            self.file_list.extend(paths)
            self._refresh()
            if was_empty:
                self._auto_fill_output()

    def _auto_fill_output(self):
        if not self.file_list:
            return
        first_file = self.file_list[0]
        base_dir = os.path.dirname(first_file)
        new_out = os.path.join(base_dir, "merged_document.pdf").replace("\\", "/")

        self.output_entry.delete(0, "end")
        self.output_entry.insert(0, new_out)

    def move_up(self):
        n = len(self.file_list)
        if n < 2:
            return
        self.file_list[-1], self.file_list[-2] = self.file_list[-2], self.file_list[-1]
        self._refresh()

    def move_down(self):
        n = len(self.file_list)
        if n < 2:
            return
        self.file_list[-1], self.file_list[-2] = self.file_list[-2], self.file_list[-1]
        self._refresh()

    def remove_last(self):
        if self.file_list:
            self.file_list.pop()
            self._refresh()

    def browse_output(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        if not self.file_list:
            messagebox.showwarning(i18n.t("merge.title"), i18n.t("merge.no_files"))
            return
        out = self.output_entry.get().strip()
        if not out:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("merge.choose_output"))
            return
        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)
        self.worker = Worker(target=merge_pdfs, kwargs={
            "input_paths": list(self.file_list),
            "output_path": out,
        })
        self.worker.start()
        self.poll_queue(i18n.t("merge.success"))
