"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os
import fitz


def export_pages(input_path, output_dir, fmt="png", dpi=300, page_range="all",
                 progress_callback=None):
    doc = fitz.open(input_path)
    try:
        total = len(doc)
        indices = list(range(total)) if page_range == "all" else page_range
        os.makedirs(output_dir, exist_ok=True)
        ext = "png" if fmt == "png" else "jpg"
        output_paths = []
        for i, pn in enumerate(indices):
            page = doc[pn]
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            try:
                out = os.path.join(output_dir, f"page_{pn + 1:04d}.{ext}")
                pix.save(out)
                output_paths.append(out)
                if progress_callback:
                    progress_callback(i + 1, len(indices), f"Exporting page {pn + 1}...")
            finally:
                del pix
    finally:
        doc.close()
    return output_paths
