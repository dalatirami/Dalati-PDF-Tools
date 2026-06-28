"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import os


def validate_pdf_path(path):
    if not path or not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")
    if not path.lower().endswith(".pdf"):
        raise ValueError(f"Not a PDF file: {path}")
    return os.path.abspath(path)


def validate_output_path(path):
    if not path:
        raise ValueError("Output path is empty.")
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        raise FileNotFoundError(f"Output folder does not exist: {folder}")
    return os.path.abspath(path)


def validate_page_range(start, end, total_pages):
    if start < 1:
        raise ValueError("Start page must be >= 1.")
    if end > total_pages:
        raise ValueError(f"End page exceeds document length ({total_pages}).")
    if start > end:
        raise ValueError("Start page cannot be after end page.")
    return start, end


def parse_page_spec(spec, total_pages):
    if not spec or not spec.strip():
        return list(range(total_pages))
    cleaned = spec.strip().lower()
    if cleaned == "all":
        return list(range(total_pages))
    parts = [p.strip() for p in cleaned.split(",") if p.strip()]
    pages = []
    for part in parts:
        if "-" in part:
            tokens = part.split("-", 1)
            try:
                a, b = int(tokens[0].strip()), int(tokens[1].strip())
            except (ValueError, IndexError):
                continue
            if a > b:
                a, b = b, a
            pages.extend(range(max(a - 1, 0), min(b, total_pages)))
        else:
            try:
                p = int(part)
            except ValueError:
                continue
            if 1 <= p <= total_pages:
                pages.append(p - 1)
    return sorted(set(pages))
