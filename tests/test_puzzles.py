from __future__ import annotations

import random

import pytest

from solvamath.game import Game
from solvamath.models import DIFFICULTY_ORDER, Puzzle
from solvamath.puzzles import (
    TARGET_SETS,
    _operators,
    check_answer,
    daily_seed,
    make_puzzle,
    safe_eval_expression,
)


def test_every_puzzle_kind_accepts_its_answer() -> None:
    seen = set()
    for difficulty in DIFFICULTY_ORDER:
        rng = random.Random(20261118)
        for _ in range(80):
            puzzle = make_puzzle(rng, difficulty)
            seen.add(puzzle.kind)
            candidate = (
                puzzle.solution.split("=")[0].strip()
                if puzzle.kind == "target"
                else puzzle.answer
            )
            assert check_answer(puzzle, candidate), puzzle
            assert not check_answer(puzzle, "definitely wrong"), puzzle
    assert {"equation", "missing_number", "sequence", "true_false", "operators", "prime"} <= seen


def test_target_requires_all_numbers_once() -> None:
    rng = random.Random(4)
    puzzle = make_puzzle(rng, "expert")
    while puzzle.kind != "target":
        puzzle = make_puzzle(rng, "expert")
    assert check_answer(puzzle, puzzle.solution.split("=")[0].strip())
    assert not check_answer(puzzle, "24")
    assert not check_answer(puzzle, "1 + 2 + 3 + 4")
    assert not check_answer(puzzle, "6 * 6")


def test_target_accepts_unicode_times_and_divide() -> None:
    for numbers, solution in TARGET_SETS:
        puzzle = Puzzle(
            "target",
            "Make 24",
            "",
            "",
            "",
            solution + " = 24",
            tuple(numbers),
            24,
        )
        unicode_answer = solution.replace("*", "×").replace("/", "÷")
        assert check_answer(puzzle, unicode_answer), numbers
        assert check_answer(puzzle, solution), numbers


def test_safe_evaluator_rejects_code_and_unknown_names() -> None:
    assert safe_eval_expression("(6 + 6) * 2") == 24
    for bad in ("__import__('os')", "x + 1", "2 ** 100000000", "1 / 0", "1;2"):
        with pytest.raises(ValueError):
            safe_eval_expression(bad)


def test_daily_seed_and_generation_are_deterministic() -> None:
    first = [make_puzzle(random.Random(1234), "normal") for _ in range(8)]
    second = [make_puzzle(random.Random(1234), "normal") for _ in range(8)]
    assert first == second
    assert daily_seed() > 20000000


def test_game_scores_correct_answers_and_advances() -> None:
    game = Game("campaign", "easy", seed=7)
    result = game.submit(game.puzzle.answer)
    assert result.correct
    assert result.points > 0
    assert game.streak == 1
    assert game.attempts == 1
    assert game.advance()
    assert game.round_no == 2


def test_game_loses_life_on_wrong_answer_and_timeout() -> None:
    game = Game("campaign", "easy", seed=9)
    result = game.submit("wrong")
    assert not result.correct
    assert game.lives == 2
    game.advance()
    game.time_left = 1
    result = game.tick(1)
    assert result is not None
    assert result.timed_out
    assert game.lives == 1


def test_hint_costs_score_and_is_returned() -> None:
    game = Game("campaign", "easy", seed=11)
    hint = game.use_hint()
    assert hint == game.puzzle.hint
    assert game.hint_used
    assert game.score == 0


def test_zen_has_no_timer_or_death() -> None:
    game = Game("zen", "normal", seed=21)
    assert not game.mode.timed
    assert game.lives == 999
    assert game.tick(9) is None


def test_run_finishes_after_round_limit() -> None:
    game = Game("campaign", "easy", seed=31)
    for _ in range(game.round_limit):
        result = game.submit(game.puzzle.answer)
        if not result.finished:
            game.advance()
    assert game.finished


def test_prime_check_rejects_base_prime_with_answer() -> None:
    # Prime solutions name the answer first ("41 is the first prime after
    # 37."), so typing the base prime together with the answer must not pass.
    puzzle = Puzzle(
        "prime",
        "Prime step",
        "What is the next prime after 37?",
        "41",
        "Try the next odd numbers and test divisibility.",
        "41 is the first prime after 37.",
    )
    assert check_answer(puzzle, "41")
    assert check_answer(puzzle, puzzle.solution)
    assert not check_answer(puzzle, "37")
    assert not check_answer(puzzle, "37 41")


