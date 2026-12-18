#!/usr/bin/env python3
"""Параллельный прогон всех 20 департаментов + CEO за один запуск."""
import sys
from concurrent.futures import ThreadPoolExecutor

from dept_runner import DEPARTMENTS, run_ceo, run_department


def main():
    with ThreadPoolExecutor(max_workers=20) as pool:
        list(pool.map(run_department, DEPARTMENTS))
    run_ceo()
    print("all departments done")


if __name__ == "__main__":
    sys.exit(main())
