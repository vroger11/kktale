"""Tests for choice filtering, branching, and scene transitions."""

import pytest

from kktale.choices import Choice, ChoiceError, ChoiceManager
from kktale.game import GameStateError, SceneManager, Story, StoryError


def _branching_story() -> Story:
    """Build a small branching story for tests.

    Returns
    -------
    Story
        Story with an intro scene, two branches, and two endings.
    """
    return Story.from_dict(
        {
            "title": "Test Story",
            "start_scene": "intro",
            "characters": {},
            "scenes": {
                "intro": {
                    "lines": [{"text": "A fork in the road."}],
                    "choices": [
                        {
                            "text": "Take the lantern path.",
                            "next_scene": "lantern",
                            "set_flags": ["has_lantern"],
                        },
                        {
                            "text": "Follow the river.",
                            "next_scene": "river",
                            "set_flags": ["followed_river"],
                        },
                    ],
                },
                "lantern": {
                    "lines": [{"text": "The lanterns glow warmly."}],
                    "ending": True,
                    "ending_title": "Ending: Lanterns",
                },
                "river": {
                    "lines": [{"text": "The river runs silver."}],
                    "ending": True,
                    "ending_title": "Ending: River",
                },
            },
        }
    )


def _linear_story() -> Story:
    """Build a short linear story for save and restore tests.

    Returns
    -------
    Story
        Story whose first scene transitions to an ending scene.
    """
    return Story.from_dict(
        {
            "title": "Linear Story",
            "start_scene": "first",
            "characters": {},
            "scenes": {
                "first": {
                    "lines": [{"text": "One."}, {"text": "Two."}],
                    "next_scene": "last",
                },
                "last": {
                    "lines": [{"text": "Done."}],
                    "ending": True,
                    "ending_title": "Ending: Done",
                },
            },
        }
    )


def test_choice_requires_flags() -> None:
    """Offer a gated choice only when all required flags are set."""
    choice = Choice(text="Open the gate.", next_scene="gate", requires=("has_key", "met_guard"))

    assert choice.is_available(set()) is False
    assert choice.is_available({"has_key"}) is False
    assert choice.is_available({"has_key", "met_guard"}) is True


def test_choice_rejects_blank_fields() -> None:
    """Reject choices with blank labels or destinations."""
    with pytest.raises(ValueError, match="text"):
        Choice(text=" ", next_scene="next")

    with pytest.raises(ValueError, match="next_scene"):
        Choice(text="Go", next_scene=" ")


def test_choice_manager_filters_by_flags() -> None:
    """Present only choices whose requirements are satisfied."""
    locked = Choice(text="Locked", next_scene="locked", requires=("key",))
    open_choice = Choice(text="Open", next_scene="open")
    manager = ChoiceManager()

    assert manager.is_active is False
    manager.present([locked, open_choice], flags=set())
    assert manager.available == (open_choice,)
    assert manager.is_active is True

    manager.present([locked, open_choice], flags={"key"})
    assert manager.available == (locked, open_choice)


def test_select_returns_choice_and_clears_manager() -> None:
    """Return the selected choice and clear all presented choices."""
    first = Choice(text="First", next_scene="a")
    second = Choice(text="Second", next_scene="b")
    manager = ChoiceManager()
    manager.present([first, second])

    selected = manager.select(1)

    assert selected == second
    assert manager.available == ()
    assert manager.is_active is False
    with pytest.raises(ChoiceError, match="No choices"):
        manager.select(0)


def test_select_invalid_index_keeps_choices_available() -> None:
    """Keep choices available when an invalid index is requested."""
    choice = Choice(text="Only", next_scene="a")
    manager = ChoiceManager()
    manager.present([choice])

    with pytest.raises(ChoiceError, match="out of range"):
        manager.select(1)

    with pytest.raises(ChoiceError, match="out of range"):
        manager.select(-1)

    assert manager.available == (choice,)
    assert manager.select(0) == choice


def test_present_with_no_available_choices_is_inactive() -> None:
    """Become inactive when every choice is locked."""
    manager = ChoiceManager()
    manager.present([Choice(text="Locked", next_scene="a", requires=("key",))])

    assert manager.available == ()
    assert manager.is_active is False
    with pytest.raises(ChoiceError, match="No choices"):
        manager.select(0)


def test_branching_scene_choice_sets_flags_and_reaches_ending() -> None:
    """Follow a selected branch, record flags, and reach its ending."""
    manager = SceneManager(_branching_story())

    start_scene = manager.start_new_game()
    assert start_scene.id == "intro"
    assert manager.is_playing is True
    assert manager.is_waiting_for_choice is False

    manager.advance_dialogue()
    assert manager.is_waiting_for_choice is False
    manager.advance_dialogue()
    assert manager.is_waiting_for_choice is True
    assert [choice.next_scene for choice in manager.choices.available] == ["lantern", "river"]

    selected = manager.select_choice(0)

    assert selected.set_flags == ("has_lantern",)
    assert manager.state.flags == {"has_lantern"}
    assert manager.current_scene is not None
    assert manager.current_scene.id == "lantern"
    assert manager.state.visited_scenes == ["intro", "lantern"]
    assert manager.is_waiting_for_choice is False

    manager.advance_dialogue()
    manager.advance_dialogue()

    assert manager.is_ending is True
    assert manager.state.ending_title == "Ending: Lanterns"
    assert manager.is_playing is False


