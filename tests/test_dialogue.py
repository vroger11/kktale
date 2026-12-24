"""Tests for the rendering-independent dialogue state."""

import pytest

from kktale.dialogue import DialogueBox, DialogueLine


def test_dialogue_line_rejects_blank_text() -> None:
    """Reject dialogue lines whose text is empty or whitespace only."""
    with pytest.raises(ValueError, match="must not be empty"):
        DialogueLine(text="   ")


def test_typewriter_reveals_text_over_time() -> None:
    """Reveal characters progressively according to the configured speed."""
    box = DialogueBox([DialogueLine(text="Hello", speaker="mira")], characters_per_second=10.0)

    assert box.visible_text == ""
    assert box.is_line_complete is False
    assert box.current_line is not None

    box.update(0.25)
    assert box.visible_text == "He"

    box.update(10.0)
    assert box.visible_text == "Hello"
    assert box.is_line_complete is True

    box.update(1.0)
    assert box.visible_text == "Hello"


def test_non_positive_update_is_ignored() -> None:
    """Ignore zero and negative time steps."""
    box = DialogueBox([DialogueLine(text="Hello")], characters_per_second=10.0)

    box.update(0.0)
    box.update(-1.0)

    assert box.visible_text == ""


def test_advance_completes_then_moves_through_lines() -> None:
    """Complete an unfinished line, then move through and finish the box."""
    first = DialogueLine(text="One")
    second = DialogueLine(text="Two")
    box = DialogueBox([first, second], characters_per_second=1.0)

    assert box.advance() is True
    assert box.visible_text == "One"
    assert box.line_index == 0

    assert box.advance() is True
    assert box.line_index == 1
    assert box.current_line == second
    assert box.visible_text == ""

    box.update(1.0)
    assert box.visible_text == "T"

    assert box.advance() is True
    assert box.visible_text == "Two"

    assert box.advance() is False
    assert box.is_finished is True
    assert box.current_line is None
    assert box.visible_text == ""
    assert box.is_line_complete is True
    assert box.advance() is False


def test_empty_dialogue_is_finished_immediately() -> None:
    """Treat an empty dialogue box as finished."""
    box = DialogueBox()

    assert box.is_finished is True
    assert box.current_line is None
    assert box.is_line_complete is True
    assert box.visible_text == ""
    assert box.advance() is False


def test_load_restores_position_and_completion() -> None:
    """Restore a dialogue cursor at a specific line."""
    lines = [DialogueLine(text="First"), DialogueLine(text="Second"), DialogueLine(text="Third")]
    box = DialogueBox()

    box.load(lines, start_index=1, complete_current=True)
    assert box.line_index == 1
    assert box.visible_text == "Second"
    assert box.is_line_complete is True

    box.load(lines, start_index=2)
    assert box.line_index == 2
    assert box.visible_text == ""
    assert box.is_line_complete is False

    box.load(lines, start_index=len(lines))
    assert box.is_finished is True
    assert box.current_line is None


def test_load_rejects_out_of_range_index() -> None:
    """Reject start indices outside the valid range."""
    lines = [DialogueLine(text="Only")]

    with pytest.raises(ValueError, match="out of range"):
        DialogueBox(lines).load(lines, start_index=2)

    with pytest.raises(ValueError, match="out of range"):
        DialogueBox(lines).load(lines, start_index=-1)


def test_reset_restarts_current_lines() -> None:
    """Restart the configured lines from the beginning."""
    box = DialogueBox([DialogueLine(text="Alpha"), DialogueLine(text="Beta")])

    box.advance()
    box.advance()
    assert box.line_index == 1

    box.reset()

    assert box.line_index == 0
    assert box.visible_text == ""
    assert box.current_line == DialogueLine(text="Alpha")


def test_non_positive_speed_is_rejected() -> None:
    """Require a positive typewriter speed."""
    with pytest.raises(ValueError, match="greater than zero"):
        DialogueBox(characters_per_second=0)
