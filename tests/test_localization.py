"""Tests for localized text parsing, UI strings, and locale detection."""

import pytest

from kktale.dialogue import DialogueBox, DialogueLine
from kktale.localization import (
    LocalizationError,
    LocalizedText,
    detect_locale,
    parse_localized,
    resolve_text,
    ui_text,
)


def test_detect_locale_prefers_valid_override() -> None:
    """Use a supported ``KKTALE_LOCALE`` value before system settings."""
    assert detect_locale({"KKTALE_LOCALE": "fr", "LANG": "en_US.UTF-8"}) == "fr"
    assert detect_locale({"KKTALE_LOCALE": "EN"}) == "en"
    assert detect_locale({"KKTALE_LOCALE": "de", "LANG": "fr_FR.UTF-8"}) == "en"


def test_detect_locale_falls_back_to_system_language() -> None:
    """Read the system locale when no override is present."""
    assert detect_locale({"LANG": "fr_FR.UTF-8"}) == "fr"
    assert detect_locale({"LC_ALL": "en_GB.UTF-8"}) == "en"
    assert detect_locale({"LANG": "de_DE.UTF-8"}) == "en"
    assert detect_locale({}) == "en"


def test_parse_localized_accepts_plain_strings_and_full_mappings() -> None:
    """Accept legacy plain strings and complete English/French objects."""
    plain = parse_localized("Hello", "line.text")
    assert resolve_text(plain, "en") == "Hello"
    assert resolve_text(plain, "fr") == "Hello"

    localized = parse_localized({"en": "Hello", "fr": "Bonjour"}, "line.text")
    assert isinstance(localized, LocalizedText)
    assert localized.for_locale("en") == "Hello"
    assert localized.for_locale("fr") == "Bonjour"
    assert localized.for_locale("de") == "Hello"


def test_parse_localized_rejects_missing_translations() -> None:
    """Reject localized objects that omit a required locale."""
    with pytest.raises(LocalizationError, match="missing translation"):
        parse_localized({"en": "Hello"}, "line.text")
    with pytest.raises(LocalizationError, match="missing translation"):
        parse_localized({"fr": "Bonjour"}, "line.text")
    with pytest.raises(LocalizationError, match="non-empty"):
        parse_localized({"en": "Hello", "fr": " "}, "line.text")


def test_ui_text_localizes_and_formats_messages() -> None:
    """Return localized interface strings with substituted values."""
    assert ui_text("new_game", "en") == "New Game"
    assert ui_text("new_game", "fr") == "Nouvelle partie"
    assert ui_text("saved", "en", slot=1) == "Game saved to slot 1."
    assert ui_text("saved", "fr", slot=1) == "Partie sauvegardée dans l'emplacement 1."
    assert ui_text("history", "fr") == "Historique"


def test_dialogue_box_resolves_localized_text() -> None:
    """Typewriter text follows the dialogue box locale."""
    line = DialogueLine(text=LocalizedText({"en": "Hello", "fr": "Bonjour"}))
    box = DialogueBox([line], characters_per_second=10.0, locale="en")
    box.update(0.3)
    assert box.visible_text == "Hel"

    box.set_locale("fr")
    assert box.visible_text == "Bon"
    box.update(10.0)
    assert box.visible_text == "Bonjour"
    assert box.is_line_complete is True


def test_dialogue_box_keeps_completed_line_complete_when_locale_changes() -> None:
    """Switch locale on a fully revealed line without truncating it."""
    line = DialogueLine(text=LocalizedText({"en": "Hello", "fr": "Bonjour"}))
    box = DialogueBox([line], characters_per_second=100.0, locale="en")
    box.update(1.0)
    assert box.visible_text == "Hello"
    box.set_locale("fr")
    assert box.visible_text == "Bonjour"
    assert box.is_line_complete is True
