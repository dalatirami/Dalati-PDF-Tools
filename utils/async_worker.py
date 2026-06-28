"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import threading
import queue


class Worker:
    """
    Runs a target function in a background daemon thread.
    The target receives a 'progress_callback(current, total, message)' kwarg
    automatically.  Each progress call is pushed onto a thread-safe Queue.
    The UI polls this queue to update widgets without blocking the main thread.
    """

    def __init__(self, target, args=None, kwargs=None):
        self.target = target
        self.args = args or ()
        self.kwargs = kwargs or {}
        self.queue = queue.Queue()
        self._thread = None

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        try:
            wrapped = self.kwargs.copy()

            def progress_callback(current, total, message):
                self.queue.put(("progress", current, total, message))

            wrapped["progress_callback"] = progress_callback
            result = self.target(*self.args, **wrapped)
            self.queue.put(("done", result))
        except Exception as exc:
            import traceback
            self.queue.put(("error", str(exc), traceback.format_exc()))
