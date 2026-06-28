"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import io
import fitz
from PIL import Image


def compress_pdf(input_path, output_path, dpi=150, grayscale=False, quality=85, progress_callback=None):
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        new_doc = fitz.open()
        try:
            cs = fitz.csGRAY if grayscale else fitz.csRGB
            for i in range(total):
                page = doc[i]
                mat = fitz.Matrix(dpi / 72, dpi / 72)
                pix = page.get_pixmap(matrix=mat, colorspace=cs)
                mode = "L" if grayscale else "RGB"
                pil_img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
                buf = io.BytesIO()
                try:
                    pil_img.save(buf, format="JPEG", quality=quality, optimize=True)
                    rect = page.rect
                    new_page = new_doc.new_page(width=rect.width, height=rect.height)
                    new_page.insert_image(rect, stream=buf.getvalue())
                    if progress_callback:
                        progress_callback(i + 1, total, f"Compressing page {i + 1}...")
                finally:
                    del pix
                    del pil_img
                    buf.close()
            new_doc.save(output_path, deflate=True)
        finally:
            new_doc.close()
    finally:
        doc.close()
    return output_path