def test_scene_choice_requires_filters_available_options() -> None:
    """Offer only scene choices whose required flags are already set."""
    story = Story.from_dict(
        {
            "title": "Gated",
            "start_scene": "intro",
            "characters": {},
            "scenes": {
                "intro": {
                    "lines": [{"text": "Choose."}],
                    "choices": [
                        {"text": "Free", "next_scene": "end"},
                        {"text": "Secret", "next_scene": "end", "requires": ["secret"]},
                    ],
                },
                "end": {"ending": True, "ending_title": "End"},
            },
        }
    )
    manager = SceneManager(story, dialogue_speed=100.0)
    manager.start_new_game()
    manager.update(1.0)
    manager.advance_dialogue()
    manager.advance_dialogue()

    assert [choice.text for choice in manager.choices.available] == ["Free"]


def test_snapshot_and_restore_preserve_progress() -> None:
    """Snapshot progress and restore it in a fresh scene manager."""
    first = SceneManager(_linear_story(), dialogue_speed=100.0)
    first.start_new_game()
    first.advance_dialogue()
    first.advance_dialogue()
    first.update(1.5)
    assert first.dialogue.line_index == 1

    snapshot = first.snapshot()
    restored = SceneManager(_linear_story(), dialogue_speed=10.0)
    active_scene = restored.restore(snapshot)

    assert active_scene.id == "first"
    assert restored.dialogue.line_index == 1
    assert restored.dialogue.visible_text == "Two."
    assert restored.dialogue.is_line_complete is True
    assert restored.state.visited_scenes == ["first"]
    assert restored.state.play_time_seconds == pytest.approx(1.5)

    restored.advance_dialogue()
    assert restored.current_scene is not None
    assert restored.current_scene.id == "last"

    restored.advance_dialogue()
    restored.advance_dialogue()
    assert restored.is_ending is True
    assert restored.state.ending_title == "Ending: Done"


def test_restore_at_completed_dialogue_reopens_choices() -> None:
    """Restore a snapshot taken while choices are active."""
    manager = SceneManager(_branching_story(), dialogue_speed=100.0)
    manager.start_new_game()
    manager.update(1.0)
    manager.advance_dialogue()
    manager.advance_dialogue()
    assert manager.is_waiting_for_choice is True

    snapshot = manager.snapshot()
    assert snapshot.line_index == 1

    restored = SceneManager(_branching_story(), dialogue_speed=100.0)
    restored.restore(snapshot)

    assert restored.current_scene is not None
    assert restored.current_scene.id == "intro"
    assert restored.is_waiting_for_choice is True
    assert len(restored.choices.available) == 2


def test_snapshot_before_start_and_invalid_restore_raise() -> None:
    """Reject snapshots before play starts and out-of-range restores."""
    manager = SceneManager(_linear_story())
    with pytest.raises(GameStateError, match="before a game has started"):
        manager.snapshot()

    manager.start_new_game()
    snapshot = manager.snapshot()
    snapshot.line_index = 99
    with pytest.raises(GameStateError, match="out of range"):
        manager.restore(snapshot)


def test_advance_is_ignored_while_waiting_for_choice() -> None:
    """Do not advance dialogue while the player must choose."""
    manager = SceneManager(_branching_story(), dialogue_speed=100.0)
    manager.start_new_game()
    manager.update(1.0)
    manager.advance_dialogue()
    manager.advance_dialogue()
    assert manager.is_waiting_for_choice is True

    manager.advance_dialogue()

    assert manager.is_waiting_for_choice is True
    assert manager.current_scene is not None
    assert manager.current_scene.id == "intro"


def test_story_validation_rejects_broken_references() -> None:
    """Reject stories with unknown start, next, or choice scenes."""
    with pytest.raises(StoryError, match="start_scene"):
        Story.from_dict({"title": "Broken", "start_scene": "missing", "scenes": {"a": {}}})

    with pytest.raises(StoryError, match="next_scene"):
        Story.from_dict(
            {
                "title": "Broken",
                "start_scene": "a",
                "scenes": {"a": {"next_scene": "missing"}},
            }
        )

    with pytest.raises(StoryError, match="choice 0"):
        Story.from_dict(
            {
                "title": "Broken",
                "start_scene": "a",
                "scenes": {
                    "a": {
                        "choices": [{"text": "Go", "next_scene": "missing"}],
                    }
                },
            }
        )
