"""
Copyright (c) 2026 Rami Dalati. All rights reserved.

This source code is proprietary and confidential. Unauthorized copying,
modification, distribution, or use of this file, via any medium, is
strictly prohibited without explicit written permission from the author.
"""
import json
import os
import logging

logger = logging.getLogger(__name__)


class LanguageManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_manager()
        return cls._instance

    def _init_manager(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.locales_dir = os.path.join(base_dir, "locales")
        self.current_lang = "en"
        self.strings = {}
        self.load_language("en")

    def load_language(self, lang_code: str):
        filepath = os.path.join(self.locales_dir, f"{lang_code}.json")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.strings = json.load(f)
            self.current_lang = lang_code
        except FileNotFoundError:
            logger.warning("Locale file %s not found.", filepath)

    def t(self, key_path: str) -> str:
        """Get translated string using dot notation. Example: t("encrypt.title")"""
        keys = key_path.split('.')
        val = self.strings
        for k in keys:
            if isinstance(val, dict) and k in val:
                val = val[k]
            else:
                return f"[{key_path}]"
        return str(val)

    def is_rtl(self) -> bool:
        return self.current_lang == "ar"


i18n = LanguageManager()
