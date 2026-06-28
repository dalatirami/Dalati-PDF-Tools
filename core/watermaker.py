"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import io
import fitz
from PIL import Image, ImageDraw, ImageFont


def _build_text_tile(text, rotation, opacity, font_size, color):
    draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except OSError:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    txt_img = Image.new("RGBA", (tw + 20, th + 20), (0, 0, 0, 0))
    txt_draw = ImageDraw.Draw(txt_img)
    txt_draw.text((10, 10), text, font=font, fill=(*color, int(255 * opacity)))
    rotated = txt_img.rotate(rotation, expand=True,
                             center=(txt_img.width // 2, txt_img.height // 2))
    return rotated


def _build_image_tile(image_path, scale, opacity):
    with Image.open(image_path) as wm:
        wm = wm.convert("RGBA")
    wm_w = int(wm.width * scale)
    wm_h = int(wm.height * scale)
    wm_resized = wm.resize((wm_w, wm_h), Image.LANCZOS)
    if opacity < 1.0:
        r, g, b, a = wm_resized.split()
        a = a.point(lambda x: int(x * opacity))
        wm_resized = Image.merge("RGBA", (r, g, b, a))
    return wm_resized


def _apply_tiled_overlay(page, tile, rect):
    pw = int(rect.width)
    ph = int(rect.height)
    tw = tile.width
    th = tile.height
    full = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    for y in range(0, ph, th + 60):
        for x in range(0, pw, tw + 60):
            full.paste(tile, (x, y), tile)
    buf = io.BytesIO()
    full.save(buf, format="PNG")
    page.insert_image(rect, stream=buf.getvalue(), overlay=True)
    buf.close()
    del full


def add_text_watermark(input_path, output_path, text, rotation=45, opacity=0.3,
                       font_size=48, color=(128, 128, 128), pages="all",
                       progress_callback=None):
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        page_indices = list(range(total)) if pages == "all" else pages
        tile = _build_text_tile(text, rotation, opacity, font_size, color)
        try:
            for idx, page_num in enumerate(page_indices):
                page = doc[page_num]
                rect = page.rect
                _apply_tiled_overlay(page, tile, rect)
                if progress_callback:
                    progress_callback(idx + 1, len(page_indices),
                                      f"Watermarking page {page_num + 1}...")
            doc.save(output_path, deflate=True)
        finally:
            del tile
    finally:
        doc.close()
    return output_path


def add_image_watermark(input_path, output_path, image_path, scale=1.0, opacity=0.3,
                        pages="all", progress_callback=None):
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        page_indices = list(range(total)) if pages == "all" else pages
        tile = _build_image_tile(image_path, scale, opacity)
        try:
            for idx, page_num in enumerate(page_indices):
                page = doc[page_num]
                rect = page.rect
                _apply_tiled_overlay(page, tile, rect)
                if progress_callback:
                    progress_callback(idx + 1, len(page_indices),
                                      f"Watermarking page {page_num + 1}...")
            doc.save(output_path, deflate=True)
        finally:
            del tile
    finally:
        doc.close()
    return output_path
