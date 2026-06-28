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
from core.watermaker import add_text_watermark, add_image_watermark
from utils.async_worker import Worker
from ui.widgets.base_frame import (BaseToolFrame, CLR_CARD, CLR_BORDER,
                                    CLR_MUTED, CLR_TEXT, CLR_ACCENT,
                                    CLR_SUCCESS, CLR_ERROR,
                                    FONT_LABEL, FONT_BODY)
from utils.i18n import i18n


class WatermarkFrame(BaseToolFrame):
    TITLE        = "Add Watermark"
    SUBTITLE     = "Stamp text or image watermarks on every page"
    ICON         = "\U0001f4a7"
    BTN_TEXT     = "\U0001f4a7  Apply Watermark"
    TITLE_KEY    = "wm.title"
    SUBTITLE_KEY = "wm.subtitle"
    BTN_KEY      = "wm.btn"

    _OUTPUT_SUFFIX = "_watermarked"

    def build_ui(self):
        self._input_paths: list[str] = []
        row = 0

        self.input_entry  = self.file_row(row, "shared.select_input",  self.browse_input,  "shared.input_pdf")
        row += 2
        self.output_entry = self.file_row(row, "shared.select_output", self.browse_output, "shared.output_pdf")
        row += 2

        self.lbl_section = ctk.CTkLabel(self.body, text=i18n.t("wm.section_label"), font=FONT_LABEL, text_color=CLR_ACCENT, anchor="w")
        self.lbl_section.grid(row=row, column=0, sticky="w", padx=20, pady=(14, 4))
        row += 1

        self.tabview = ctk.CTkTabview(
            self.body,
            fg_color=CLR_CARD,
            border_color=CLR_BORDER, border_width=1,
            segmented_button_fg_color=CLR_BORDER,
            segmented_button_selected_color=CLR_ACCENT,
            segmented_button_selected_hover_color=CLR_ACCENT,
            segmented_button_unselected_color=CLR_BORDER,
            segmented_button_unselected_hover_color="#2a3050",
            text_color=CLR_TEXT,
            corner_radius=10
        )
        self.tabview.grid(row=row, column=0, sticky="ew", padx=20, pady=(0, 8))

        self.tab_text_name = i18n.t("wm.tab_text")
        self.tab_image_name = i18n.t("wm.tab_image")
        self.text_tab  = self.tabview.add(self.tab_text_name)
        self.image_tab = self.tabview.add(self.tab_image_name)
        self._build_text_tab()
        self._build_image_tab()

    def _build_text_tab(self):
        t = self.text_tab
        t.grid_columnconfigure(1, weight=1)

        def _lbl(r, key):
            lbl = ctk.CTkLabel(t, text=i18n.t(key), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
            lbl.grid(row=r, column=0, sticky="w", padx=(4, 12), pady=(10, 0))
            return lbl

        def _slider(r, from_, to_, var, fmt=lambda v: str(int(v))):
            sf = ctk.CTkFrame(t, fg_color="transparent")
            sf.grid(row=r, column=1, sticky="ew", pady=(10, 0), padx=(0, 4))
            sf.grid_columnconfigure(0, weight=1)
            lbl = ctk.CTkLabel(sf, text=fmt(var.get()), font=FONT_BODY, text_color=CLR_TEXT, width=55, anchor="e")
            lbl.grid(row=0, column=1)
            def _upd(v):
                lbl.configure(text=fmt(v))
            s = ctk.CTkSlider(sf, from_=from_, to=to_, variable=var, command=_upd,
                               fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT)
            s.grid(row=0, column=0, sticky="ew", padx=(0, 8))
            return s

        self.lbl_text = _lbl(0, "wm.text_label")
        self.wm_text_var = ctk.StringVar(value="Dalati")
        ctk.CTkEntry(t, textvariable=self.wm_text_var, fg_color=CLR_BORDER, border_width=0,
                     text_color=CLR_TEXT, font=FONT_BODY, height=34
                     ).grid(row=0, column=1, sticky="ew", pady=(10, 0), padx=(0, 4))

        self.lbl_font_size = _lbl(1, "wm.font_size")
        self.font_size_var = ctk.IntVar(value=48)
        _slider(1, 12, 200, self.font_size_var)

        self.lbl_rotation = _lbl(2, "wm.rotation")
        self.rotation_var = ctk.IntVar(value=45)
        _slider(2, 0, 360, self.rotation_var, lambda v: f"{int(v)}\u00b0")

        self.lbl_opacity = _lbl(3, "wm.opacity")
        self.opacity_var = ctk.DoubleVar(value=0.3)
        _slider(3, 0.05, 1.0, self.opacity_var, lambda v: f"{v:.0%}")

        ctk.CTkFrame(t, height=10, fg_color="transparent").grid(row=4, column=0)

    def _build_image_tab(self):
        i = self.image_tab
        i.grid_columnconfigure(1, weight=1)

        def _lbl(r, key):
            lbl = ctk.CTkLabel(i, text=i18n.t(key), font=FONT_LABEL, text_color=CLR_MUTED, anchor="w")
            lbl.grid(row=r, column=0, sticky="w", padx=(4, 12), pady=(10, 0))
            return lbl

        self.lbl_img_wm = _lbl(0, "wm.image_label")
        img_row = ctk.CTkFrame(i, fg_color=CLR_CARD, corner_radius=8,
                                border_color=CLR_BORDER, border_width=1)
        img_row.grid(row=0, column=1, sticky="ew", pady=(10, 0), padx=(0, 4))
        img_row.grid_columnconfigure(0, weight=1)
        self.wm_image_entry = ctk.CTkEntry(img_row, placeholder_text="",
                                            fg_color="transparent", border_width=0,
                                            text_color=CLR_TEXT, font=FONT_BODY)
        self.wm_image_entry.grid(row=0, column=0, sticky="ew", padx=(10, 4), pady=6)
        self.btn_browse_img = ctk.CTkButton(img_row, text=i18n.t("shared.browse"), command=self.browse_wm_image,
                       fg_color=CLR_BORDER, hover_color="#3d4a70",
                       text_color=CLR_TEXT, width=80, height=30, corner_radius=6, font=FONT_BODY)
        self.btn_browse_img.grid(row=0, column=1, padx=(0, 6), pady=6)

        self._attach_dnd(self.wm_image_entry, img_row)

        self.lbl_scale = _lbl(1, "wm.scale")
        self.scale_var = ctk.DoubleVar(value=0.5)
        sf1 = ctk.CTkFrame(i, fg_color="transparent")
        sf1.grid(row=1, column=1, sticky="ew", pady=(10, 0), padx=(0, 4))
        sf1.grid_columnconfigure(0, weight=1)
        sc_lbl = ctk.CTkLabel(sf1, text="0.50\u00d7", font=FONT_BODY, text_color=CLR_TEXT, width=55, anchor="e")
        sc_lbl.grid(row=0, column=1)
        ctk.CTkSlider(sf1, from_=0.1, to=2.0, variable=self.scale_var,
                       fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT,
                       command=lambda v: sc_lbl.configure(text=f"{v:.2f}\u00d7")
                       ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.lbl_img_opacity = _lbl(2, "wm.opacity")
        self.img_opacity_var = ctk.DoubleVar(value=0.3)
        sf2 = ctk.CTkFrame(i, fg_color="transparent")
        sf2.grid(row=2, column=1, sticky="ew", pady=(10, 0), padx=(0, 4))
        sf2.grid_columnconfigure(0, weight=1)
        op_lbl = ctk.CTkLabel(sf2, text="30%", font=FONT_BODY, text_color=CLR_TEXT, width=55, anchor="e")
        op_lbl.grid(row=0, column=1)
        ctk.CTkSlider(sf2, from_=0.05, to=1.0, variable=self.img_opacity_var,
                       fg_color=CLR_BORDER, progress_color=CLR_ACCENT, button_color=CLR_ACCENT,
                       command=lambda v: op_lbl.configure(text=f"{v:.0%}")
                       ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkFrame(i, height=10, fg_color="transparent").grid(row=3, column=0)

    def apply_language(self):
        super().apply_language()
        anchor = "e" if i18n.is_rtl() else "w"

        new_text_name = i18n.t("wm.tab_text")
        new_image_name = i18n.t("wm.tab_image")
        try:
            if new_text_name != self.tab_text_name:
                self.tabview.rename(self.tab_text_name, new_text_name)
                self.tab_text_name = new_text_name
            if new_image_name != self.tab_image_name:
                self.tabview.rename(self.tab_image_name, new_image_name)
                self.tab_image_name = new_image_name
        except Exception:
            pass

        self.lbl_section.configure(text=i18n.t("wm.section_label"), anchor=anchor)
        self.lbl_text.configure(text=i18n.t("wm.text_label"), anchor=anchor)
        self.lbl_font_size.configure(text=i18n.t("wm.font_size"), anchor=anchor)
        self.lbl_rotation.configure(text=i18n.t("wm.rotation"), anchor=anchor)
        self.lbl_opacity.configure(text=i18n.t("wm.opacity"), anchor=anchor)

        self.lbl_img_wm.configure(text=i18n.t("wm.image_label"), anchor=anchor)
        self.btn_browse_img.configure(text=i18n.t("shared.browse"))
        self.lbl_scale.configure(text=i18n.t("wm.scale"), anchor=anchor)
        self.lbl_img_opacity.configure(text=i18n.t("wm.opacity"), anchor=anchor)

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

    def browse_wm_image(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tiff")])
        if p:
            self.wm_image_entry.delete(0, "end")
            self.wm_image_entry.insert(0, p)

    def start_processing(self):
        if not self._input_paths:
            messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
            return

        is_text_mode = self.tabview.get().strip() == self.tab_text_name.strip()

        if is_text_mode:
            text = self.wm_text_var.get().strip()
            if not text:
                messagebox.showwarning(i18n.t("wm.title"), i18n.t("wm.enter_text"))
                return

        if not is_text_mode:
            img = self.wm_image_entry.get().strip()
            if not img:
                messagebox.showwarning(i18n.t("wm.title"), i18n.t("wm.select_image"))
                return

        self.progress_bar.set(0)
        self.set_status(i18n.t("shared.starting"))
        self.set_ui_enabled(False)

        if len(self._input_paths) == 1:
            out = self.output_entry.get().strip()
            if not out:
                messagebox.showwarning(i18n.t("shared.missing_fields"), i18n.t("shared.missing_fields_msg"))
                self.set_ui_enabled(True)
                return

            if is_text_mode:
                self.worker = Worker(target=add_text_watermark, kwargs={
                    "input_path": self._input_paths[0], "output_path": out, "text": text,
                    "rotation": self.rotation_var.get(),
                    "opacity":  self.opacity_var.get(),
                    "font_size": self.font_size_var.get(),
                })
            else:
                self.worker = Worker(target=add_image_watermark, kwargs={
                    "input_path": self._input_paths[0], "output_path": out, "image_path": img,
                    "scale":   self.scale_var.get(),
                    "opacity": self.img_opacity_var.get(),
                })
            self.worker.start()
            self.poll_queue(i18n.t("wm.success"))
        else:
            kwargs = {
                "paths": self._input_paths,
                "_text_mode": is_text_mode,
            }
            if is_text_mode:
                kwargs.update({
                    "text":      text,
                    "rotation":  self.rotation_var.get(),
                    "opacity":   self.opacity_var.get(),
                    "font_size": self.font_size_var.get(),
                })
            else:
                kwargs.update({
                    "image_path": img,
                    "scale":      self.scale_var.get(),
                    "img_opacity": self.img_opacity_var.get(),
                })
            self.worker = Worker(target=self._run_bulk, kwargs=kwargs)
            self.worker.start()
            self._poll_bulk_queue()

    @staticmethod
    def _run_bulk(paths: list[str], _text_mode: bool,
                  text="", rotation=45, opacity=0.3, font_size=48,
                  image_path="", scale=0.5, img_opacity=0.3,
                  progress_callback=None):
        ok_files:   list[str]             = []
        fail_files: list[tuple[str, str]] = []
        total = len(paths)

        for idx, inp in enumerate(paths, start=1):
            p   = pathlib.Path(inp)
            out = str(p.with_name(f"{p.stem}_watermarked.pdf"))

            if progress_callback:
                progress_callback(
                    idx, total,
                    i18n.t("shared.bulk_processing").format(cur=idx, total=total)
                )
            try:
                if _text_mode:
                    add_text_watermark(
                        input_path=inp, output_path=out,
                        text=text, rotation=rotation,
                        opacity=opacity, font_size=font_size,
                    )
                else:
                    add_image_watermark(
                        input_path=inp, output_path=out,
                        image_path=image_path, scale=scale,
                        opacity=img_opacity,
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
                        messagebox.showinfo(i18n.t("wm.success"), summary)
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
