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
from core.splitter import split_pdf
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    CLR_SUCCESS, CLR_ERROR,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class SplitFrame(BaseToolFrame):
    TITLE        = "Split / Extract Pages"
    SUBTITLE     = "Extract a range of pages into a new PDF"
    ICON         = "\u2702"
    BTN_TEXT     = "\u2702  Extract Pages"
    TITLE_KEY    = "split.title"
    SUBTITLE_KEY = "split.subtitle"
    BTN_KEY      = "split.btn"

    _OUTPUT_SUFFIX = "_extracted"

    def build_ui(self):
        self._input_paths: list[str] = []
        row = 0

        self.input_entry = self.file_row(row, "shared.select_input", self.browse_input, "shared.input_pdf")
        row += 2

        self.output_entry = self.file_row(row, "shared.select_output", self.browse_output, "shared.output_pdf")
        row += 2

        self.lbl_range = ctk.CTkLabel(self.body, text=i18n.t("split.range"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_range.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                             border_color=CLR_BORDER, border_width=1)
        card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=16, pady=14)

        self.lbl_from = ctk.CTkLabel(inner, text=i18n.t("split.from_page"), font=FONT_LABEL, text_color=CLR_MUTED)
        self.lbl_from.grid(row=0, column=0, padx=(0, 8))
        self.start_var = ctk.StringVar(value="1")
        ctk.CTkEntry(inner, textvariable=self.start_var, width=80, height=34,
                     fg_color=CLR_BORDER, border_width=0, text_color=CLR_TEXT,
                     font=FONT_BODY, justify="center"
                     ).grid(row=0, column=1, padx=(0, 20))

        self.lbl_to = ctk.CTkLabel(inner, text=i18n.t("split.to_page"), font=FONT_LABEL, text_color=CLR_MUTED)
        self.lbl_to.grid(row=0, column=2, padx=(0, 8))
        self.end_var = ctk.StringVar(value="1")
        ctk.CTkEntry(inner, textvariable=self.end_var, width=80, height=34,
                     fg_color=CLR_BORDER, border_width=0, text_color=CLR_TEXT,
                     font=FONT_BODY, justify="center"
                     ).grid(row=0, column=3)

        row += 1

        info_card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10, border_color=CLR_BORDER, border_width=1)
        info_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(8, 4))
        self.lbl_hint = ctk.CTkLabel(info_card, text=i18n.t("split.hint"), font=FONT_BODY, text_color=CLR_MUTED, wraplength=600, justify="left", anchor="w")
        self.lbl_hint.pack(padx=14, pady=12, fill="both")

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"
        self.lbl_range.configure(text=i18n.t("split.range"), anchor=anchor)
        self.lbl_from.configure(text=i18n.t("split.from_page"))
        self.lbl_to.configure(text=i18n.t("split.to_page"))
        self.lbl_hint.configure(text=i18n.t("split.hint"), anchor=anchor, justify="right" if i18n.is_rtl() else "left")

    def browse_input(self):
        paths = filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")])
        if paths:
            self._set_input_paths(list(paths))

    def on_input_dropped(self, path: str):
        self._set_input_paths([path])

    def _set_input_paths(self, paths: list[str]):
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
        p = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def start_processing(self):
        if not self._input_paths:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
            return
        try:
            start = int(self.start_var.get())
            end   = int(self.end_var.get())
        except ValueError:
            messagebox.showerror(i18n.t("split.title"), i18n.t("split.invalid_pages"))
            return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

        shared_kwargs = {
            "start_page": start,
            "end_page":   end,
        }

        if len(self._input_paths) == 1:
            out = self.output_entry.get().strip()
            if not out:
                messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
                self.set_ui_enabled(True)
                return
            self.worker = Worker(
                target=split_pdf,
                kwargs={"input_path": self._input_paths[0], "output_path": out, **shared_kwargs}
            )
            self.worker.start()
            self.poll_queue(i18n.t("split.success"))
        else:
            self.worker = Worker(
                target=self._run_bulk,
                kwargs={"paths": self._input_paths, **shared_kwargs}
            )
            self.worker.start()
            self._poll_bulk_queue()

    @staticmethod
    def _run_bulk(paths: list[str], start_page: int, end_page: int,
                  progress_callback=None):
        ok_files:   list[str]             = []
        fail_files: list[tuple[str, str]] = []
        total = len(paths)

        for idx, inp in enumerate(paths, start=1):
            p   = pathlib.Path(inp)
            out = str(p.with_name(f"{p.stem}_extracted.pdf"))

            if progress_callback:
                progress_callback(
                    idx, total,
                    i18n.t("shared.bulk_processing").format(cur=idx, total=total)
                )
            try:
                split_pdf(
                    input_path=inp, output_path=out,
                    start_page=start_page, end_page=end_page,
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
                    summary = i18n.t("shared.bulk_done").format(ok=ok_count, fail=fail_count)
                    self.set_status(summary, CLR_SUCCESS if fail_count == 0 else CLR_ERROR)
                    if fail_count > 0:
                        lines = [f"\u2022 {os.path.basename(p)}: {e}" for p, e in result["fail"]]
                        messagebox.showwarning(
                            i18n.t("shared.bulk_failed_title"),
                            summary + "\n\n" + "\n".join(lines)
                        )
                    else:
                        messagebox.showinfo(i18n.t("split.success"), summary)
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
