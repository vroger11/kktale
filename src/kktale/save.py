"""JSON-backed save and load support for visual novel progress."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

__all__ = [
    "DEFAULT_SLOT",
    "SAVE_VERSION",
    "HistoryRecord",
    "SaveData",
    "SaveError",
    "SaveManager",
]

SAVE_VERSION = 1
DEFAULT_SLOT = 1
_SLOT_PREFIX = "slot_"
_SLOT_SUFFIX = ".json"


class SaveError(ValueError):
    """Raised when save data is invalid or cannot be read or written."""


def _parse_string_list(value: object, field_name: str) -> list[str]:
    """Validate and convert a decoded JSON value into a list of strings.

    Parameters
    ----------
    value : object
        Decoded JSON value to validate.
    field_name : str
        Field name used in error messages.

    Returns
    -------
    list[str]
        The validated string values.

    Raises
    ------
    SaveError
        If ``value`` is not a list containing only strings.
    """
    if not isinstance(value, list):
        raise SaveError(f"Save field {field_name!r} must be a list of strings.")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise SaveError(f"Save field {field_name!r}[{index}] must be a string.")
        result.append(item)
    return result


@dataclass(frozen=True, slots=True)
class HistoryRecord:
    """Represent one serializable transcript entry in a save snapshot.

    Attributes
    ----------
    kind : str
        Entry kind: ``"line"`` or ``"choice"``.
    text : str or dict[str, str]
        Plain or localized text of the entry.
    speaker : str or None, optional
        Speaker identifier for dialogue entries.
    scene_id : str or None, optional
        Identifier of the scene where the entry was shown.
    """

    kind: str
    text: str | dict[str, str]
    speaker: str | None = None
    scene_id: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Convert the entry into a JSON-compatible dictionary.

        Returns
        -------
        dict[str, object]
            Plain Python values suitable for :func:`json.dumps`.
        """
        return {
            "kind": self.kind,
            "text": self.text,
            "speaker": self.speaker,
            "scene_id": self.scene_id,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> "HistoryRecord":
        """Create a transcript entry from a decoded JSON mapping.

        Parameters
        ----------
        data : Mapping[str, object]
            Decoded entry mapping.

        Returns
        -------
        HistoryRecord
            The validated transcript entry.

        Raises
        ------
        SaveError
            If a field is missing or has an invalid type or value.
        """
        kind = data.get("kind")
        if not isinstance(kind, str) or kind not in {"line", "choice"}:
            raise SaveError("History field 'kind' must be 'line' or 'choice'.")
        text = data.get("text")
        if isinstance(text, dict):
            localized: dict[str, str] = {}
            for key, value in text.items():
                if not isinstance(key, str) or not isinstance(value, str) or not value.strip():
                    raise SaveError("History localized text must map locale codes to strings.")
                localized[key] = value
            if "en" not in localized or "fr" not in localized:
                raise SaveError("History localized text must contain 'en' and 'fr'.")
            parsed_text: str | dict[str, str] = localized
        elif isinstance(text, str) and text.strip():
            parsed_text = text
        else:
            raise SaveError("History field 'text' must be a non-empty string or localization.")
        speaker = data.get("speaker")
        if speaker is not None and not isinstance(speaker, str):
            raise SaveError("History field 'speaker' must be a string or null.")
        scene_id = data.get("scene_id")
        if scene_id is not None and not isinstance(scene_id, str):
            raise SaveError("History field 'scene_id' must be a string or null.")
        return cls(kind=kind, text=parsed_text, speaker=speaker, scene_id=scene_id)


def _parse_history_records(value: object) -> list[HistoryRecord]:
    """Validate and convert a list of history entries.

    Parameters
    ----------
    value : object
        Decoded JSON value to validate.

    Returns
    -------
    list[HistoryRecord]
        Validated transcript entries.

    Raises
    ------
    SaveError
        If the value is not a list of valid history objects.
    """
    if not isinstance(value, list):
        raise SaveError("Save field 'history' must be a list of history entries.")
    records: list[HistoryRecord] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise SaveError(f"Save field 'history'[{index}] must be an object.")
        typed_item: dict[str, object] = {}
        for key, entry_value in item.items():
            if not isinstance(key, str):
                raise SaveError(f"Save field 'history'[{index}] contains a non-string key.")
            typed_item[key] = entry_value
        records.append(HistoryRecord.from_dict(typed_item))
    return records


@dataclass(slots=True)
class SaveData:
    """Represent a serializable snapshot of a playthrough.

    Attributes
    ----------
    scene_id : str
        Identifier of the active scene.
    line_index : int, optional
        Dialogue line index within the active scene. May equal the number of
        lines when the scene's dialogue has been completed.
    flags : set[str], optional
        Story flags collected during the playthrough.
    visited_scenes : list[str], optional
        Scene identifiers visited so far, in first-visit order.
    play_time_seconds : float, optional
        Total active play time in seconds.
    history : list[HistoryRecord], optional
        Transcript of displayed lines and selected decisions.
    """

    scene_id: str
    line_index: int = 0
    flags: set[str] = field(default_factory=set)
    visited_scenes: list[str] = field(default_factory=list)
    play_time_seconds: float = 0.0
    history: list[HistoryRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        """Convert the snapshot into a JSON-compatible dictionary.

        Returns
        -------
        dict[str, object]
            Plain Python values suitable for :func:`json.dumps`.
        """
        payload: dict[str, object] = {
            "scene_id": self.scene_id,
            "line_index": self.line_index,
            "flags": sorted(self.flags),
            "visited_scenes": list(self.visited_scenes),
            "play_time_seconds": self.play_time_seconds,
        }
        if self.history:
            payload["history"] = [entry.to_dict() for entry in self.history]
        return payload

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> "SaveData":
        """Create a snapshot from a decoded JSON mapping.

        Parameters
        ----------
        data : Mapping[str, object]
            Mapping containing the fields produced by :meth:`to_dict`.

        Returns
        -------
        SaveData
            The validated snapshot.

        Raises
        ------
        SaveError
            If any field is missing or has an invalid type or value.
        """
        scene_id = data.get("scene_id")
        if not isinstance(scene_id, str) or not scene_id.strip():
            raise SaveError("Save field 'scene_id' must be a non-empty string.")

        line_index = data.get("line_index", 0)
        if isinstance(line_index, bool) or not isinstance(line_index, int) or line_index < 0:
            raise SaveError("Save field 'line_index' must be a non-negative integer.")

        flags = _parse_string_list(data.get("flags", []), "flags")
        visited_scenes = _parse_string_list(data.get("visited_scenes", []), "visited_scenes")

        play_time = data.get("play_time_seconds", 0.0)
        if isinstance(play_time, bool) or not isinstance(play_time, (int, float)) or play_time < 0:
            raise SaveError("Save field 'play_time_seconds' must be a non-negative number.")

        history = _parse_history_records(data["history"]) if "history" in data else []
        return cls(
            scene_id=scene_id,
            line_index=line_index,
            flags=set(flags),
            visited_scenes=visited_scenes,
            play_time_seconds=float(play_time),
            history=history,
        )


class SaveManager:
    """Read and write save snapshots as JSON files.

    Parameters
    ----------
    save_dir : Path or str, optional
        Directory holding the slot files. Defaults to ``Path("saves")``.
    """

    def __init__(self, save_dir: Path | str = Path("saves")) -> None:
        """Initialize the manager for a save directory."""
        self._save_dir = Path(save_dir)

    @property
    def save_dir(self) -> Path:
        """Return the directory containing save files.

        Returns
        -------
        Path
            The configured save directory.
        """
        return self._save_dir

    def path_for(self, slot: int) -> Path:
        """Return the JSON file path for a save slot.

        Parameters
        ----------
        slot : int
            One-based slot number.

        Returns
        -------
        Path
            Path to ``slot_<n>.json`` inside :attr:`save_dir`.

        Raises
        ------
        SaveError
            If ``slot`` is not a positive integer.
        """
        if isinstance(slot, bool) or not isinstance(slot, int) or slot < 1:
            raise SaveError("Save slot must be a positive integer.")
        return self._save_dir / f"{_SLOT_PREFIX}{slot}{_SLOT_SUFFIX}"

    def exists(self, slot: int) -> bool:
        """Return whether a save file exists for a slot.

        Parameters
        ----------
        slot : int
            One-based slot number.

        Returns
        -------
        bool
            ``True`` if the slot file exists.
        """
        return self.path_for(slot).is_file()

    def save(self, slot: int, data: SaveData) -> Path:
        """Write a snapshot to a slot as indented JSON.

        The file is written to a temporary sibling first and then moved into
        place so an interrupted write does not corrupt an existing save.

        Parameters
        ----------
        slot : int
            One-based slot number.
        data : SaveData
            Snapshot to persist.

        Returns
        -------
        Path
            Path of the written save file.

        Raises
        ------
        SaveError
            If the slot is invalid or the file cannot be written.
        """
        path = self.path_for(slot)
        payload: dict[str, object] = {
            "version": SAVE_VERSION,
            "data": data.to_dict(),
        }
        temp_path = path.with_name(f"{path.name}.tmp")
        try:
            self._save_dir.mkdir(parents=True, exist_ok=True)
            temp_path.write_text(
                json.dumps(payload, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            temp_path.replace(path)
        except OSError as exc:
            raise SaveError(f"Could not write save slot {slot}: {exc}") from exc
        return path

    def load(self, slot: int) -> SaveData | None:
        """Load a snapshot from a slot.

        Parameters
        ----------
        slot : int
            One-based slot number.

        Returns
        -------
        SaveData or None
            The saved snapshot, or ``None`` when the slot file does not exist.

        Raises
        ------
        SaveError
            If the slot is invalid, the file cannot be read, the JSON is
            malformed, the version is unsupported, or the schema is invalid.
        """
        path = self.path_for(slot)
        if not path.is_file():
            return None
        try:
            raw_text = path.read_text(encoding="utf-8")
            payload = json.loads(raw_text)
        except OSError as exc:
            raise SaveError(f"Could not read save slot {slot}: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise SaveError(f"Save slot {slot} contains invalid JSON: {exc}") from exc

        if not isinstance(payload, dict):
            raise SaveError(f"Save slot {slot} must contain a JSON object.")
        version = payload.get("version")
        if version != SAVE_VERSION:
            raise SaveError(f"Save slot {slot} has unsupported version {version!r}.")
        raw_data = payload.get("data")
        if not isinstance(raw_data, dict):
            raise SaveError(f"Save slot {slot} is missing a 'data' object.")
        typed_data: dict[str, object] = {}
        for key, value in raw_data.items():
            if not isinstance(key, str):
                raise SaveError(f"Save slot {slot} contains a non-string key.")
            typed_data[key] = value
        return SaveData.from_dict(typed_data)

    def delete(self, slot: int) -> bool:
        """Delete a save slot if it exists.

        Parameters
        ----------
        slot : int
            One-based slot number.

        Returns
        -------
        bool
            ``True`` if a file was removed, ``False`` if it did not exist.

        Raises
        ------
        SaveError
            If the slot is invalid or the file cannot be removed.
        """
        path = self.path_for(slot)
        if not path.exists():
            return False
        try:
            path.unlink()
        except OSError as exc:
            raise SaveError(f"Could not delete save slot {slot}: {exc}") from exc
        return True

    def list_slots(self) -> list[int]:
        """List slot numbers that currently have save files.

        Returns
        -------
        list[int]
            Sorted one-based slot numbers. Files not matching the slot naming
            pattern are ignored. Returns an empty list if the directory does
            not exist.
        """
        if not self._save_dir.is_dir():
            return []
        slots: list[int] = []
        for path in self._save_dir.glob(f"{_SLOT_PREFIX}*{_SLOT_SUFFIX}"):
            stem = path.stem
            number_text = stem.removeprefix(_SLOT_PREFIX)
            if number_text.isdigit() and int(number_text) >= 1:
                slots.append(int(number_text))
        return sorted(set(slots))
