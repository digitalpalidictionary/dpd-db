# -*- coding: utf-8 -*-
"""Check for uposatha days and rotate the new-words count stored in
uposatha_day.ini. Used by the release workflow, the TPR exporter and
changelog generation."""

import configparser
from datetime import date

from tools.paths import ProjectPaths
from tools.printer import printer as pr


class UposathaManger:
    """Manage uposatha days."""

    UPOSATHA_DATES = [
        date(2023, 1, 6),
        date(2023, 2, 5),
        date(2023, 3, 6),
        date(2023, 4, 5),
        date(2023, 5, 4),
        date(2023, 6, 3),
        date(2023, 7, 2),
        date(2023, 8, 1),
        date(2023, 8, 31),
        date(2023, 9, 29),
        date(2023, 10, 29),
        date(2023, 11, 27),
        date(2023, 12, 27),
        date(2024, 1, 26),
        date(2024, 2, 24),
        date(2024, 3, 24),
        date(2024, 4, 23),
        date(2024, 5, 22),
        date(2024, 6, 21),
        date(2024, 7, 20),
        date(2024, 8, 19),
        date(2024, 9, 17),
        date(2024, 10, 17),
        date(2024, 11, 15),
        date(2024, 12, 15),
        date(2025, 1, 13),
        date(2025, 2, 12),
        date(2025, 3, 14),
        date(2025, 4, 13),
        date(2025, 5, 12),
        date(2025, 6, 11),
        date(2025, 7, 9),
        date(2025, 7, 10),
        date(2025, 8, 9),
        date(2025, 9, 7),
        date(2025, 10, 7),
        date(2025, 11, 5),
        date(2025, 12, 5),
        # 2026
        date(2026, 1, 3),
        date(2026, 2, 2),
        date(2026, 3, 3),
        date(2026, 4, 2),
        date(2026, 5, 1),
        date(2026, 5, 31),
        date(2026, 6, 29),
        date(2026, 7, 28),
        # date(2026, 7, 29), # moved one day earlier
        date(2026, 8, 28),
        date(2026, 9, 26),
        date(2026, 10, 26),
        date(2026, 11, 24),
        date(2026, 12, 24),
        # 2027
        date(2027, 1, 22),
        date(2027, 2, 21),
        date(2027, 3, 22),
        date(2027, 4, 21),
        date(2027, 5, 20),
        date(2027, 6, 19),
        date(2027, 7, 18),
        date(2027, 8, 17),
        date(2027, 9, 15),
        date(2027, 10, 15),
        date(2027, 11, 13),
        date(2027, 12, 13),
    ]

    @classmethod
    def _get_config(cls):
        """Lazily load and cache the config."""
        if not hasattr(cls, "_config"):
            cls._config = configparser.ConfigParser()
            cls._config.read(ProjectPaths().uposatha_day_ini)
        return cls._config

    @classmethod
    def uposatha_today(cls) -> bool:
        """Check if today is an uposatha day."""
        return date.today() in cls.UPOSATHA_DATES

    @classmethod
    def get_baseline_count(cls) -> int:
        """Return the correct baseline count for calculating new words.
        If already rotated today, return previous_count. Otherwise return count."""
        config = cls._get_config()
        try:
            saved_date = config.get("uposatha", "date")
            if saved_date == date.today().isoformat():
                return int(config.get("uposatha", "previous_count"))
        except (configparser.NoOptionError, ValueError):
            pass
        try:
            return int(config.get("uposatha", "count"))
        except (configparser.NoOptionError, ValueError):
            return 0

    @classmethod
    def rotate_count(cls, new_count: int) -> bool:
        """Rotate counts: current becomes previous, new becomes current, stamp today's date.
        Skips if already rotated today."""
        try:
            pr.green_tmr("updating uposatha count")
            config = cls._get_config()

            try:
                saved_date = config.get("uposatha", "date")
                if saved_date == date.today().isoformat():
                    pr.yes("skip")
                    return True
            except configparser.NoOptionError:
                pass

            try:
                current = config.get("uposatha", "count")
            except configparser.NoOptionError:
                current = "0"

            config["uposatha"] = {
                "previous_count": current,
                "count": str(new_count),
                "date": date.today().isoformat(),
            }
            with open(ProjectPaths().uposatha_day_ini, "w", encoding="utf-8") as f:
                config.write(f)
            pr.yes(new_count)
            return True
        except Exception:
            return False


if __name__ == "__main__":
    exit(0 if UposathaManger.uposatha_today() else 1)
