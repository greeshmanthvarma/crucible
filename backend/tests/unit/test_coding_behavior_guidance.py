from collections.abc import Iterable

from crucible.context.manager import validated_advice
from crucible.engine.coding_behavior import (
    BehaviorObservation,
    ToolObservation,
    coding_guidance,
    step_guidance,
)


def observe(
    step: int, remaining: int, tools: Iterable[ToolObservation] = ()
) -> BehaviorObservation:
    return BehaviorObservation(
        step, remaining, 100, 150_000, 300.0, tuple(tools), False
    )


def test_coding_guidance_is_valid_advice_and_mentions_limits() -> None:
    text = coding_guidance()
    assert validated_advice(text) == text
    assert "edit_file" in text and "note" in text.lower()


def test_step_guidance_reports_request_and_tokens() -> None:
    text = step_guidance(observe(3, 17))
    assert "request 3 of 20" in text and "150000" in text
    assert "Stop investigating" not in text


def test_step_guidance_pushes_edit_at_halfway_without_edit() -> None:
    text = step_guidance(
        observe(10, 10, [ToolObservation("read_file", "succeeded", None)])
    )
    assert "Stop investigating" in text


def test_step_guidance_quiet_after_recent_edit() -> None:
    text = step_guidance(
        observe(12, 8, [ToolObservation("edit_file", "succeeded", None)])
    )
    assert "Stop investigating" not in text


def test_step_guidance_final_requests_warning() -> None:
    assert "Only 2 requests remain" in step_guidance(observe(18, 2))


def test_verify_nudge_after_unverified_edit() -> None:
    observation = BehaviorObservation(
        4, 16, 100, 150_000, 300.0, (), False, mutated=True
    )
    assert "You edited code but have not run it since." in step_guidance(observation)


def test_no_nudge_after_command_following_edit() -> None:
    observation = BehaviorObservation(
        4,
        16,
        100,
        150_000,
        300.0,
        (),
        False,
        mutated=True,
        command_since_last_mutation=True,
    )
    assert "You edited code" not in step_guidance(observation)


def test_final_warning_demands_verification() -> None:
    observation = BehaviorObservation(
        18, 2, 100, 150_000, 300.0, (), False, mutated=True
    )
    assert (
        "Verify your edit with one focused command before finishing. "
        "Only 2 requests remain" in step_guidance(observation)
    )


def test_scratch_files_cleanup_guidance() -> None:
    assert (
        "delete any reproduction script you create before finishing"
        in coding_guidance()
    )
