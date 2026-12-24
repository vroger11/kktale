"""Story loading, game state, and scene transitions, independent of rendering."""

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from kktale.choices import Choice, ChoiceManager
from kktale.dialogue import DialogueBox, DialogueLine
from kktale.localization import (
    DEFAULT_LOCALE,
    LocalizationError,
    LocalizedText,
    parse_localized,
    resolve_text,
)
from kktale.save import HistoryRecord, SaveData

__all__ = [
    "DEFAULT_DIALOGUE_SPEED",
    "CharacterPlacement",
    "CharacterProfile",
    "GameState",
    "GameStateError",
    "HistoryEntry",
    "Scene",
    "SceneManager",
    "Story",
    "StoryError",
    "default_story_path",
    "load_story",
]

DEFAULT_DIALOGUE_SPEED = 42.0
DEFAULT_CHARACTER_COLOR = (230, 232, 242)
DEFAULT_SCENE_TINT = (22, 34, 62)
VALID_POSITIONS = frozenset({"left", "center", "right"})


class StoryError(ValueError):
    """Raised when story data is missing, malformed, or inconsistent."""


class GameStateError(RuntimeError):
    """Raised when a scene operation is invalid for the current game state."""


@dataclass(frozen=True, slots=True)
class CharacterProfile:
    """Describe a story character and its presentation metadata.

    Attributes
    ----------
    id : str
        Identifier used in story data and dialogue lines.
    name : LocalizedText or str
        Localized display name shown in the dialogue box.
    color : tuple[int, int, int], optional
        RGB accent color associated with the character.
    sprites : Mapping[str, str], optional
        Map of expression names to image filenames under ``assets/sprites``.
    """

    id: str
    name: LocalizedText | str
    color: tuple[int, int, int] = DEFAULT_CHARACTER_COLOR
    sprites: Mapping[str, str] = field(default_factory=dict)

    def display_name(self, locale: str) -> str:
        """Return the localized character name.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized display name.
        """
        return resolve_text(self.name, locale)

    def sprite_for(self, expression: str | None) -> str | None:
        """Return the sprite filename for an expression.

        Falls back to the ``"neutral"`` expression when the requested
        expression has no dedicated sprite.

        Parameters
        ----------
        expression : str or None
            Requested expression name.

        Returns
        -------
        str or None
            Matching sprite filename, or ``None`` if no sprite is configured.
        """
        if expression is not None and expression in self.sprites:
            return self.sprites[expression]
        return self.sprites.get("neutral")


@dataclass(frozen=True, slots=True)
class CharacterPlacement:
    """Describe where and how a character appears in a scene.

    Attributes
    ----------
    character : str
        Identifier of the character to display.
    position : str, optional
        Stage position: ``"left"``, ``"center"``, or ``"right"``.
    expression : str, optional
        Default expression used while this character is on stage.

    Raises
    ------
    ValueError
        If ``position`` is not one of the supported stage positions.
    """

    character: str
    position: str = "center"
    expression: str = "neutral"

    def __post_init__(self) -> None:
        """Validate the placement position.

        Raises
        ------
        ValueError
            If the position is not supported.
        """
        if self.position not in VALID_POSITIONS:
            allowed = ", ".join(sorted(VALID_POSITIONS))
            raise ValueError(f"Character position must be one of: {allowed}.")


