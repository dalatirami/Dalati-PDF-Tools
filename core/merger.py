"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import fitz


def merge_pdfs(input_paths, output_path, progress_callback=None):
    total_pages = 0
    for path in input_paths:
        d = fitz.open(path)
        try:
            total_pages += len(d)
        finally:
            d.close()
    new_doc = fitz.open()
    try:
        page_count = 0
        for path in input_paths:
            doc = fitz.open(path)
            try:
                n = len(doc)
                if n > 0:
                    new_doc.insert_pdf(doc, from_page=0, to_page=n - 1)
                page_count += n
                if progress_callback:
                    progress_callback(page_count, total_pages, f"Merging {path}...")
            finally:
                doc.close()
        new_doc.save(output_path, deflate=True)
    finally:
        new_doc.close()
    return output_path
