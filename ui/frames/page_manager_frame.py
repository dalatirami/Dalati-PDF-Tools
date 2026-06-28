"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import queue
import pathlib
import customtkinter as ctk
from tkinter import filedialog, messagebox

from core.page_manager import modify_pages
from utils.async_worker import Worker
from utils.i18n import i18n
from ui.widgets.base_frame import (
    BaseToolFrame,
    CLR_BG, CLR_CARD, CLR_CARD2, CLR_BORDER, CLR_BORDER_H,
    CLR_PRIMARY, CLR_PRIMARY_H, CLR_ACCENT,
    CLR_MUTED, CLR_TEXT, CLR_SUCCESS, CLR_ERROR,
    FONT_LABEL, FONT_BODY, FONT_SMALL,
)


class PageManagerFrame(BaseToolFrame):
    TITLE        = "Page Management"
    SUBTITLE     = "Delete, rotate, and auto-crop PDF pages"
    ICON         = "\U0001f4d0"
    BTN_TEXT     = "\U0001f4d0  Apply Changes"
    TITLE_KEY    = "pgm.title"
    SUBTITLE_KEY = "pgm.subtitle"
    BTN_KEY      = "pgm.btn"

    _OUTPUT_SUFFIX = "_modified"
    _ROTATIONS = ["0\u00b0", "90\u00b0", "180\u00b0", "270\u00b0"]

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
            self.body, text=i18n.t("pgm.settings"),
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

        self.lbl_delete = ctk.CTkLabel(
            settings, text=i18n.t("pgm.delete_pages"),
            font=FONT_LABEL, text_color=CLR_MUTED, anchor="w"
        )
        self.lbl_delete.grid(row=0, column=0, padx=(16, 10), pady=(14, 4), sticky="w")

        self.delete_entry = ctk.CTkEntry(
            settings,
            placeholder_text=i18n.t("pgm.delete_placeholder"),
            fg_color=CLR_BORDER, border_width=0,
            text_color=CLR_TEXT, placeholder_text_color=CLR_MUTED,
            font=FONT_BODY, height=34
        )
        self.delete_entry.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=(14, 4))

        self.lbl_rotation = ctk.CTkLabel(
            settings, text=i18n.t("pgm.rotation"),
            font=FONT_LABEL, text_color=CLR_MUTED, anchor="w"
        )
        self.lbl_rotation.grid(row=1, column=0, padx=(16, 10), pady=(4, 4), sticky="w")

        self._rotation_var = ctk.StringVar(value="0\u00b0")
        self.rotation_menu = ctk.CTkSegmentedButton(
            settings,
            values=self._ROTATIONS,
            variable=self._rotation_var,
            font=FONT_BODY,
            fg_color=CLR_BORDER,
            selected_color=CLR_PRIMARY,
            selected_hover_color=CLR_PRIMARY_H,
            unselected_color=CLR_BORDER,
            unselected_hover_color=CLR_BORDER_H,
            text_color=CLR_TEXT,
        )
        self.rotation_menu.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(4, 4))

        self.autocrop_var = ctk.BooleanVar(value=False)
        self.chk_autocrop = ctk.CTkCheckBox(
            settings,
            text=i18n.t("pgm.auto_crop"),
            variable=self.autocrop_var,
            font=FONT_BODY, text_color=CLR_TEXT,
            fg_color=CLR_PRIMARY, hover_color=CLR_PRIMARY_H,
            border_color=CLR_BORDER
        )
        self.chk_autocrop.grid(row=2, column=0, columnspan=2, sticky="w", padx=16, pady=(4, 14))

        info = ctk.CTkFrame(
            self.body, fg_color=CLR_CARD2, corner_radius=10,
            border_color=CLR_BORDER, border_width=1
        )
        info.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 4))
        row += 1
        self.lbl_hint = ctk.CTkLabel(
            info, text=i18n.t("pgm.hint"),
            font=FONT_SMALL, text_color=CLR_MUTED,
            wraplength=600, justify="left", anchor="w"
        )
        self.lbl_hint.pack(padx=14, pady=10, fill="both")

    def apply_language(self):
        super().apply_language()
        anchor  = "e" if i18n.is_rtl() else "w"
        justify = "right" if i18n.is_rtl() else "left"

        self.lbl_settings.configure(text=i18n.t("pgm.settings"), anchor=anchor)
        self.lbl_delete.configure(text=i18n.t("pgm.delete_pages"), anchor=anchor)
        self.delete_entry.configure(placeholder_text=i18n.t("pgm.delete_placeholder"))
        self.lbl_rotation.configure(text=i18n.t("pgm.rotation"), anchor=anchor)
        self.chk_autocrop.configure(text=i18n.t("pgm.auto_crop"))
        self.lbl_hint.configure(
            text=i18n.t("pgm.hint"), anchor=anchor, justify=justify
        )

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
        p = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF", "*.pdf")]
        )
        if p:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, p)

    def _get_rotation_degrees(self) -> int:
        """Parse the selected rotation string ("90\u00b0") into an integer (90)."""
        raw = self._rotation_var.get().replace("\u00b0", "").strip()
        try:
            return int(raw)
        except ValueError:
            return 0

    def start_processing(self):
        if not self._input_paths:
            messagebox.showwarning(
                i18n.t("shared.missing_fields"),
                i18n.t("shared.missing_fields_msg")
            )
            return

        shared_kwargs = {
            "delete_pages_str": self.delete_entry.get().strip(),
            "rotation_angle":   self._get_rotation_degrees(),
            "auto_crop":        self.autocrop_var.get(),
        }

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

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
                target=modify_pages,
                kwargs={"input_path": self._input_paths[0], "output_path": out, **shared_kwargs}
            )
            self.worker.start()
            self.poll_queue(i18n.t("pgm.success"))
        else:
            self.worker = Worker(
                target=self._run_bulk,
                kwargs={"paths": self._input_paths, **shared_kwargs}
            )
            self.worker.start()
            self._poll_bulk_queue()

    @staticmethod
    def _run_bulk(
        paths: list[str],
        delete_pages_str: str,
        rotation_angle: int,
        auto_crop: bool,
        progress_callback=None,
    ) -> dict:
        ok_files:   list[str]             = []
        fail_files: list[tuple[str, str]] = []
        total = len(paths)

        for idx, inp in enumerate(paths, start=1):
            p   = pathlib.Path(inp)
            out = str(p.with_name(f"{p.stem}_modified.pdf"))

            if progress_callback:
                progress_callback(
                    idx, total,
                    i18n.t("shared.bulk_processing").format(cur=idx, total=total)
                )
            try:
                modify_pages(
                    input_path=inp,
                    output_path=out,
                    delete_pages_str=delete_pages_str,
                    rotation_angle=rotation_angle,
                    auto_crop=auto_crop,
                )
                ok_files.append(inp)
            except Exception as exc:
                fail_files.append((inp, str(exc)))

        return {"ok": ok_files, "fail": fail_files}

    def _poll_bulk_queue(self):
        try:
            while True:
                msg = self.worker.queue.get_nowait()
                if msg[0] == "progress":
                    _, cur, total, text = msg
                    self.progress_bar.set(cur / total if total and total > 0 else 0)
                    self.set_status(text)
                elif msg[0] == "done":
                    result      = msg[1]
                    ok_count    = len(result.get("ok", []))
                    fail_count  = len(result.get("fail", []))
                    summary     = i18n.t("shared.bulk_done").format(
                        ok=ok_count, fail=fail_count
                    )
                    self.set_ui_enabled(True)
                    self.progress_bar.set(1)
                    self.set_status(
                        summary,
                        CLR_SUCCESS if fail_count == 0 else CLR_ERROR
                    )
                    if fail_count > 0:
                        lines = [
                            f"\u2022 {os.path.basename(p)}: {e}"
                            for p, e in result["fail"]
                        ]
                        messagebox.showwarning(
                            i18n.t("shared.bulk_failed_title"),
                            summary + "\n\n" + "\n".join(lines)
                        )
                    else:
                        messagebox.showinfo(i18n.t("pgm.success"), summary)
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