@dataclass(frozen=True, slots=True)
class Scene:
    """Represent one scene in the story.

    Attributes
    ----------
    id : str
        Unique scene identifier.
    lines : tuple[DialogueLine, ...], optional
        Dialogue and narration shown before choices or a transition.
    choices : tuple[Choice, ...], optional
        Branching choices offered after the lines are completed.
    characters : tuple[CharacterPlacement, ...], optional
        Characters staged when the scene begins.
    background : str or None, optional
        Background filename under ``assets/backgrounds``.
    music : str or None, optional
        Music filename under ``assets/audio``.
    tint : tuple[int, int, int], optional
        Fallback RGB color used when no background image is available.
    next_scene : str or None, optional
        Scene entered automatically after the lines when no choice is active.
    ending : bool, optional
        Whether completing this scene ends the story.
    ending_title : LocalizedText or str, optional
        Localized title shown on the ending screen.

    Raises
    ------
    ValueError
        If an ending scene also defines choices or a next scene.
    """

    id: str
    lines: tuple[DialogueLine, ...] = ()
    choices: tuple[Choice, ...] = ()
    characters: tuple[CharacterPlacement, ...] = ()
    background: str | None = None
    music: str | None = None
    tint: tuple[int, int, int] = DEFAULT_SCENE_TINT
    next_scene: str | None = None
    ending: bool = False
    ending_title: LocalizedText | str = "The End"

    def __post_init__(self) -> None:
        """Validate scene-level branching constraints.

        Raises
        ------
        ValueError
            If an ending scene also defines choices or a next scene.
        """
        if self.ending and (self.choices or self.next_scene is not None):
            raise ValueError(f"Ending scene {self.id!r} cannot have choices or a next_scene.")

    def ending_title_for(self, locale: str) -> str:
        """Return the localized ending title.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized ending title.
        """
        return resolve_text(self.ending_title, locale)

    def visible_lines(self, flags: set[str]) -> tuple[DialogueLine, ...]:
        """Return the dialogue lines whose flag conditions match.

        Parameters
        ----------
        flags : set[str]
            Story flags collected in the current playthrough.

        Returns
        -------
        tuple[DialogueLine, ...]
            Filtered dialogue lines in display order.
        """
        return tuple(line for line in self.lines if line.is_visible(flags))


def _as_mapping(value: object, context: str) -> Mapping[str, object]:
    """Validate a decoded JSON value as a string-keyed mapping.

    Parameters
    ----------
    value : object
        Value to validate.
    context : str
        Human-readable location used in error messages.

    Returns
    -------
    Mapping[str, object]
        A shallow copy with validated string keys.

    Raises
    ------
    StoryError
        If the value is not an object or contains non-string keys.
    """
    if not isinstance(value, dict):
        raise StoryError(f"{context} must be a JSON object.")
    result: dict[str, object] = {}
    for key, item in value.items():
        if not isinstance(key, str):
            raise StoryError(f"{context} keys must be strings.")
        result[key] = item
    return result


