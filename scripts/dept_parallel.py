#!/usr/bin/env python3
"""Параллельный прогон всех департаментов и всех роль-файлов за один запуск.

Совместимая точка входа: делегирует в role_cycle.py, где каждая роль
(`ai/agents/<dept>/**/*.md`) получает отдельный шаг и артефакт.
"""
import sys

from role_cycle import main


if __name__ == "__main__":
    sys.exit(main())
