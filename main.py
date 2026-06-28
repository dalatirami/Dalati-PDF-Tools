"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import sys
import ctypes

if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("dalati.pdftools.v1")
    except Exception:
        pass

from ui.app import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()