def _as_str(value: object, field_name: str) -> str:
    """Validate a required non-empty string field.

    Parameters
    ----------
    value : object
        Value to validate.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    str
        The validated string.

    Raises
    ------
    StoryError
        If the value is not a non-empty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise StoryError(f"{field_name} must be a non-empty string.")
    return value


def _as_optional_str(value: object, field_name: str) -> str | None:
    """Validate an optional non-empty string field.

    Parameters
    ----------
    value : object
        Value to validate. ``None`` is accepted.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    str or None
        The validated string, or ``None``.

    Raises
    ------
    StoryError
        If the value is neither ``None`` nor a non-empty string.
    """
    if value is None:
        return None
    return _as_str(value, field_name)


def _as_str_list(value: object, field_name: str) -> tuple[str, ...]:
    """Validate a list of non-empty strings.

    Parameters
    ----------
    value : object
        Value to validate.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    tuple[str, ...]
        The validated strings.

    Raises
    ------
    StoryError
        If the value is not a list of non-empty strings.
    """
    if not isinstance(value, list):
        raise StoryError(f"{field_name} must be a list of strings.")
    result: list[str] = []
    for index, item in enumerate(value):
        result.append(_as_str(item, f"{field_name}[{index}]"))
    return tuple(result)


def _as_bool(value: object, field_name: str) -> bool:
    """Validate a boolean field.

    Parameters
    ----------
    value : object
        Value to validate.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    bool
        The validated boolean.

    Raises
    ------
    StoryError
        If the value is not a boolean.
    """
    if not isinstance(value, bool):
        raise StoryError(f"{field_name} must be a boolean.")
    return value


def _as_localized(
    value: object,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> LocalizedText | str:
    """Validate a localized story field and convert errors to StoryError.

    Parameters
    ----------
    value : object
        Raw decoded JSON value.
    field_name : str
        Field path used in error messages.
    allow_empty : bool, optional
        Whether an empty string is accepted.

    Returns
    -------
    LocalizedText or str
        The validated localized value.

    Raises
    ------
    StoryError
        If the localized value is malformed or incomplete.
    """
    try:
        return parse_localized(value, field_name, allow_empty=allow_empty)
    except LocalizationError as exc:
        raise StoryError(str(exc)) from exc


def _as_color(value: object, field_name: str) -> tuple[int, int, int]:
    """Validate an RGB color represented as three integers from 0 to 255.

    Parameters
    ----------
    value : object
        Value to validate.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    tuple[int, int, int]
        The validated ``(red, green, blue)`` tuple.

    Raises
    ------
    StoryError
        If the value is not a list of three valid color channels.
    """
    if not isinstance(value, list) or len(value) != 3:
        raise StoryError(f"{field_name} must be a list of three RGB channel values.")
    channels: list[int] = []
    for index, item in enumerate(value):
        if isinstance(item, bool) or not isinstance(item, int) or not 0 <= item <= 255:
            raise StoryError(f"{field_name}[{index}] must be an integer from 0 to 255.")
        channels.append(item)
    return (channels[0], channels[1], channels[2])


def _parse_character(character_id: str, raw: object) -> CharacterProfile:
    """Parse a character profile from decoded JSON data.

    Parameters
    ----------
    character_id : str
        Identifier of the character.
    raw : object
        Decoded JSON value for the character.

    Returns
    -------
    CharacterProfile
        The parsed character profile.

    Raises
    ------
    StoryError
        If the character data is malformed.
    """
    context = f"characters.{character_id}"
    data = _as_mapping(raw, context)
    name = _as_localized(data.get("name"), f"{context}.name")
    color = (
        _as_color(data["color"], f"{context}.color") if "color" in data else DEFAULT_CHARACTER_COLOR
    )
    sprites_raw = _as_mapping(data.get("sprites", {}), f"{context}.sprites")
    sprites: dict[str, str] = {}
    for expression, filename in sprites_raw.items():
        sprites[expression] = _as_str(filename, f"{context}.sprites.{expression}")
    return CharacterProfile(id=character_id, name=name, color=color, sprites=sprites)


def _parse_line(raw: object, context: str) -> DialogueLine:
    """Parse a dialogue line from decoded JSON data.

    Parameters
    ----------
    raw : object
        Decoded JSON value for the line.
    context : str
        Human-readable location used in error messages.

    Returns
    -------
    DialogueLine
        The parsed dialogue line.

    Raises
    ------
    StoryError
        If the line data is malformed.
    """
    data = _as_mapping(raw, context)
    text = _as_localized(data.get("text"), f"{context}.text")
    speaker = _as_optional_str(data["speaker"], f"{context}.speaker") if "speaker" in data else None
    expression = (
        _as_optional_str(data["expression"], f"{context}.expression")
        if "expression" in data
        else None
    )
    requires = _as_str_list(data.get("requires", []), f"{context}.requires")
    forbids = _as_str_list(data.get("forbids", []), f"{context}.forbids")
    return DialogueLine(
        text=text,
        speaker=speaker,
        expression=expression,
        requires=requires,
        forbids=forbids,
    )


def _parse_choice(raw: object, context: str) -> Choice:
    """Parse a branching choice from decoded JSON data.

    Parameters
    ----------
    raw : object
        Decoded JSON value for the choice.
    context : str
        Human-readable location used in error messages.

    Returns
    -------
    Choice
        The parsed choice.

    Raises
    ------
    StoryError
        If the choice data is malformed.
    """
    data = _as_mapping(raw, context)
    text = _as_localized(data.get("text"), f"{context}.text")
    next_scene = _as_str(data.get("next_scene"), f"{context}.next_scene")
    set_flags = _as_str_list(data.get("set_flags", []), f"{context}.set_flags")
    requires = _as_str_list(data.get("requires", []), f"{context}.requires")
    return Choice(text=text, next_scene=next_scene, set_flags=set_flags, requires=requires)


def _parse_placement(
    raw: object,
    context: str,
    characters: Mapping[str, CharacterProfile],
) -> CharacterPlacement:
    """Parse a character placement from decoded JSON data.

    Parameters
    ----------
    raw : object
        Decoded JSON value for the placement.
    context : str
        Human-readable location used in error messages.
    characters : Mapping[str, CharacterProfile]
        Known characters, used to validate the character reference.

    Returns
    -------
    CharacterPlacement
        The parsed placement.

    Raises
    ------
    StoryError
        If the placement data is malformed or references an unknown character.
    """
    data = _as_mapping(raw, context)
    character = _as_str(data.get("character"), f"{context}.character")
    if character not in characters:
        raise StoryError(f"{context}.character references unknown character {character!r}.")
    position = data.get("position", "center")
    if not isinstance(position, str) or position not in VALID_POSITIONS:
        allowed = ", ".join(sorted(VALID_POSITIONS))
        raise StoryError(f"{context}.position must be one of: {allowed}.")
    expression = data.get("expression", "neutral")
    if not isinstance(expression, str) or not expression.strip():
        raise StoryError(f"{context}.expression must be a non-empty string.")
    return CharacterPlacement(character=character, position=position, expression=expression)


def _parse_scene(
    scene_id: str,
    raw: object,
    characters: Mapping[str, CharacterProfile],
) -> Scene:
    """Parse a scene from decoded JSON data.

    Parameters
    ----------
    scene_id : str
        Identifier of the scene.
    raw : object
        Decoded JSON value for the scene.
    characters : Mapping[str, CharacterProfile]
        Known characters, used to validate speakers and placements.

    Returns
    -------
    Scene
        The parsed scene.

    Raises
    ------
    StoryError
        If the scene data is malformed or references unknown characters.
    """
    context = f"scenes.{scene_id}"
    data = _as_mapping(raw, context)

    background = (
        _as_optional_str(data["background"], f"{context}.background")
        if "background" in data
        else None
    )
    music = _as_optional_str(data["music"], f"{context}.music") if "music" in data else None
    tint = _as_color(data["tint"], f"{context}.tint") if "tint" in data else DEFAULT_SCENE_TINT

    placements_raw = data.get("characters", [])
    if not isinstance(placements_raw, list):
        raise StoryError(f"{context}.characters must be a list.")
    placements = tuple(
        _parse_placement(item, f"{context}.characters[{index}]", characters)
        for index, item in enumerate(placements_raw)
    )

    lines_raw = data.get("lines", [])
    if not isinstance(lines_raw, list):
        raise StoryError(f"{context}.lines must be a list.")
    lines: list[DialogueLine] = []
    for index, item in enumerate(lines_raw):
        line = _parse_line(item, f"{context}.lines[{index}]")
        if line.speaker is not None and line.speaker not in characters:
            raise StoryError(
                f"{context}.lines[{index}].speaker references unknown character {line.speaker!r}."
            )
        lines.append(line)

    choices_raw = data.get("choices", [])
    if not isinstance(choices_raw, list):
        raise StoryError(f"{context}.choices must be a list.")
    choices = tuple(
        _parse_choice(item, f"{context}.choices[{index}]") for index, item in enumerate(choices_raw)
    )

    next_scene = (
        _as_optional_str(data["next_scene"], f"{context}.next_scene")
        if "next_scene" in data
        else None
    )
    ending = _as_bool(data.get("ending", False), f"{context}.ending")
    ending_title = (
        _as_localized(data["ending_title"], f"{context}.ending_title")
        if "ending_title" in data
        else "The End"
    )

    try:
        return Scene(
            id=scene_id,
            lines=tuple(lines),
            choices=choices,
            characters=placements,
            background=background,
            music=music,
            tint=tint,
            next_scene=next_scene,
            ending=ending,
            ending_title=ending_title,
        )
    except ValueError as exc:
        raise StoryError(f"{context}: {exc}") from exc


@dataclass(frozen=True, slots=True)
class Story:
    """Represent a complete, validated visual novel story.

    Attributes
    ----------
    title : LocalizedText or str
        Localized story title.
    start_scene : str
        Identifier of the first scene.
    characters : Mapping[str, CharacterProfile]
        Characters keyed by identifier.
    scenes : Mapping[str, Scene]
        Scenes keyed by identifier.
    subtitle : LocalizedText or str, optional
        Localized short tagline shown on the title screen.
    """

    title: LocalizedText | str
    start_scene: str
    characters: Mapping[str, CharacterProfile]
    scenes: Mapping[str, Scene]
    subtitle: LocalizedText | str = ""

    def title_for(self, locale: str) -> str:
        """Return the localized story title.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized story title.
        """
        return resolve_text(self.title, locale)

    def subtitle_for(self, locale: str) -> str:
        """Return the localized story subtitle.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized story subtitle.
        """
        return resolve_text(self.subtitle, locale)

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> "Story":
        """Build and validate a story from decoded JSON data.

        Parameters
        ----------
        raw : Mapping[str, object]
            Decoded story object.

        Returns
        -------
        Story
            The validated story.

        Raises
        ------
        StoryError
            If the story structure is malformed or contains broken references.
        """
        data = _as_mapping(raw, "Story")
        title = _as_localized(data.get("title"), "title")
        subtitle = _as_localized(data.get("subtitle", ""), "subtitle", allow_empty=True)
        start_scene = _as_str(data.get("start_scene"), "start_scene")

        characters_raw = _as_mapping(data.get("characters", {}), "characters")
        characters = {
            character_id: _parse_character(character_id, raw_character)
            for character_id, raw_character in characters_raw.items()
        }

        scenes_raw = _as_mapping(data.get("scenes"), "scenes")
        if not scenes_raw:
            raise StoryError("Story must define at least one scene.")
        scenes = {
            scene_id: _parse_scene(scene_id, raw_scene, characters)
            for scene_id, raw_scene in scenes_raw.items()
        }

        if start_scene not in scenes:
            raise StoryError(f"start_scene references unknown scene {start_scene!r}.")
        for scene in scenes.values():
            if scene.next_scene is not None and scene.next_scene not in scenes:
                raise StoryError(
                    f"Scene {scene.id!r} references unknown next_scene {scene.next_scene!r}."
                )
            for index, choice in enumerate(scene.choices):
                if choice.next_scene not in scenes:
                    raise StoryError(
                        f"Scene {scene.id!r} choice {index} references unknown scene "
                        f"{choice.next_scene!r}."
                    )

        return cls(
            title=title,
            start_scene=start_scene,
            characters=characters,
            scenes=scenes,
            subtitle=subtitle,
        )

    @classmethod
    def from_file(cls, path: Path | str) -> "Story":
        """Load and validate a story from a JSON file.

        Parameters
        ----------
        path : Path or str
            Path to the story JSON file.

        Returns
        -------
        Story
            The validated story.

        Raises
        ------
        StoryError
            If the file cannot be read, contains invalid JSON, or fails
            story validation.
        """
        story_path = Path(path)
        try:
            raw = json.loads(story_path.read_text(encoding="utf-8"))
        except OSError as exc:
            raise StoryError(f"Could not read story file {story_path}: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise StoryError(f"Story file {story_path} contains invalid JSON: {exc}") from exc
        return cls.from_dict(_as_mapping(raw, "Story"))

    def get_scene(self, scene_id: str) -> Scene:
        """Return a scene by identifier.

        Parameters
        ----------
        scene_id : str
            Identifier of the scene to retrieve.

        Returns
        -------
        Scene
            The matching scene.

        Raises
        ------
        StoryError
            If no scene has the given identifier.
        """
        scene = self.scenes.get(scene_id)
        if scene is None:
            raise StoryError(f"Unknown scene: {scene_id!r}.")
        return scene

    def get_character(self, character_id: str) -> CharacterProfile | None:
        """Return a character profile by identifier.

        Parameters
        ----------
        character_id : str
            Identifier of the character to retrieve.

        Returns
        -------
        CharacterProfile or None
            The matching profile, or ``None`` if the identifier is unknown.
        """
        return self.characters.get(character_id)


def default_story_path() -> Path:
    """Return the path to the bundled story JSON file.

    The ``KKTALE_STORY_PATH`` environment variable overrides the default path,
    which is ``scripts/story.json`` at the project root.

    Returns
    -------
    Path
        Path to the story data file.
    """
    override = os.environ.get("KKTALE_STORY_PATH")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / "scripts" / "story.json"


def load_story(path: Path | str | None = None) -> Story:
    """Load the story from a file or the default location.

    Parameters
    ----------
    path : Path or str or None, optional
        Explicit story path. When omitted, :func:`default_story_path` is used.

    Returns
    -------
    Story
        The validated story.

    Raises
    ------
    StoryError
        If the story cannot be loaded or fails validation.
    """
    return Story.from_file(default_story_path() if path is None else path)


@dataclass(frozen=True, slots=True)
class HistoryEntry:
    """Represent one entry in the playthrough transcript.

    Attributes
    ----------
    kind : str
        Entry kind: ``"line"`` for dialogue or narration, ``"choice"`` for a
        decision selected by the player.
    text : LocalizedText or str
        Localized text of the line or selected choice.
    speaker : str or None, optional
        Speaker identifier for dialogue entries.
    scene_id : str or None, optional
        Identifier of the scene where the entry was shown.
    """

    kind: str
    text: LocalizedText | str
    speaker: str | None = None
    scene_id: str | None = None

    def text_for(self, locale: str) -> str:
        """Return the localized entry text.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized text.
        """
        return resolve_text(self.text, locale)


@dataclass(slots=True)
class GameState:
    """Hold mutable progress for the current playthrough.

    Attributes
    ----------
    flags : set[str]
        Story flags collected from choices.
    visited_scenes : list[str]
        Scene identifiers visited so far, in first-visit order.
    play_time_seconds : float
        Total active play time in seconds.
    scene_id : str or None
        Identifier of the active scene, if a game is in progress.
    ending : bool
        Whether the story has reached an ending.
    ending_title : str or None
        Title of the reached ending, when available.
    history : list[HistoryEntry]
        Transcript of displayed lines and selected decisions.
    """

    flags: set[str] = field(default_factory=set)
    visited_scenes: list[str] = field(default_factory=list)
    play_time_seconds: float = 0.0
    scene_id: str | None = None
    ending: bool = False
    ending_title: str | None = None
    history: list[HistoryEntry] = field(default_factory=list)


class SceneManager:
    """Coordinate scenes, dialogue, choices, and game state.

    This class contains the complete gameplay loop state machine and does not
    import or depend on any rendering library.

    Parameters
    ----------
    story : Story
        Story definition to play.
    dialogue_speed : float, optional
        Typewriter speed in characters per second.
    locale : str, optional
        Locale used to resolve dialogue text.
    """

    def __init__(
        self,
        story: Story,
        dialogue_speed: float = DEFAULT_DIALOGUE_SPEED,
        *,
        locale: str = DEFAULT_LOCALE,
    ) -> None:
        """Initialize the manager before a game has started."""
        self._story = story
        self._state = GameState()
        self._dialogue = DialogueBox(characters_per_second=dialogue_speed, locale=locale)
        self._choices = ChoiceManager()
        self._current_scene: Scene | None = None

    @property
    def story(self) -> Story:
        """Return the story being played.

        Returns
        -------
        Story
            The story definition.
        """
        return self._story

    @property
    def state(self) -> GameState:
        """Return the mutable game state.

        Returns
        -------
        GameState
            Current flags, history, play time, and ending status.
        """
        return self._state

    @property
    def history(self) -> tuple[HistoryEntry, ...]:
        """Return the transcript of displayed lines and selected choices.

        Returns
        -------
        tuple[HistoryEntry, ...]
            Transcript entries in chronological order.
        """
        return tuple(self._state.history)

    @property
    def dialogue(self) -> DialogueBox:
        """Return the dialogue box for the active scene.

        Returns
        -------
        DialogueBox
            The dialogue state controller.
        """
        return self._dialogue

    @property
    def choices(self) -> ChoiceManager:
        """Return the choice manager for the active scene.

        Returns
        -------
        ChoiceManager
            The choice state controller.
        """
        return self._choices

    @property
    def current_scene(self) -> Scene | None:
        """Return the active scene.

        Returns
        -------
        Scene or None
            The active scene, or ``None`` before a game starts.
        """
        return self._current_scene

    @property
    def is_playing(self) -> bool:
        """Return whether a game is in progress and has not ended.

        Returns
        -------
        bool
            ``True`` while a scene is active and no ending has been reached.
        """
        return self._current_scene is not None and not self._state.ending

    @property
    def is_waiting_for_choice(self) -> bool:
        """Return whether the player must select a choice.

        Returns
        -------
        bool
            ``True`` when at least one choice is currently offered.
        """
        return self._choices.is_active

    @property
    def is_ending(self) -> bool:
        """Return whether the story has reached an ending.

        Returns
        -------
        bool
            ``True`` after the final scene has been completed.
        """
        return self._state.ending

    def start_new_game(self) -> Scene:
        """Reset progress and enter the story's start scene.

        Returns
        -------
        Scene
            The active scene after entering the start scene.
        """
        self._state.flags.clear()
        self._state.visited_scenes.clear()
        self._state.play_time_seconds = 0.0
        self._state.ending = False
        self._state.ending_title = None
        self._state.history.clear()
        self._current_scene = None
        self._choices.clear()
        return self._enter_scene(self._story.start_scene)

    def advance_dialogue(self) -> None:
        """Advance dialogue, or finish the scene when the last line is done.

        The first call on a partially revealed line completes that line. A
        further call moves to the next line, introduces choices, transitions
        to the next scene, or marks the ending.
        """
        if self._current_scene is None or self._state.ending or self._choices.is_active:
            return
        if self._dialogue.current_line is None:
            self._finish_current_scene()
            return
        previous_index = self._dialogue.line_index
        has_current_line = self._dialogue.advance()
        if not has_current_line:
            self._finish_current_scene()
            return
        if self._dialogue.line_index != previous_index:
            line = self._dialogue.current_line
            if line is not None:
                self._state.history.append(
                    HistoryEntry(
                        kind="line",
                        text=line.text,
                        speaker=line.speaker,
                        scene_id=self._state.scene_id,
                    )
                )

    def select_choice(self, index: int) -> Choice:
        """Select an available choice and enter its destination scene.

        Parameters
        ----------
        index : int
            Zero-based index into :attr:`ChoiceManager.available`.

        Returns
        -------
        Choice
            The selected choice.

        Raises
        ------
        ChoiceError
            If no choices are active or the index is out of range.
        """
        choice = self._choices.select(index)
        self._state.history.append(
            HistoryEntry(
                kind="choice",
                text=choice.text,
                scene_id=self._state.scene_id,
            )
        )
        self._state.flags.update(choice.set_flags)
        self._enter_scene(choice.next_scene)
        return choice

    def update(self, delta_time: float) -> None:
        """Advance play time and the dialogue typewriter effect.

        Parameters
        ----------
        delta_time : float
            Elapsed time in seconds. Non-positive values are ignored.
        """
        if self._current_scene is None or self._state.ending or delta_time <= 0:
            return
        self._state.play_time_seconds += delta_time
        self._dialogue.update(delta_time)

    def snapshot(self) -> SaveData:
        """Create a serializable snapshot of the current progress.

        Returns
        -------
        SaveData
            Snapshot of the active scene, dialogue position, flags, history,
            and play time.

        Raises
        ------
        GameStateError
            If no scene is active.
        """
        if self._current_scene is None:
            raise GameStateError("Cannot create a save before a game has started.")
        history_records = [
            HistoryRecord(
                kind=entry.kind,
                text=(
                    dict(entry.text.translations)
                    if isinstance(entry.text, LocalizedText)
                    else entry.text
                ),
                speaker=entry.speaker,
                scene_id=entry.scene_id,
            )
            for entry in self._state.history
        ]
        return SaveData(
            scene_id=self._current_scene.id,
            line_index=self._dialogue.line_index,
            flags=set(self._state.flags),
            visited_scenes=list(self._state.visited_scenes),
            play_time_seconds=self._state.play_time_seconds,
            history=history_records,
        )

    def restore(self, data: SaveData) -> Scene:
        """Restore progress from a save snapshot.

        The restored dialogue line is shown fully revealed. If the snapshot
        was taken after the scene's last line, the scene's choices, transition,
        or ending are applied immediately.

        Parameters
        ----------
        data : SaveData
            Snapshot to restore.

        Returns
        -------
        Scene
            The active scene after restoring.

        Raises
        ------
        StoryError
            If the snapshot references an unknown scene.
        GameStateError
            If the snapshot's line index is invalid for its scene.
        """
        scene = self._story.get_scene(data.scene_id)
        self._state.flags = set(data.flags)
        visible_lines = scene.visible_lines(self._state.flags)
        if not 0 <= data.line_index <= len(visible_lines):
            raise GameStateError(
                f"Line index {data.line_index} is out of range for scene {data.scene_id!r}."
            )
        self._state.visited_scenes = list(data.visited_scenes)
        if scene.id not in self._state.visited_scenes:
            self._state.visited_scenes.append(scene.id)
        self._state.play_time_seconds = data.play_time_seconds
        self._state.ending = False
        self._state.ending_title = None
        self._state.history = [
            HistoryEntry(
                kind=record.kind,
                text=(
                    LocalizedText(dict(record.text))
                    if isinstance(record.text, dict)
                    else record.text
                ),
                speaker=record.speaker,
                scene_id=record.scene_id,
            )
            for record in data.history
        ]
        self._current_scene = None
        self._choices.clear()
        return self._enter_scene(
            scene.id,
            start_index=data.line_index,
            complete_current=True,
            record_visit=False,
            record_history=not data.history,
        )

    def _enter_scene(
        self,
        scene_id: str,
        *,
        start_index: int = 0,
        complete_current: bool = False,
        record_visit: bool = True,
        record_history: bool = True,
    ) -> Scene:
        """Enter a scene and initialize its dialogue and presentation state.

        Parameters
        ----------
        scene_id : str
            Identifier of the scene to enter.
        start_index : int, optional
            Dialogue line index to start at.
        complete_current : bool, optional
            Whether to reveal the starting dialogue line immediately.
        record_visit : bool, optional
            Whether to add the scene to the visited history if not present.
        record_history : bool, optional
            Whether to append the starting line to the transcript.

        Returns
        -------
        Scene
            The active scene after applying any immediate transition.

        Raises
        ------
        GameStateError
            If ``start_index`` is outside the scene's dialogue range.
        """
        scene = self._story.get_scene(scene_id)
        visible_lines = scene.visible_lines(self._state.flags)
        if not 0 <= start_index <= len(visible_lines):
            raise GameStateError(
                f"Line index {start_index} is out of range for scene {scene_id!r}."
            )
        self._choices.clear()
        self._state.scene_id = scene.id
        self._state.ending = False
        self._state.ending_title = None
        if record_visit and scene.id not in self._state.visited_scenes:
            self._state.visited_scenes.append(scene.id)
        self._current_scene = scene
        self._dialogue.load(
            visible_lines,
            start_index=start_index,
            complete_current=complete_current,
        )
        if start_index < len(visible_lines) and record_history:
            line = visible_lines[start_index]
            self._state.history.append(
                HistoryEntry(
                    kind="line",
                    text=line.text,
                    speaker=line.speaker,
                    scene_id=scene.id,
                )
            )
        if start_index >= len(visible_lines):
            self._finish_current_scene()
        if self._current_scene is None:
            raise GameStateError("Scene transition did not leave an active scene.")
        return self._current_scene

    def _finish_current_scene(self) -> None:
        """Handle the end of the active scene's dialogue.

        Choices are presented when available. Otherwise the manager follows
        ``next_scene``, marks an ending, or finishes the story if no
        continuation exists.

        Raises
        ------
        GameStateError
            If no scene is active.
        """
        scene = self._current_scene
        if scene is None:
            raise GameStateError("No scene is currently active.")
        if scene.choices:
            self._choices.present(scene.choices, self._state.flags)
            if self._choices.is_active:
                return
        if scene.ending:
            self._state.ending = True
            self._state.ending_title = scene.ending_title_for(self._dialogue.locale)
            return
        if scene.next_scene is not None:
            self._enter_scene(scene.next_scene)
            return
        self._state.ending = True
        self._state.ending_title = scene.ending_title_for(self._dialogue.locale)
