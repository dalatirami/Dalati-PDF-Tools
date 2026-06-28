"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import fitz


def encrypt_pdf(input_path, output_path, user_password="", owner_password="",
                allow_printing=True, allow_copying=True,
                allow_modifying=True, allow_annotating=True,
                progress_callback=None):
    doc = fitz.open(input_path)
    try:
        permissions = 0
        if allow_printing:
            permissions |= fitz.PDF_PERM_PRINT
        if allow_copying:
            permissions |= fitz.PDF_PERM_COPY
        if allow_modifying:
            permissions |= fitz.PDF_PERM_MODIFY
        if allow_annotating:
            permissions |= fitz.PDF_PERM_ANNOTATE
        if progress_callback:
            progress_callback(1, 1, "Encrypting PDF...")
        doc.save(
            output_path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=user_password or None,
            owner_pw=owner_password or None,
            permissions=permissions,
        )
    finally:
        doc.close()
    return output_path
