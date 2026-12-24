"""Localized story text, UI string catalog, and locale detection."""

import os
from collections.abc import Mapping
from dataclasses import dataclass

__all__ = [
    "DEFAULT_LOCALE",
    "SUPPORTED_LOCALES",
    "UI_STRINGS",
    "LocalizationError",
    "LocalizedText",
    "detect_locale",
    "parse_localized",
    "resolve_text",
    "ui_text",
]

SUPPORTED_LOCALES = ("en", "fr")
DEFAULT_LOCALE = "en"

UI_STRINGS: dict[str, dict[str, str]] = {
    "new_game": {"en": "New Game", "fr": "Nouvelle partie"},
    "continue": {"en": "Continue", "fr": "Continuer"},
    "quit": {"en": "Quit", "fr": "Quitter"},
    "overline": {"en": "A VISUAL NOVEL", "fr": "UN ROMAN VISUEL"},
    "title_hint": {
        "en": "Enter: new game   |   Esc: quit",
        "fr": "Entrée : nouvelle partie   |   Échap : quitter",
    },
    "save": {"en": "Save", "fr": "Sauver"},
    "title": {"en": "Title", "fr": "Titre"},
    "saved": {
        "en": "Game saved to slot {slot}.",
        "fr": "Partie sauvegardée dans l'emplacement {slot}.",
    },
    "no_save": {"en": "No saved game found.", "fr": "Aucune sauvegarde trouvée."},
    "loaded": {"en": "Loaded slot {slot}.", "fr": "Emplacement {slot} chargé."},
    "save_failed": {"en": "Save failed: {error}", "fr": "Échec de la sauvegarde : {error}"},
    "load_failed": {"en": "Load failed: {error}", "fr": "Échec du chargement : {error}"},
    "could_not_load_save": {
        "en": "Could not load save: {error}",
        "fr": "Impossible de charger la sauvegarde : {error}",
    },
    "could_not_load_story": {
        "en": "Could not load story: {error}",
        "fr": "Impossible de charger l'histoire : {error}",
    },
    "could_not_open_window": {
        "en": "Could not open a game window: {error}",
        "fr": "Impossible d'ouvrir la fenêtre de jeu : {error}",
    },
    "narration": {"en": "Narration", "fr": "Narration"},
    "continue_hint": {"en": "Space / Click  >>", "fr": "Espace / Clic  >>"},
    "choice_prompt": {"en": "What will you do?", "fr": "Que faites-vous ?"},
    "play_again": {"en": "Play Again", "fr": "Rejouer"},
    "title_screen": {"en": "Title Screen", "fr": "Écran titre"},
    "the_end": {"en": "THE END", "fr": "FIN"},
    "thanks": {"en": "Thank you for playing.", "fr": "Merci d'avoir joué."},
    "ending_hint": {
        "en": "Enter: play again   |   Esc: title   |   Q: quit",
        "fr": "Entrée : rejouer   |   Échap : titre   |   Q : quitter",
    },
    "language": {"en": "Language", "fr": "Langue"},
    "english": {"en": "English", "fr": "English"},
    "french": {"en": "Français", "fr": "Français"},
    "history": {"en": "History", "fr": "Historique"},
    "history_subtitle": {
        "en": "Previous choices and text",
        "fr": "Choix et textes précédents",
    },
    "history_empty": {"en": "Nothing has been read yet.", "fr": "Rien n'a encore été lu."},
    "history_hint": {
        "en": "Wheel / drag / Up / Down: scroll   |   Esc: close",
        "fr": "Molette / glisser / Haut / Bas : défiler   |   Échap : fermer",
    },
    "history_short_hint": {"en": "Esc: menu", "fr": "Échap : menu"},
    "scroll_up": {"en": "Up", "fr": "Haut"},
    "scroll_down": {"en": "Down", "fr": "Bas"},
    "pause_title": {"en": "Paused", "fr": "Pause"},
    "resume": {"en": "Resume", "fr": "Reprendre"},
    "pause_hint": {"en": "Esc: resume", "fr": "Échap : reprendre"},
    "choice_label": {"en": "Choice", "fr": "Choix"},
    "page": {"en": "Page {page}", "fr": "Page {page}"},
}


