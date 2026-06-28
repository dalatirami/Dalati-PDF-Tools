"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import re
import fitz


def _parse_page_string(page_str: str, total_pages: int) -> list[int]:
    """
    Convert a human-readable page string into a sorted list of 0-indexed ints.

    Accepts:
        "1, 3, 5-7"  →  [0, 2, 4, 5, 6]
        "2"          →  [1]
        ""           →  []

    Rules:
        - 1-indexed input, converted to 0-indexed output.
        - Pages out of range [1..total_pages] are silently ignored.
        - Reversed ranges (e.g., "7-5") are handled correctly.
    """
    pages: set[int] = set()
    if not page_str or not page_str.strip():
        return []

    for token in re.split(r"[,;\s]+", page_str.strip()):
        token = token.strip()
        if not token:
            continue
        range_match = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", token)
        if range_match:
            a, b = int(range_match.group(1)), int(range_match.group(2))
            for n in range(min(a, b), max(a, b) + 1):
                if 1 <= n <= total_pages:
                    pages.add(n - 1)
        elif re.fullmatch(r"\d+", token):
            n = int(token)
            if 1 <= n <= total_pages:
                pages.add(n - 1)

    return sorted(pages)


def modify_pages(
    input_path: str,
    output_path: str,
    delete_pages_str: str = "",
    rotation_angle: int = 0,
    auto_crop: bool = False,
    progress_callback=None,
):
    """
    Apply page-level modifications to a PDF and save the result.

    Parameters
    ----------
    input_path       : Source PDF path.
    output_path      : Destination PDF path.
    delete_pages_str : Comma/range string of 1-indexed pages to delete
                       (e.g., "1, 3, 5-7"). Empty = keep all pages.
    rotation_angle   : Degrees to rotate every remaining page (0/90/180/270).
    auto_crop        : If True, shrink each page's CropBox to its text/drawing
                       bounding box, removing white margins.
    progress_callback: Optional (current, total, message) → None.

    Returns
    -------
    output_path on success.
    """
    doc = fitz.open(input_path)
    try:
        total_input_pages = len(doc)

        pages_to_delete = _parse_page_string(delete_pages_str, total_input_pages)
        if pages_to_delete:
            for idx in reversed(pages_to_delete):
                doc.delete_page(idx)

        remaining = len(doc)
        if remaining == 0:
            raise ValueError(
                "All pages were selected for deletion. The resulting PDF would be empty."
            )

        for i in range(remaining):
            page = doc[i]

            if rotation_angle and rotation_angle % 360 != 0:
                current = page.rotation
                page.set_rotation((current + rotation_angle) % 360)

            if auto_crop:
                clip = None
                try:
                    drawings = page.get_drawings()
                    text_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)
                    rects = []
                    for block in text_dict.get("blocks", []):
                        if block.get("type") == 0:
                            for line in block.get("lines", []):
                                for span in line.get("spans", []):
                                    r = fitz.Rect(span["bbox"])
                                    if not r.is_empty:
                                        rects.append(r)
                    for d in drawings:
                        r = d.get("rect")
                        if r and not fitz.Rect(r).is_empty:
                            rects.append(fitz.Rect(r))

                    if rects:
                        union = rects[0]
                        for r in rects[1:]:
                            union |= r
                        margin = 4
                        clip = fitz.Rect(
                            union.x0 - margin,
                            union.y0 - margin,
                            union.x1 + margin,
                            union.y1 + margin,
                        )
                        # Clamp to media box so we never exceed original page size
                        media = page.mediabox
                        clip = clip & media
                except Exception:
                    clip = None

                if clip and not clip.is_empty:
                    page.set_cropbox(clip)

            if progress_callback:
                progress_callback(
                    i + 1, remaining,
                    f"Processing page {i + 1} of {remaining}\u2026"
                )

        doc.save(output_path, garbage=4, deflate=True)

    finally:
        doc.close()

    return output_path