def test_operators_fallback_stays_in_operators_family() -> None:
    # An rng whose draws always fail the integral-range check must still get
    # an operators puzzle: the old fallback silently returned a
    # missing_number puzzle, changing the family mid-run.
    class AlwaysFractions:
        def __init__(self) -> None:
            self._cycle = iter([5, 2, 9, 4, 7, 3] * 60)

        def choice(self, seq):
            return 2 if isinstance(seq, tuple) else "/"

        def randint(self, _low: int, _high: int) -> int:
            return next(self._cycle)

    puzzle = _operators(AlwaysFractions())
    assert puzzle.kind == "operators"
    assert puzzle.answer == "++"
    assert check_answer(puzzle, puzzle.answer)
    assert check_answer(puzzle, " + + ")


def test_percent_puzzles_are_deterministic_and_checkable() -> None:
    first = [make_puzzle(random.Random(4242), "normal") for _ in range(40)]
    second = [make_puzzle(random.Random(4242), "normal") for _ in range(40)]
    assert first == second
    rng = random.Random(77)
    seen = 0
    for _ in range(300):
        puzzle = make_puzzle(rng, "normal")
        if puzzle.kind != "percent":
            continue
        seen += 1
        head, _, tail = puzzle.prompt.partition("% of ")
        percent = int(head.rsplit(" ", 1)[-1])
        base = int(tail.rstrip("?"))
        assert int(puzzle.answer) == percent * base // 100
        assert check_answer(puzzle, puzzle.answer)
        assert check_answer(puzzle, puzzle.solution)
        assert not check_answer(puzzle, "0")
    assert seen > 0


def test_timed_feedback_reports_elapsed_and_streak_praise() -> None:
    game = Game("campaign", "easy", seed=13)
    result = game.submit(game.puzzle.answer)
    assert result.correct
    assert result.message.startswith("Correct in ")
    assert game.streak == 1
    for _ in range(2):
        game.advance()
        result = game.submit(game.puzzle.answer)
        assert result.correct
    assert game.streak == 3
    assert result.message.startswith("Three in a row!")


def test_zen_feedback_omits_elapsed_time() -> None:
    game = Game("zen", "normal", seed=22)
    result = game.submit(game.puzzle.answer)
    assert result.correct
    assert result.message == f"Correct. +{result.points} points."


def test_numeric_answer_spray_rejected_and_solution_form_accepted() -> None:
    # Regression: matching first/last number anywhere let "999 5" pass.
    puzzle = Puzzle("equation", "Solve for x", "2x + 0 = 10", "5", "h", "x = 5")
    assert check_answer(puzzle, "5")
    assert check_answer(puzzle, "x = 5")
    assert not check_answer(puzzle, "999 5")
    assert not check_answer(puzzle, "5 999")
    assert not check_answer(puzzle, "x = 5 or 6")
    prime = Puzzle(
        "prime", "Prime step", "What is the next prime after 37?", "41", "h",
        "41 is the first prime after 37.",
    )
    assert check_answer(prime, "41 is the first prime after 37.")
    assert not check_answer(prime, "37 41")


def test_hint_charged_once_per_puzzle() -> None:
    game = Game("campaign", "easy", seed=11)
    game.score = 100
    game.use_hint()
    assert game.score == 100 - max(5, game.difficulty.points // 4)
    game.use_hint()
    assert game.score == 100 - max(5, game.difficulty.points // 4)


def test_streak_praise_hits_exactly_3_5_10() -> None:
    # Milestone boundaries: praise fires on 3, 5 and 10 and nowhere else.
    game = Game("endless", "easy", seed=5)
    messages: dict[int, str] = {}
    for _ in range(11):
        result = game.submit(game.puzzle.answer)
        assert result.correct
        messages[game.streak] = result.message
        if not result.finished:
            game.advance()
    assert messages[3].startswith("Three in a row!")
    assert messages[5].startswith("Five in a row, on fire!")
    assert messages[10].startswith("Ten in a row, unstoppable!")
    for streak in (1, 2, 4, 6, 11):
        assert messages[streak].startswith("Correct in "), streak


def test_answers_accept_unicode_minus() -> None:
    # The default branch normalises U+2212 (the true_false prompt shows it,
    # so players copy it); target and operators must accept it too.
    numbers, solution = (4, 6, 6, 8), "6 * 6 - 8 - 4"
    puzzle = Puzzle("target", "Make 24", "", "", "", solution + " = 24", numbers, 24)
    assert check_answer(puzzle, solution.replace("-", "−"))
    operators = Puzzle("operators", "Fill the operators", "1 ? 2 ? 3 = 2", "-+", "h", "1 - 2 + 3 = 2")
    assert check_answer(operators, "− +")
