"""Tests for the bundled bilingual story and gameplay history."""

from collections import deque

import pytest

from kktale.game import SceneManager, Story, StoryError, load_story
from kktale.localization import LocalizedText


def _assert_localized(value: object) -> None:
    """Assert that a localized story field contains both locales.

    Parameters
    ----------
    value : object
        Field value to validate.
    """
    if isinstance(value, LocalizedText):
        assert set(value.translations) == {"en", "fr"}
        assert all(text.strip() for text in value.translations.values())


def test_bundled_story_is_complete_and_bilingual() -> None:
    """Validate the bundled 67-scene story and all localized fields."""
    story = load_story()
    assert len(story.scenes) == 67
    assert story.start_scene == "village_arrival"
    assert story.title_for("en") == "Krikri's Tales"
    assert story.title_for("fr") == "Les Contes de Krikri"
    assert story.subtitle_for("en").startswith("A burlesque adventure")
    assert story.subtitle_for("fr").startswith("Une aventure burlesque")
    assert story.scenes["ending_yes"].ending_title_for("fr") == (
        "Fin : Une couronne et une plume rousse"
    )
    assert story.scenes["ending_no"].ending_title_for("en") == "Ending: Friends of the Realm"

    for profile in story.characters.values():
        assert isinstance(profile.name, LocalizedText)
        _assert_localized(profile.name)
    for scene in story.scenes.values():
        _assert_localized(scene.ending_title)
        for line in scene.lines:
            assert isinstance(line.text, LocalizedText)
            _assert_localized(line.text)
        for choice in scene.choices:
            assert isinstance(choice.text, LocalizedText)
            _assert_localized(choice.text)
        if not scene.ending:
            assert scene.choices or scene.next_scene is not None, scene.id


def test_bundled_story_scenes_are_reachable_from_start() -> None:
    """Verify every scene can be reached from the starting scene."""
    story = load_story()
    seen = {story.start_scene}
    queue = deque([story.start_scene])
    while queue:
        scene = story.get_scene(queue.popleft())
        targets = [choice.next_scene for choice in scene.choices]
        if scene.next_scene is not None:
            targets.append(scene.next_scene)
        for target in targets:
            if target not in seen:
                seen.add(target)
                queue.append(target)
    assert seen == set(story.scenes)
    assert len(story.scenes) == 67


def test_story_requires_complete_translations() -> None:
    """Raise StoryError when a localized story field misses a locale."""
    with pytest.raises(StoryError, match="missing translation"):
        Story.from_dict(
            {
                "title": {"en": "Only English"},
                "start_scene": "a",
                "scenes": {"a": {"ending": True}},
            }
        )
    with pytest.raises(StoryError, match="missing translation"):
        Story.from_dict(
            {
                "title": "Story",
                "start_scene": "a",
                "scenes": {
                    "a": {
                        "lines": [{"text": {"en": "Line"}}],
                        "ending": True,
                    }
                },
            }
        )
    with pytest.raises(StoryError, match="missing translation"):
        Story.from_dict(
            {
                "title": "Story",
                "start_scene": "a",
                "characters": {"hero": {"name": {"en": "Hero"}}},
                "scenes": {"a": {"ending": True}},
            }
        )


def test_conditional_lines_filter_on_flags() -> None:
    """Filter conditional lines using positive and negative flag checks."""
    story = load_story()
    troll_glade = story.get_scene("troll_glade")
    with_companions = troll_glade.visible_lines({"companions_joined"})
    without_companions = troll_glade.visible_lines(set())
    assert len(with_companions) == 5
    assert len(without_companions) == 5
    assert with_companions[3].speaker == "guigui"
    assert with_companions[3].expression == "sneaky"
    assert without_companions[3].speaker is None
    assert "Guigui's voice" in without_companions[3].text_for("en")

    prison = story.get_scene("prison_cell")
    assert len(prison.visible_lines(set())) == 3
    drunk_lines = prison.visible_lines({"drunk"})
    assert len(drunk_lines) == 5
    assert drunk_lines[3].expression == "tipsy"
    assert "deux chopes" in drunk_lines[3].text_for("fr")


def _conditional_story() -> Story:
    """Build a short story with conditional lines and choices.

    Returns
    -------
    Story
        Story whose second scene varies with the ``flag`` flag.
    """
    return Story.from_dict(
        {
            "title": {"en": "Conditional", "fr": "Conditionnel"},
            "start_scene": "intro",
            "characters": {},
            "scenes": {
                "intro": {
                    "lines": [{"text": {"en": "Choose.", "fr": "Choisissez."}}],
                    "choices": [
                        {
                            "text": {"en": "Set flag", "fr": "Poser le drapeau"},
                            "next_scene": "result",
                            "set_flags": ["flag"],
                        },
                        {
                            "text": {"en": "Skip flag", "fr": "Sans drapeau"},
                            "next_scene": "result",
                        },
                    ],
                },
                "result": {
                    "lines": [
                        {"text": {"en": "Always.", "fr": "Toujours."}},
                        {
                            "text": {"en": "Flagged.", "fr": "Marqué."},
                            "requires": ["flag"],
                        },
                        {
                            "text": {"en": "Unflagged.", "fr": "Non marqué."},
                            "forbids": ["flag"],
                        },
                    ],
                    "ending": True,
                    "ending_title": {"en": "End", "fr": "Fin"},
                },
            },
        }
    )


