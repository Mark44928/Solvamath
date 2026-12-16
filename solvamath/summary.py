"""Small derived views for the stats screen."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping

from .storage import Profile, ScoreEntry


def accuracy_percent(profile: Profile) -> float:
    return profile.solved / profile.attempts * 100 if profile.attempts else 0.0


def kind_breakdown(counts: Mapping[str, int]) -> str:
    """One-line 'kind×n' summary of solved puzzle kinds, busiest first."""
    if not counts:
        return "none yet"
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return " · ".join(f"{kind}×{count}" for kind, count in ordered)


def mode_counts(scores: list[ScoreEntry]) -> list[tuple[str, int]]:
    counts = Counter(entry.mode for entry in scores)
    return sorted(counts.items())


def recent_scores(scores: list[ScoreEntry], limit: int = 8) -> list[int]:
    # Date alone has day resolution and the stored list is score-ordered, so
    # same-day runs would stay in score order; seq breaks the tie chronologically.
    chronological = sorted(scores, key=lambda entry: (entry.date, entry.seq))
    return [entry.score for entry in chronological[-limit:]]


def sparkline(values: list[int]) -> str:
    if not values:
        return ""
    low, high = min(values), max(values)
    if high == low:
        return "─" * len(values)
    blocks = "▁▂▃▄▅▆▇█"
    return "".join(blocks[round((value - low) / (high - low) * (len(blocks) - 1))] for value in values)
