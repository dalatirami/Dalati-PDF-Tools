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
from core.encrypter import encrypt_pdf
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    CLR_SUCCESS, CLR_ERROR,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class EncryptFrame(BaseToolFrame):
    TITLE        = "Encrypt & Protect"
    SUBTITLE     = "Secure your PDF with passwords and permissions"
    ICON         = "\U0001f510"
    BTN_TEXT     = "\U0001f510  Encrypt PDF"
    TITLE_KEY    = "enc.title"
    SUBTITLE_KEY = "enc.subtitle"
    BTN_KEY      = "enc.btn"

    _OUTPUT_SUFFIX = "_protected"

    def build_ui(self):
        self._input_paths: list[str] = []
        row = 0

        self.input_entry  = self.file_row(row, "shared.select_input",  self.browse_input,  "shared.input_pdf")
        row += 2
        self.output_entry = self.file_row(row, "shared.select_output", self.browse_output, "shared.output_pdf")
        row += 2

        self.lbl_passwords = ctk.CTkLabel(self.body, text=i18n.t("enc.passwords"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_passwords.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        pw_card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                border_color=CLR_BORDER, border_width=1)
        pw_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))
        pw_card.grid_columnconfigure(1, weight=1)
        row += 1

        self.user_pw_var  = ctk.StringVar()
        self.owner_pw_var = ctk.StringVar()

        self.lbl_user_pw = ctk.CTkLabel(pw_card, text=i18n.t("enc.user_pw"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w", width=160)
        self.lbl_user_pw.grid(row=0, column=0, padx=(16, 10), pady=(12, 4), sticky="w")
        self.entry_user_pw = ctk.CTkEntry(pw_card, textvariable=self.user_pw_var, show="\u2022",
                     placeholder_text=i18n.t("enc.user_pw_placeholder"),
                     fg_color=CLR_BORDER, border_width=0,
                     text_color=CLR_TEXT, font=FONT_BODY, height=34)
        self.entry_user_pw.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=(12, 4))

        self.lbl_owner_pw = ctk.CTkLabel(pw_card, text=i18n.t("enc.owner_pw"), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w", width=160)
        self.lbl_owner_pw.grid(row=1, column=0, padx=(16, 10), pady=(12, 4), sticky="w")
        self.entry_owner_pw = ctk.CTkEntry(pw_card, textvariable=self.owner_pw_var, show="\u2022",
                     placeholder_text=i18n.t("enc.owner_pw_placeholder"),
                     fg_color=CLR_BORDER, border_width=0,
                     text_color=CLR_TEXT, font=FONT_BODY, height=34)
        self.entry_owner_pw.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(12, 4))
        ctk.CTkFrame(pw_card, height=8, fg_color="transparent").grid(row=2, column=0)

        self.lbl_permissions = ctk.CTkLabel(self.body, text=i18n.t("enc.permissions"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_permissions.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        perm_card = ctk.CTkFrame(self.body, fg_color=CLR_CARD, corner_radius=10,
                                  border_color=CLR_BORDER, border_width=1)
        perm_card.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))

        perms_inner = ctk.CTkFrame(perm_card, fg_color="transparent")
        perms_inner.pack(padx=16, pady=14, fill="both")

        self.print_var    = ctk.BooleanVar(value=True)
        self.copy_var     = ctk.BooleanVar(value=True)
        self.modify_var   = ctk.BooleanVar(value=True)
        self.annotate_var = ctk.BooleanVar(value=True)

        ck_style = dict(font=FONT_BODY, text_color=CLR_TEXT,
                        fg_color=CLR_ACCENT, hover_color=CLR_ACCENT,
                        border_color=CLR_BORDER)

        self.chk_print = ctk.CTkCheckBox(perms_inner, text=i18n.t("enc.allow_print"), variable=self.print_var, **ck_style)
        self.chk_print.grid(row=0, column=0, sticky="w", padx=(0, 30), pady=4)

        self.chk_copy = ctk.CTkCheckBox(perms_inner, text=i18n.t("enc.allow_copy"), variable=self.copy_var, **ck_style)
        self.chk_copy.grid(row=0, column=1, sticky="w", padx=(0, 30), pady=4)

        self.chk_modify = ctk.CTkCheckBox(perms_inner, text=i18n.t("enc.allow_modify"), variable=self.modify_var, **ck_style)
        self.chk_modify.grid(row=1, column=0, sticky="w", padx=(0, 30), pady=4)

        self.chk_annotate = ctk.CTkCheckBox(perms_inner, text=i18n.t("enc.allow_annotate"), variable=self.annotate_var, **ck_style)
        self.chk_annotate.grid(row=1, column=1, sticky="w", padx=(0, 30), pady=4)

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"

        self.lbl_passwords.configure(text=i18n.t("enc.passwords"), anchor=anchor)
        self.lbl_user_pw.configure(text=i18n.t("enc.user_pw"), anchor=anchor)
        self.entry_user_pw.configure(placeholder_text=i18n.t("enc.user_pw_placeholder"))
        self.lbl_owner_pw.configure(text=i18n.t("enc.owner_pw"), anchor=anchor)
        self.entry_owner_pw.configure(placeholder_text=i18n.t("enc.owner_pw_placeholder"))

        self.lbl_permissions.configure(text=i18n.t("enc.permissions"), anchor=anchor)
        self.chk_print.configure(text=i18n.t("enc.allow_print"))
        self.chk_copy.configure(text=i18n.t("enc.allow_copy"))
        self.chk_modify.configure(text=i18n.t("enc.allow_modify"))
        self.chk_annotate.configure(text=i18n.t("enc.allow_annotate"))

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

        upw = self.user_pw_var.get()
        opw = self.owner_pw_var.get()

        if len(self._input_paths) == 1 and not upw and not opw:
            if not messagebox.askyesno(i18n.t("enc.no_password_title"), i18n.t("enc.no_password_msg")):
                return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

        shared_kwargs = {
            "user_password":    upw,
            "owner_password":   opw,
            "allow_printing":   self.print_var.get(),
            "allow_copying":    self.copy_var.get(),
            "allow_modifying":  self.modify_var.get(),
            "allow_annotating": self.annotate_var.get(),
        }

        if len(self._input_paths) == 1:
            out = self.output_entry.get().strip()
            if not out:
                messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
                self.set_ui_enabled(True)
                return
            self.worker = Worker(
                target=encrypt_pdf,
                kwargs={"input_path": self._input_paths[0], "output_path": out, **shared_kwargs}
            )
            self.worker.start()
            self.poll_queue(i18n.t("enc.success"))
        else:
            self.worker = Worker(
                target=self._run_bulk,
                kwargs={"paths": self._input_paths, **shared_kwargs}
            )
            self.worker.start()
            self._poll_bulk_queue()

    @staticmethod
    def _run_bulk(paths: list[str],
                  user_password="", owner_password="",
                  allow_printing=True, allow_copying=True,
                  allow_modifying=True, allow_annotating=True,
                  progress_callback=None):
        ok_files:   list[str]             = []
        fail_files: list[tuple[str, str]] = []
        total = len(paths)

        for idx, inp in enumerate(paths, start=1):
            p   = pathlib.Path(inp)
            out = str(p.with_name(f"{p.stem}_protected.pdf"))

            if progress_callback:
                progress_callback(
                    idx, total,
                    i18n.t("shared.bulk_processing").format(cur=idx, total=total)
                )
            try:
                encrypt_pdf(
                    input_path=inp, output_path=out,
                    user_password=user_password, owner_password=owner_password,
                    allow_printing=allow_printing, allow_copying=allow_copying,
                    allow_modifying=allow_modifying, allow_annotating=allow_annotating,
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
                        messagebox.showinfo(i18n.t("enc.success"), summary)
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