def test_scene_manager_uses_conditional_lines_and_history() -> None:
    """Apply flag filters in dialogues and record lines and decisions."""
    story = _conditional_story()
    manager = SceneManager(story, dialogue_speed=100.0, locale="fr")
    manager.start_new_game()
    manager.advance_dialogue()
    manager.advance_dialogue()
    assert manager.is_waiting_for_choice is True
    manager.select_choice(0)

    result = manager.current_scene
    assert result is not None
    assert result.id == "result"
    assert [line.text_for("fr") for line in manager.dialogue.lines] == [
        "Toujours.",
        "Marqué.",
    ]
    assert [entry.kind for entry in manager.history] == ["line", "choice", "line"]
    assert manager.history[1].text_for("fr") == "Poser le drapeau"
    assert manager.history[2].text_for("fr") == "Toujours."
    assert manager.history[2].scene_id == "result"


def test_conditional_scene_save_and_restore_in_both_locales() -> None:
    """Save and restore filtered dialogue line indexes in either locale."""
    story = _conditional_story()
    manager = SceneManager(story, dialogue_speed=100.0, locale="en")
    manager.start_new_game()
    manager.advance_dialogue()
    manager.advance_dialogue()
    manager.select_choice(0)
    manager.update(1.0)
    manager.advance_dialogue()
    snapshot = manager.snapshot()
    assert snapshot.line_index == 1

    for locale, expected, ending_title in (
        ("en", "Flagged.", "End"),
        ("fr", "Marqué.", "Fin"),
    ):
        restored = SceneManager(story, dialogue_speed=10.0, locale=locale)
        restored.restore(snapshot)
        assert restored.current_scene is not None
        assert restored.current_scene.id == "result"
        assert restored.dialogue.line_index == 1
        assert restored.dialogue.visible_text == expected
        assert restored.dialogue.is_line_complete is True
        restored.advance_dialogue()
        restored.advance_dialogue()
        assert restored.is_ending is True
        assert restored.state.ending_title == ending_title


def test_invalid_conditional_line_flags_fail_story_validation() -> None:
    """Reject malformed conditional flag lists in story JSON."""
    with pytest.raises(StoryError, match="requires"):
        Story.from_dict(
            {
                "title": "Bad",
                "start_scene": "a",
                "scenes": {
                    "a": {
                        "lines": [{"text": "Line", "requires": "flag"}],
                        "ending": True,
                    }
                },
            }
        )


def test_restore_preserves_history_and_localized_text() -> None:
    """Restore transcript entries without duplicating the current line."""
    story = _conditional_story()
    manager = SceneManager(story, dialogue_speed=100.0, locale="fr")
    manager.start_new_game()
    manager.advance_dialogue()
    manager.advance_dialogue()
    manager.select_choice(0)
    snapshot = manager.snapshot()

    restored = SceneManager(story, dialogue_speed=10.0, locale="fr")
    restored.restore(snapshot)
    assert [entry.kind for entry in restored.history] == ["line", "choice", "line"]
    assert restored.history[1].text_for("fr") == "Poser le drapeau"
    assert restored.history[2].text_for("fr") == "Toujours."


def test_history_keeps_every_previous_line_across_scenes() -> None:
    """Record every displayed line from all visited scenes in order."""
    story = Story.from_dict(
        {
            "title": "Backlog",
            "start_scene": "one",
            "characters": {},
            "scenes": {
                "one": {
                    "lines": [{"text": "First."}, {"text": "Second."}],
                    "next_scene": "two",
                },
                "two": {
                    "lines": [{"text": "Third."}, {"text": "Fourth."}],
                    "ending": True,
                    "ending_title": "Done",
                },
            },
        }
    )
    manager = SceneManager(story, dialogue_speed=100.0)
    manager.start_new_game()
    for _ in range(8):
        if manager.is_ending:
            break
        manager.update(1.0)
        manager.advance_dialogue()

    lines = [entry.text_for("en") for entry in manager.history if entry.kind == "line"]
    assert lines == ["First.", "Second.", "Third.", "Fourth."]
    assert [entry.scene_id for entry in manager.history] == ["one", "one", "two", "two"]
