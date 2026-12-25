"""Pure habit analytics."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, timedelta
from collections import Counter


def streaks(checkins: set[date], through: date | None = None) -> tuple[int, int]:
    if not checkins: return 0, 0
    end = through or date.today()
    current = 0
    cursor = end
    while cursor in checkins:
        current += 1; cursor -= timedelta(days=1)
    best = run = 0
    cursor = min(max(checkins), end)
    while cursor >= min(checkins):
        if cursor in checkins: run += 1; best = max(best, run)
        else: run = 0
        cursor -= timedelta(days=1)
    return current, best


def weekly_completion(checkins: set[date], target: int, through: date | None = None) -> float:
    end = through or date.today()
    start = end - timedelta(days=end.weekday())
    count = sum(start <= d <= end for d in checkins)
    return min(100.0, count / target * 100) if target else 0.0


def window_stats(checkins: set[date], days: int, through: date | None = None) -> tuple[int, float]:
    end = through or date.today(); start = end - timedelta(days=days - 1)
    count = sum(start <= d <= end for d in checkins)
    return count, count / days * 100


def heatmap_levels(checkins: set[date], weeks: int = 26, through: date | None = None) -> list[list[int]]:
    end = through or date.today()
    start = end - timedelta(days=end.weekday() + 7 * (weeks - 1))
    result = []
    for week in range(weeks):
        col = []
        for row in range(7):
            day = start + timedelta(days=week * 7 + row)
            col.append(1 if day in checkins else 0)
        result.append(col)
    return result


@dataclass(frozen=True)
class HabitStats:
    current_streak: int
    best_streak: int
    weekly_percent: float
    thirty_day_count: int
    thirty_day_percent: float
    ninety_day_count: int
    ninety_day_percent: float


def calculate_stats(checkins: set[date], target: int, through: date | None = None) -> HabitStats:
    current, best = streaks(checkins, through)
    week = weekly_completion(checkins, target, through)
    count30, pct30 = window_stats(checkins, 30, through)
    count90, pct90 = window_stats(checkins, 90, through)
    return HabitStats(current, best, week, count30, pct30, count90, pct90)
