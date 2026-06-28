"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import io
import fitz
from PIL import Image


def ocr_pdf(input_path, output_path, language="eng", dpi=300, progress_callback=None):
    try:
        import pytesseract
    except ImportError:
        raise ImportError("pytesseract is required. Install it with: pip install pytesseract")
    try:
        from pdf2image import convert_from_path
    except ImportError:
        raise ImportError("pdf2image is required. Install it with: pip install pdf2image")

    src = fitz.open(input_path)
    try:
        total = src.page_count
    finally:
        src.close()

    new_doc = fitz.open()
    try:
        for i in range(total):
            pages = convert_from_path(input_path, dpi=dpi, first_page=i + 1, last_page=i + 1)
            try:
                if not pages:
                    continue
                img = pages[0]
                data = pytesseract.image_to_data(img, lang=language,
                                                 output_type=pytesseract.Output.DICT)
                w_pt = img.width * 72 / dpi
                h_pt = img.height * 72 / dpi
                page = new_doc.new_page(width=w_pt, height=h_pt)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                page.insert_image(fitz.Rect(0, 0, w_pt, h_pt), stream=buf.getvalue())
                buf.close()
                for j in range(len(data["text"])):
                    txt = data["text"][j].strip()
                    if not txt:
                        continue
                    x = data["left"][j] * 72 / dpi
                    y = (data["top"][j] + data["height"][j]) * 72 / dpi
                    fs = max(data["height"][j] * 72 / dpi, 8) if data["height"][j] > 0 else 8
                    # Invisible text layer for copy/search — color white, opacity 0
                    page.insert_text(
                        fitz.Point(x, y),
                        txt,
                        fontsize=fs,
                        color=(1, 1, 1),
                        opacity=0,
                    )
            finally:
                for p in pages:
                    p.close()
                del pages
            if progress_callback:
                progress_callback(i + 1, total, f"OCR processing page {i + 1}...")
        new_doc.save(output_path, deflate=True)
    finally:
        new_doc.close()
    return output_path
