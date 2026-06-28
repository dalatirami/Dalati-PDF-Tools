"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import pathlib
import customtkinter as ctk
from tkinter import filedialog, messagebox
from core.compressor import compress_pdf
from utils.async_worker import Worker
from ui.widgets.base_frame import (
    BaseToolFrame,
    CLR_CARD, CLR_BORDER, CLR_BORDER_H,
    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
    CLR_SUCCESS, CLR_ERROR,
    FONT_LABEL, FONT_BODY,
)
from utils.i18n import i18n


class CompressFrame(BaseToolFrame):
    TITLE        = "Compress PDF"
    SUBTITLE     = "Reduce file size by resampling images"
    ICON         = "\U0001f5dc"
    BTN_TEXT     = "\U0001f5dc  Compress PDF"
    TITLE_KEY    = "compress.title"
    SUBTITLE_KEY = "compress.subtitle"
    BTN_KEY      = "compress.btn"

    _OUTPUT_SUFFIX = "_compressed"

    def build_ui(self):
        self._input_paths: list[str] = []
        row = 0

        self.input_entry = self.file_row(
            row, "shared.select_input", self.browse_input, "shared.input_pdf"
        )
        row += 2

        self.output_entry = self.file_row(
            row, "shared.select_output", self.browse_output, "shared.output_pdf"
        )
        row += 2

        self.lbl_settings = ctk.CTkLabel(
            self.body, text=i18n.t("compress.settings"),
            font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w"
        )
        self.lbl_settings.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        settings = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        settings.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))
        settings.grid_columnconfigure(1, weight=1)
        row += 1

        self.lbl_dpi = ctk.CTkLabel(
            settings, text=i18n.t("compress.dpi"),
            font=FONT_LABEL, text_color=CLR_MUTED, anchor="w"
        )
        self.lbl_dpi.grid(row=0, column=0, padx=(16, 10), pady=(14, 2), sticky="w")
        dpi_row = ctk.CTkFrame(settings, fg_color="transparent")
        dpi_row.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=(14, 2))
        dpi_row.grid_columnconfigure(0, weight=1)
        self.dpi_slider = ctk.CTkSlider(
            dpi_row, from_=72, to=300, command=self._update_dpi,
            fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT
        )
        self.dpi_slider.set(150)
        self.dpi_slider.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.dpi_lbl = ctk.CTkLabel(
            dpi_row, text="150 dpi",
            font=FONT_BODY, text_color=CLR_TEXT, width=60, anchor="e"
        )
        self.dpi_lbl.grid(row=0, column=1)

        self.lbl_quality = ctk.CTkLabel(
            settings, text=i18n.t("compress.quality"),
            font=FONT_LABEL, text_color=CLR_MUTED, anchor="w"
        )
        self.lbl_quality.grid(row=1, column=0, padx=(16, 10), pady=(8, 2), sticky="w")
        q_row = ctk.CTkFrame(settings, fg_color="transparent")
        q_row.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(8, 2))
        q_row.grid_columnconfigure(0, weight=1)
        self.quality_slider = ctk.CTkSlider(
            q_row, from_=10, to=100, command=self._update_quality,
            fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT
        )
        self.quality_slider.set(85)
        self.quality_slider.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.quality_lbl = ctk.CTkLabel(
            q_row, text="85%",
            font=FONT_BODY, text_color=CLR_TEXT, width=60, anchor="e"
        )
        self.quality_lbl.grid(row=0, column=1)

        self.grayscale_var = ctk.BooleanVar(value=False)
        self.chk_grayscale = ctk.CTkCheckBox(
            settings, text=i18n.t("compress.grayscale"),
            variable=self.grayscale_var,
            font=FONT_BODY, text_color=CLR_TEXT,
            fg_color=CLR_ACCENT, hover_color=CLR_ACCENT,
            border_color=CLR_BORDER
        )
        self.chk_grayscale.grid(row=2, column=0, columnspan=2, sticky="w", padx=16, pady=(8, 14))

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"
        self.lbl_settings.configure(text=i18n.t("compress.settings"), anchor=anchor)
        self.lbl_dpi.configure(text=i18n.t("compress.dpi"), anchor=anchor)
        self.lbl_quality.configure(text=i18n.t("compress.quality"), anchor=anchor)
        self.chk_grayscale.configure(text=i18n.t("compress.grayscale"))

    def _update_dpi(self, v):
        self.dpi_lbl.configure(text=f"{int(v)} dpi")

    def _update_quality(self, v):
        self.quality_lbl.configure(text=f"{int(v)}%")

    def browse_input(self):
        """Open a multi-file dialog so the user can select one or many PDFs."""
        paths = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if paths:
            self._set_input_paths(list(paths))

    def on_input_dropped(self, path: str):
        self._set_input_paths([path])

    def _set_input_paths(self, paths: list[str]):
        """
        Update internal state and UI for both single and bulk selections.
          * 1 file  -> show path + auto-generate output filename
          * N files -> show "N PDF files selected" + lock output to auto-mode
        """
        self._input_paths = paths

        self.input_entry.configure(state="normal")
        self.input_entry.delete(0, "end")

        if len(paths) == 1:
            self.input_entry.insert(0, paths[0])
            self.input_entry.configure(state="normal")
            self.output_entry.configure(state="normal")
            self.output_entry.delete(0, "end")
            self.auto_generate_output(paths[0], self._OUTPUT_SUFFIX)
        else:
            label = i18n.t("shared.bulk_n_selected").format(n=len(paths))
            self.input_entry.insert(0, label)
            self.input_entry.configure(state="disabled")
            self.output_entry.configure(state="normal")
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, i18n.t("shared.bulk_auto_output"))
            self.output_entry.configure(state="disabled")

    def browse_output(self):
        if len(self._input_paths) > 1:
            return
        p = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF", "*.pdf")]
        )
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        if not self._input_paths:
            messagebox.showwarning(
                i18n.t("shared.missing_fields"),
                i18n.t("shared.missing_fields_msg")
            )
            return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

        shared_kwargs = {
            "dpi":       int(self.dpi_slider.get()),
            "grayscale": self.grayscale_var.get(),
            "quality":   int(self.quality_slider.get()),
        }

        if len(self._input_paths) == 1:
            out = self.output_entry.get().strip()
            if not out:
                messagebox.showwarning(
                    i18n.t("shared.missing_fields"),
                    i18n.t("shared.missing_fields_msg")
                )
                self.set_ui_enabled(True)
                return
            self.worker = Worker(
                target=compress_pdf,
                kwargs={"input_path": self._input_paths[0], "output_path": out, **shared_kwargs}
            )
            self.worker.start()
            self.poll_queue(i18n.t("compress.success"))
        else:
            self.worker = Worker(
                target=self._run_bulk,
                kwargs={"paths": self._input_paths, **shared_kwargs}
            )
            self.worker.start()
            self._poll_bulk_queue()

    @staticmethod
    def _run_bulk(paths: list[str], dpi: int, grayscale: bool, quality: int,
                  progress_callback=None):
        """
        Iterate over all selected files, calling compress_pdf for each.
        A try/except per file ensures one corrupted PDF doesn't abort the batch.
        Returns a dict {"ok": [...], "fail": [(path, error_str), ...]}
        """
        ok_files: list[str] = []
        fail_files: list[tuple[str, str]] = []
        total = len(paths)

        for idx, inp in enumerate(paths, start=1):
            p = pathlib.Path(inp)
            out = str(p.with_name(f"{p.stem}_compressed.pdf"))

            if progress_callback:
                progress_callback(
                    idx, total,
                    i18n.t("shared.bulk_processing").format(cur=idx, total=total)
                )
            try:
                compress_pdf(
                    input_path=inp,
                    output_path=out,
                    dpi=dpi,
                    grayscale=grayscale,
                    quality=quality,
                )
                ok_files.append(inp)
            except Exception as exc:
                fail_files.append((inp, str(exc)))

        return {"ok": ok_files, "fail": fail_files}

    def _poll_bulk_queue(self):
        import queue
        try:
            while True:
                msg = self.worker.queue.get_nowait()
                if msg[0] == "progress":
                    _, cur, total, text = msg
                    self.progress_bar.set(cur / total if total and total > 0 else 0)
                    self.set_status(text)
                elif msg[0] == "done":
                    result = msg[1]
                    self.set_ui_enabled(True)
                    self.progress_bar.set(1)
                    ok_count   = len(result.get("ok", []))
                    fail_count = len(result.get("fail", []))
                    summary = i18n.t("shared.bulk_done").format(
                        ok=ok_count, fail=fail_count
                    )
                    self.set_status(summary, CLR_SUCCESS if fail_count == 0 else CLR_ERROR)
                    if fail_count > 0:
                        lines = [f"\u2022 {os.path.basename(p)}: {e}"
                                 for p, e in result["fail"]]
                        messagebox.showwarning(
                            i18n.t("shared.bulk_failed_title"),
                            summary + "\n\n" + "\n".join(lines)
                        )
                    else:
                        messagebox.showinfo(i18n.t("compress.success"), summary)
                    return
                elif msg[0] == "error":
                    _, err, tb = msg
                    self.set_ui_enabled(True)
                    self.progress_bar.set(0)
                    self.set_status(f"Error: {err}", CLR_ERROR)
                    messagebox.showerror(i18n.t("shared.error"), str(err))
                    return
        except queue.Empty:
            pass
        self.app.after(100, self._poll_bulk_queue)
