"""Tests for JSON-backed save and load support."""

import json
from pathlib import Path

import pytest

from kktale.save import (
    DEFAULT_SLOT,
    SAVE_VERSION,
    HistoryRecord,
    SaveData,
    SaveError,
    SaveManager,
)


def _sample_data() -> SaveData:
    """Build a representative save snapshot for tests.

    Returns
    -------
    SaveData
        Snapshot with flags, visited scenes, and play time.
    """
    return SaveData(
        scene_id="harbor",
        line_index=2,
        flags={"met_mira", "has_ticket"},
        visited_scenes=["harbor", "market"],
        play_time_seconds=42.5,
    )


def test_save_and_load_round_trip(tmp_path: Path) -> None:
    """Persist a snapshot as JSON and load an equal snapshot back.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    data = _sample_data()

    path = manager.save(1, data)
    loaded = manager.load(1)

    assert path == tmp_path / "slot_1.json"
    assert loaded == data
    assert manager.exists(1) is True
    assert manager.list_slots() == [1]
    assert not (tmp_path / "slot_1.json.tmp").exists()


def test_saved_file_uses_versioned_json(tmp_path: Path) -> None:
    """Write a versioned, human-readable JSON envelope.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    path = manager.save(1, _sample_data())

    payload = json.loads(path.read_text(encoding="utf-8"))

    assert payload["version"] == SAVE_VERSION
    assert payload["data"] == {
        "scene_id": "harbor",
        "line_index": 2,
        "flags": ["has_ticket", "met_mira"],
        "visited_scenes": ["harbor", "market"],
        "play_time_seconds": 42.5,
    }
    assert path.read_text(encoding="utf-8").endswith("\n")


def test_default_slot_is_one() -> None:
    """Use slot one as the default quick-save slot."""
    assert DEFAULT_SLOT == 1


def test_load_missing_slot_returns_none(tmp_path: Path) -> None:
    """Return ``None`` when a slot has not been saved yet.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)

    assert manager.load(2) is None
    assert manager.exists(2) is False
    assert manager.list_slots() == []


def test_save_creates_missing_directory(tmp_path: Path) -> None:
    """Create the save directory on demand.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    nested = tmp_path / "nested" / "saves"
    manager = SaveManager(nested)

    manager.save(1, _sample_data())

    assert nested.is_dir()
    assert manager.load(1) == _sample_data()


def test_save_overwrites_existing_slot(tmp_path: Path) -> None:
    """Overwrite an existing slot with newer data.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    manager.save(1, _sample_data())
    replacement = SaveData(scene_id="crossing", line_index=0, play_time_seconds=3.0)

    manager.save(1, replacement)

    assert manager.load(1) == replacement


def test_delete_slot(tmp_path: Path) -> None:
    """Delete an existing slot and report whether removal happened.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    manager.save(1, _sample_data())

    assert manager.delete(1) is True
    assert manager.delete(1) is False
    assert manager.load(1) is None
    assert manager.exists(1) is False


def test_list_slots_ignores_unrelated_files(tmp_path: Path) -> None:
    """List only valid slot files in sorted order.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    manager.save(3, _sample_data())
    manager.save(1, _sample_data())
    (tmp_path / "notes.txt").write_text("not a save", encoding="utf-8")
    (tmp_path / "slot_0.json").write_text("{}", encoding="utf-8")
    (tmp_path / "slot_backup.json").write_text("{}", encoding="utf-8")

    assert manager.list_slots() == [1, 3]


def test_invalid_slots_are_rejected(tmp_path: Path) -> None:
    """Reject zero, negative, and boolean slot numbers.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)

    for slot in (0, -1, True):
        with pytest.raises(SaveError, match="positive integer"):
            manager.save(slot, _sample_data())
        with pytest.raises(SaveError, match="positive integer"):
            manager.load(slot)
        with pytest.raises(SaveError, match="positive integer"):
            manager.exists(slot)


def test_load_rejects_corrupt_json(tmp_path: Path) -> None:
    """Raise :class:`SaveError` when a slot contains invalid JSON.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    (tmp_path / "slot_1.json").write_text("{not json", encoding="utf-8")

    with pytest.raises(SaveError, match="invalid JSON"):
        manager.load(1)


def test_load_rejects_unsupported_version(tmp_path: Path) -> None:
    """Raise :class:`SaveError` for save files from unknown versions.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    payload = {"version": SAVE_VERSION + 1, "data": _sample_data().to_dict()}
    (tmp_path / "slot_1.json").write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(SaveError, match="unsupported version"):
        manager.load(1)


def test_load_rejects_invalid_envelopes(tmp_path: Path) -> None:
    """Reject save files that do not follow the save envelope schema.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    invalid_payloads: list[object] = [
        [],
        {"version": SAVE_VERSION},
        {"version": SAVE_VERSION, "data": []},
    ]

    for payload in invalid_payloads:
        (tmp_path / "slot_1.json").write_text(json.dumps(payload), encoding="utf-8")
        with pytest.raises(SaveError):
            manager.load(1)


def test_save_data_rejects_invalid_fields() -> None:
    """Validate field types and value constraints when decoding snapshots."""
    invalid_fields: list[dict[str, object]] = [
        {"line_index": 0},
        {"scene_id": "  ", "line_index": 0},
        {"scene_id": "harbor", "line_index": -1},
        {"scene_id": "harbor", "line_index": True},
        {"scene_id": "harbor", "line_index": 1.5},
        {"scene_id": "harbor", "flags": "met_mira"},
        {"scene_id": "harbor", "flags": ["ok", 3]},
        {"scene_id": "harbor", "visited_scenes": "harbor"},
        {"scene_id": "harbor", "play_time_seconds": -0.5},
        {"scene_id": "harbor", "play_time_seconds": "10"},
    ]

    for raw_data in invalid_fields:
        with pytest.raises(SaveError):
            SaveData.from_dict(raw_data)


def test_save_data_from_dict_applies_defaults() -> None:
    """Apply defaults for optional fields when decoding snapshots."""
    data = SaveData.from_dict({"scene_id": "harbor"})

    assert data == SaveData(scene_id="harbor")


def test_save_data_history_round_trip(tmp_path: Path) -> None:
    """Persist and validate transcript history in a save snapshot.

    Parameters
    ----------
    tmp_path : Path
        Pytest temporary directory fixture.
    """
    manager = SaveManager(tmp_path)
    data = SaveData(
        scene_id="tavern",
        line_index=1,
        history=[
            HistoryRecord(kind="line", text={"en": "Hello", "fr": "Bonjour"}, speaker="krikri"),
            HistoryRecord(kind="choice", text="Stay.", scene_id="tavern"),
        ],
    )

    manager.save(1, data)
    loaded = manager.load(1)

    assert loaded == data
    assert loaded is not None
    assert loaded.history[0].text == {"en": "Hello", "fr": "Bonjour"}


def test_save_data_rejects_invalid_history() -> None:
    """Reject malformed transcript history in decoded snapshots."""
    invalid_history: list[object] = [
        "not a list",
        [{"kind": "line", "text": ""}],
        [{"kind": "dance", "text": "Hello"}],
        [{"kind": "line", "text": {"en": "Only English"}}],
        [{"kind": "line", "text": "Hello", "speaker": 3}],
    ]

    for history in invalid_history:
        with pytest.raises(SaveError):
            SaveData.from_dict({"scene_id": "harbor", "history": history})
