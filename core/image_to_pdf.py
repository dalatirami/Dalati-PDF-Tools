"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import io
import fitz
from PIL import Image


def images_to_pdf(image_paths, output_path, keep_original_quality=True, quality_score=85, progress_callback=None):
    """
    Converts a list of images to a single PDF document.

    :param image_paths: List of file paths to the images.
    :param output_path: Path to save the resulting PDF.
    :param keep_original_quality: If True, embed original image bytes to prevent recompression.
    :param quality_score: JPEG compression quality if keep_original_quality is False.
    :param progress_callback: Optional callback to update the UI progress bar.
    """
    if not image_paths:
        return

    doc = fitz.open()
    total_images = len(image_paths)
    failed_images = []

    try:
        for i, img_path in enumerate(image_paths):
            try:
                if keep_original_quality:
                    ext = os.path.splitext(img_path)[1][1:].lower()
                    with open(img_path, 'rb') as f:
                        img_bytes = f.read()
                    img_doc = fitz.open(stream=img_bytes, filetype=ext)
                    try:
                        pdf_bytes = img_doc.convert_to_pdf()
                    finally:
                        img_doc.close()

                    temp_pdf = fitz.open("pdf", pdf_bytes)
                    try:
                        doc.insert_pdf(temp_pdf)
                    finally:
                        temp_pdf.close()
                else:
                    with Image.open(img_path) as pil_img:
                        if pil_img.mode in ("RGBA", "P"):
                            pil_img = pil_img.convert("RGB")
                        img_byte_arr = io.BytesIO()
                        pil_img.save(img_byte_arr, format='JPEG', quality=quality_score)
                        img_bytes = img_byte_arr.getvalue()

                    temp_img = fitz.open(stream=img_bytes, filetype="jpeg")
                    try:
                        pdf_bytes = temp_img.convert_to_pdf()
                    finally:
                        temp_img.close()

                    temp_pdf = fitz.open("pdf", pdf_bytes)
                    try:
                        doc.insert_pdf(temp_pdf)
                    finally:
                        temp_pdf.close()

                if progress_callback:
                    progress_callback(i + 1, total_images, f"Processing image {i + 1} of {total_images}...")
            except Exception as exc:
                failed_images.append((img_path, str(exc)))

        if failed_images and progress_callback:
            msg = f"Processed with {len(failed_images)} failed image(s)."
            progress_callback(total_images, total_images, msg)

        doc.save(output_path)
    finally:
        doc.close()
    return {"output": output_path, "failed": failed_images}
