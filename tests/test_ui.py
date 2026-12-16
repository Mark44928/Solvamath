from __future__ import annotations

from pathlib import Path

from solvamath.app import SolvamathApp
from solvamath.screens import GameScreen, MenuScreen
from solvamath.storage import Store


async def test_menu_boots_at_80x24(tmp_path: Path) -> None:
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert isinstance(app.screen, MenuScreen)
        assert app.screen.query_one("#start-campaign").display


async def test_menu_keybinds_t_and_x(tmp_path: Path) -> None:
    # t / x are advertised in the README and the menu hint; they must route to
    # cycle_theme / cycle_difficulty. Without a BINDINGS entry they did nothing.
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        before = app.store.settings.theme
        await pilot.press("t")
        await pilot.pause()
        assert app.store.settings.theme != before
        diff_before = app.store.settings.difficulty
        await pilot.press("x")
        await pilot.pause()
        assert app.store.settings.difficulty != diff_before


async def test_game_keybinds_h_and_k(tmp_path: Path) -> None:
    # H / K are advertised in the README and the game-hint line. They are
    # priority bindings, so they fire even while the answer Input is focused —
    # without priority, Input._on_key consumes printable keys as text input
    # and the keys silently typed into the box.
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        app.start_game("campaign")
        await pilot.pause()
        await pilot.pause()
        scr = app.screen
        assert isinstance(scr, GameScreen)
        answer = scr.query_one("#answer")
        answer.focus()
        await pilot.pause()
        await pilot.pause()
        # focused: H / K still fire the binding, they do not type into the box
        await pilot.press("h")
        await pilot.pause()
        await pilot.pause()
        assert answer.value == ""
        assert scr.game.hint_used is True
        before = scr.game.attempts
        await pilot.press("k")
        await pilot.pause()
        await pilot.pause()
        assert scr.game.attempts == before + 1


async def test_solution_form_accepted_for_every_puzzle(tmp_path: Path) -> None:
    # Every puzzle prints a human-readable solution ("x = 10", "next = 36",
    # "answer = 36") whose trailing value is the bare answer. Typing the
    # solution exactly as shown must be accepted, not rejected.
    import random

    from solvamath.puzzles import check_answer, make_puzzle

    rng = random.Random(7)
    kinds = set()
    for _ in range(200):
        p = make_puzzle(rng, "normal")
        if p.kind in ("target", "operators", "true_false"):
            continue
        kinds.add(p.kind)
        assert check_answer(p, p.solution), (p.kind, p.solution, p.answer)
        assert check_answer(p, p.answer)
    assert {"equation", "sequence", "missing_number", "prime"} <= kinds


async def test_menu_and_game_screen_boot(tmp_path: Path) -> None:
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(100, 30)) as pilot:
        await pilot.pause()
        assert isinstance(app.screen, MenuScreen)
        app.start_game("campaign")
        await pilot.pause()
        assert isinstance(app.screen, GameScreen)
        screen = app.screen
        assert "LIVES 3/3" in str(screen.query_one("#status-line").render())
        screen.query_one("#answer").value = screen.game.puzzle.answer
        await pilot.press("enter")
        await pilot.pause()
        assert screen.game.attempts == 1


async def test_timer_label_and_streak_flames(tmp_path: Path) -> None:
    # The countdown must be readable as text (not colour alone) and the
    # streak display grows flame glyphs with the streak.
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(100, 30)) as pilot:
        await pilot.pause()
        app.start_game("campaign")
        await pilot.pause()
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, GameScreen)
        label = screen.query_one("#timer-label")
        assert str(label.renderable) == f"{screen.game.time_left}s"
        screen.query_one("#answer").value = screen.game.puzzle.answer
        await pilot.press("enter")
        await pilot.pause()
        await pilot.pause()
        status = str(screen.query_one("#status-line").render())
        assert "STREAK 1" in status
        assert "▲" in status


async def test_zen_hides_timer_row(tmp_path: Path) -> None:
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(100, 30)) as pilot:
        await pilot.pause()
        app.start_game("zen")
        await pilot.pause()
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, GameScreen)
        assert not screen.query_one("#timer-row").display


async def test_narrow_class_survives_screen_switch(tmp_path: Path) -> None:
    # The "narrow" class (<64 cols) was applied only by App.on_resize to the
    # screen mounted at resize time, so switching screens at narrow width
    # silently dropped the single-column layout.
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(50, 24)) as pilot:
        await pilot.pause()
        assert isinstance(app.screen, MenuScreen)
        assert app.screen.has_class("narrow")
        app.start_game("campaign")
        await pilot.pause()
        await pilot.pause()
        assert isinstance(app.screen, GameScreen)
        assert app.screen.has_class("narrow")


async def test_timer_critical_boundary_is_strictly_below_25_percent(tmp_path: Path) -> None:
    # The countdown turns red strictly below one quarter of the round:
    # exactly 25% (15s of the 60s Easy limit) is still calm, 14s is critical.
    from textual.color import Color

    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        app.store.update_settings(difficulty="easy")
        app.start_game("campaign")
        await pilot.pause()
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, GameScreen)
        timer = screen.query_one("#timer")
        palette = app.palette
        screen.game.time_left = 15  # 15/60 == 25% exactly -> not critical
        screen._refresh_view()
        assert timer.styles.color == Color.parse(palette.accent)
        screen.game.time_left = 14  # below 25% -> critical
        screen._refresh_view()
        assert timer.styles.color == Color.parse(palette.error)


async def test_menu_cycles_through_every_difficulty(tmp_path: Path) -> None:
    # X must walk the full DIFFICULTY_ORDER and wrap; the menu used a private
    # copy of the order that would crash once difficulties grew.
    from solvamath.models import DIFFICULTY_ORDER

    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        start = app.store.settings.difficulty
        order = list(DIFFICULTY_ORDER)
        index = order.index(start)
        expected = [order[(index + step) % len(order)] for step in range(1, len(order) + 1)]
        seen = []
        for _ in order:
            await pilot.press("x")
            await pilot.pause()
            seen.append(app.store.settings.difficulty)
        assert seen == expected


def test_target_placeholder_example_really_makes_24() -> None:
    # The Make 24 placeholder is what players copy into the box; it must be
    # a valid expression (the old "(6+6)*(8-4)" example evaluated to 48).
    import re

    from solvamath.puzzles import TARGET_SETS, safe_eval_expression
    from solvamath.screens import PLACEHOLDERS

    example = PLACEHOLDERS["target"].split("e.g. ")[-1]
    assert safe_eval_expression(example) == 24
    digits = sorted(int(found) for found in re.findall(r"\d+", example))
    assert any(digits == sorted(numbers) for numbers, _ in TARGET_SETS)


async def test_shortcut_keys_still_type_into_answer_box(tmp_path: Path) -> None:
    # AnswerInput refuses to consume t/x/h/k so the game bindings survive,
    # but t/x have no game-screen binding: they must still type (answers
    # like "true"/"false" contain them).
    app = SolvamathApp(store=Store(tmp_path / "state.json"))
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        app.start_game("campaign")
        await pilot.pause()
        await pilot.pause()
        screen = app.screen
        assert isinstance(screen, GameScreen)
        box = screen.query_one("#answer")
        box.focus()
        await pilot.pause()
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        await pilot.press("x")
        await pilot.pause()
        assert box.value == "tx"
