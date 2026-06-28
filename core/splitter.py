"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import fitz


def split_pdf(input_path, output_path, start_page, end_page, progress_callback=None):
    doc = fitz.open(input_path)
    try:
        total_pages = len(doc)
        if start_page < 1 or end_page < 1:
            raise ValueError("Start and end pages must be >= 1.")
        if end_page > total_pages:
            raise ValueError(f"End page exceeds document length ({total_pages}).")
        if start_page > end_page:
            raise ValueError("Start page cannot be after end page.")
        start_idx = start_page - 1
        total = end_page - start_page + 1
        new_doc = fitz.open()
        try:
            for i, page_num in enumerate(range(start_idx, end_page)):
                new_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)
                if progress_callback:
                    progress_callback(i + 1, total, f"Copying page {page_num + 1}...")
            new_doc.save(output_path, deflate=True)
        finally:
            new_doc.close()
    finally:
        doc.close()
    return output_path