class LocalizationError(ValueError):
    """Raised when localized story data is malformed or incomplete."""


@dataclass(frozen=True, slots=True)
class LocalizedText:
    """Hold one text value for every supported locale.

    Attributes
    ----------
    translations : Mapping[str, str]
        Mapping from locale codes to non-empty text values.
    """

    translations: Mapping[str, str]

    def for_locale(self, locale: str) -> str:
        """Return the text for a locale.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            The localized text, falling back to the default locale when the
            requested locale is unavailable.
        """
        if locale in self.translations:
            return self.translations[locale]
        return self.translations[DEFAULT_LOCALE]


def parse_localized(
    value: object,
    context: str,
    *,
    allow_empty: bool = False,
) -> LocalizedText | str:
    """Validate and convert a localized story field.

    Plain strings are accepted for backwards compatibility and apply to every
    locale. A localized object must provide both ``en`` and ``fr`` entries.

    Parameters
    ----------
    value : object
        Raw decoded JSON value.
    context : str
        Human-readable field path used in error messages.
    allow_empty : bool, optional
        Whether an empty string is accepted for plain-string fields.

    Returns
    -------
    LocalizedText or str
        The validated localized value.

    Raises
    ------
    LocalizationError
        If the value is neither a valid string nor a complete localized object.
    """
    if isinstance(value, LocalizedText):
        return value
    if isinstance(value, str):
        if not allow_empty and not value.strip():
            raise LocalizationError(f"{context} must be a non-empty string.")
        return value
    if not isinstance(value, Mapping):
        raise LocalizationError(f"{context} must be a string or localized object.")

    translations: dict[str, str] = {}
    for locale in SUPPORTED_LOCALES:
        if locale not in value:
            raise LocalizationError(f"{context} is missing translation for locale {locale!r}.")
        translation = value[locale]
        if not isinstance(translation, str) or (not allow_empty and not translation.strip()):
            raise LocalizationError(f"{context}.{locale} must be a non-empty string.")
        translations[locale] = translation
    return LocalizedText(translations)


def resolve_text(value: LocalizedText | str, locale: str) -> str:
    """Resolve a localized value to plain text for a locale.

    Parameters
    ----------
    value : LocalizedText or str
        Localized value or plain string.
    locale : str
        Requested locale code.

    Returns
    -------
    str
        The resolved text.
    """
    if isinstance(value, LocalizedText):
        return value.for_locale(locale)
    return value


def detect_locale(env: Mapping[str, str] | None = None) -> str:
    """Choose the active locale from the environment or system settings.

    ``KKTALE_LOCALE`` takes precedence when set to a supported locale. Otherwise
    ``LC_ALL``, ``LC_MESSAGES``, and ``LANG`` are inspected for a supported
    language prefix, with English as the fallback.

    Parameters
    ----------
    env : Mapping[str, str] or None, optional
        Environment mapping to inspect. Defaults to :data:`os.environ`.

    Returns
    -------
    str
        A supported locale code.
    """
    source = os.environ if env is None else env
    override = source.get("KKTALE_LOCALE", "").strip().lower()
    if override:
        return override if override in SUPPORTED_LOCALES else DEFAULT_LOCALE

    for key in ("LC_ALL", "LC_MESSAGES", "LANG"):
        value = source.get(key, "").strip().lower()
        if value:
            prefix = value.split("_", 1)[0].split(".", 1)[0]
            if prefix in SUPPORTED_LOCALES:
                return prefix
            break
    return DEFAULT_LOCALE


def ui_text(key: str, locale: str, **values: object) -> str:
    """Return a localized interface string from the UI catalog.

    Parameters
    ----------
    key : str
        Catalog key.
    locale : str
        Requested locale code.
    **values : object
        Optional format values substituted into the string.

    Returns
    -------
    str
        The formatted interface string.

    Raises
    ------
    KeyError
        If the key is not present in the catalog.
    """
    translations = UI_STRINGS[key]
    template = translations.get(locale, translations[DEFAULT_LOCALE])
    return template.format(**values) if values else template
