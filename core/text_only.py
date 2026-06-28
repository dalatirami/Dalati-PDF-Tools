"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import re
import fitz


def strip_images(input_path, output_path, progress_callback=None):
    """Legacy image-strip: deletes image refs per-page (less aggressive)."""
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        for i in range(total):
            page = doc[i]
            images = page.get_images(full=True)
            for img in images:
                xref = img[0]
                page.delete_image(xref)
            if progress_callback:
                progress_callback(i + 1, total, f"Stripping images on page {i + 1}...")
        doc.save(output_path, deflate=True)
    finally:
        doc.close()
    return output_path


def strip_images_from_pdf(input_path, output_path, progress_callback=None):
    """
    Produces a PDF that looks identical to the original in terms of font,
    text positioning and page layout, but with every embedded image wiped.

    Strategy: overwrite each image xref stream with an empty bytes object so
    the placeholder rectangle stays in the document structure (no layout shift)
    while the actual pixel data is gone. Then save with garbage=4 + deflate to
    physically purge all unreferenced bytes from the file.

    Returns: output_path on success.
    """
    doc = fitz.open(input_path)
    try:
        all_xrefs = set()
        for page in doc:
            for img in page.get_images(full=True):
                all_xrefs.add(img[0])

        all_xrefs = list(all_xrefs)
        total_xrefs = len(all_xrefs)

        for idx, xref in enumerate(all_xrefs, start=1):
            try:
                doc.update_stream(xref, b"")
            except Exception:
                pass  # xref might be a mask or inline — skip safely
            if progress_callback:
                progress_callback(idx, total_xrefs, f"Removing image {idx} of {total_xrefs}...")

        doc.save(output_path, garbage=4, deflate=True)
    finally:
        doc.close()

    return output_path


def extract_text(input_path, output_path, progress_callback=None):
    """
    Extract all selectable text from a PDF and write it to a UTF-8 encoded .txt file.

    Returns:
        (True,  "Text extracted successfully.")   -- on success
        (False, "<reason>")                       -- when no usable text found
    """
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        all_text_parts = []

        for i in range(total):
            page = doc[i]
            page_text = page.get_text("text")
            all_text_parts.append(page_text)
            if progress_callback:
                progress_callback(i + 1, total, f"Extracting text from page {i + 1} of {total}...")

        full_text = "\n".join(all_text_parts).strip()

    finally:
        doc.close()

    # \w in UNICODE mode covers Arabic, Latin, digits, CJK, etc.
    meaningful_chars = len(re.findall(r"[\w]", full_text, flags=re.UNICODE))

    if not full_text or meaningful_chars < 10:
        return (
            False,
            "No readable text found. The PDF might be scanned or have broken font mappings. "
            "Please use the OCR tool first to make it searchable."
        )

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_text)

    return (True, "Text extracted successfully.")
