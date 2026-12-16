from __future__ import annotations

import json
from pathlib import Path

from solvamath.achievements import achievements_for
from solvamath.game import Game
from solvamath.storage import ScoreEntry, Settings, Store


def test_store_round_trip_and_profile(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    store = Store(path)
    store.update_settings(difficulty="hard", theme="bluney")
    game = Game("campaign", "hard", seed=77)
    assert game.submit(game.puzzle.answer).correct
    assert store.record_run(game)
    loaded = Store(path)
    assert loaded.settings.difficulty == "hard"
    assert loaded.settings.theme == "bluney"
    assert loaded.profile.runs == 1
    assert loaded.profile.solved == 1
    assert loaded.scores[0].score == game.score


def test_store_sanitizes_bad_settings(tmp_path: Path) -> None:
    store = Store(tmp_path / "state.json")
    store.update_settings(difficulty="nonsense", theme="nonsense")
    loaded = Store(tmp_path / "state.json")
    assert loaded.settings == Settings("normal", "greenit")


def test_achievements_unlock_from_profile() -> None:
    store = Store(Path("/nonexistent/solvamath-test.json"))
    store.profile.solved = 12
    store.profile.best_streak = 10
    store.profile.kinds["target"] = 5
    store.scores = [
        ScoreEntry(5000, "campaign", "normal", 10, 10, 10, "2026-11-18")
    ]
    keys = {badge.key for badge in achievements_for(store.profile, store.scores)}
    assert {"first-steps", "ten-club", "hot-streak", "unstoppable", "perfect", "target-tamer", "grandmaster"} <= keys


def test_store_survives_corrupt_state_files(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    # Truncated JSON, as a crashed write would leave.
    path.write_text('{"profile": {"runs": 3', encoding="utf-8")
    store = Store(path)
    assert store.profile.runs == 0
    # Wrong top-level type.
    path.write_text("[1, 2, 3]", encoding="utf-8")
    store = Store(path)
    assert store.scores == [] and store.profile.runs == 0
    # Wrong-typed values, NaN/Infinity numbers, junk score entries.
    path.write_text(
        json.dumps({
            "settings": {"difficulty": 42, "theme": None},
            "profile": {
                "runs": "many", "solved": -5,
                "best_score": float("nan"), "best_streak": float("inf"),
                "kinds": {"target": "9"},
            },
            "scores": [
                {"score": "abc", "mode": "nonsense", "difficulty": "normal",
                 "solved": 1, "attempts": 1, "best_streak": 0, "date": "2026-01-01"},
                {"score": 50, "mode": "zen", "difficulty": "easy",
                 "solved": 2, "attempts": 2, "best_streak": 1, "date": "2026-01-02"},
                "not-a-dict",
                42,
            ],
        }),
        encoding="utf-8",
    )
    store = Store(path)
    assert store.settings == Settings("normal", "greenit")
    assert store.profile.runs == 0          # "many" -> 0
    assert store.profile.solved == 0        # -5 clamped to 0
    assert store.profile.best_score == 0    # NaN -> 0
    assert store.profile.best_streak == 0   # Infinity -> 0
    assert store.profile.kinds == {"target": 9}
    assert [entry.mode for entry in store.scores] == ["zen"]
    # The store is still fully usable afterwards.
    game = Game("campaign", "normal", seed=3)
    store.record_run(game)
    assert store.profile.runs == 1


def test_record_run_assigns_monotonic_seq(tmp_path: Path) -> None:
    store = Store(tmp_path / "state.json")
    for seed in (1, 2, 3):
        store.record_run(Game("campaign", "normal", seed=seed))
    assert sorted(entry.seq for entry in store.scores) == [1, 2, 3]
    loaded = Store(tmp_path / "state.json")
    assert sorted(entry.seq for entry in loaded.scores) == [1, 2, 3]


def test_storage_theme_keys_match_theme_order() -> None:
    from solvamath.storage import THEME_KEYS
    from solvamath.theme import THEME_ORDER
    assert THEME_KEYS == THEME_ORDER
