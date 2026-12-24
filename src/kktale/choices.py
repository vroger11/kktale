"""Choice filtering and branching state, independent of rendering."""

from collections.abc import Sequence, Set
from dataclasses import dataclass

from kktale.localization import DEFAULT_LOCALE, LocalizedText, resolve_text

__all__ = ["Choice", "ChoiceError", "ChoiceManager"]


@dataclass(frozen=True, slots=True)
class Choice:
    """Represent a selectable branch in the story.

    Attributes
    ----------
    text : LocalizedText or str
        Label shown to the player.
    next_scene : str
        Identifier of the scene entered after selecting this choice.
    set_flags : tuple[str, ...], optional
        Flags added to the game state when this choice is selected.
    requires : tuple[str, ...], optional
        Flags that must already be set for this choice to be offered.
    """

    text: LocalizedText | str
    next_scene: str
    set_flags: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate the choice label and destination.

        Raises
        ------
        ValueError
            If ``text`` or ``next_scene`` is empty or whitespace only.
        """
        if not resolve_text(self.text, DEFAULT_LOCALE).strip():
            raise ValueError("Choice text must not be empty.")
        if not self.next_scene.strip():
            raise ValueError("Choice next_scene must not be empty.")

    def text_for(self, locale: str) -> str:
        """Return the choice label for a locale.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized choice label.
        """
        return resolve_text(self.text, locale)

    def is_available(self, flags: Set[str]) -> bool:
        """Return whether the choice's requirements are satisfied.

        Parameters
        ----------
        flags : Set[str]
            Flags collected in the current playthrough.

        Returns
        -------
        bool
            ``True`` when every flag in ``requires`` is present in ``flags``.
        """
        return all(flag in flags for flag in self.requires)


class ChoiceError(ValueError):
    """Raised when a choice cannot be presented or selected."""


class ChoiceManager:
    """Manage the choices currently offered to the player.

    Choices are filtered against the current flags when presented and are
    cleared as soon as one is selected.
    """

    def __init__(self) -> None:
        """Initialize an empty choice manager."""
        self._all_choices: tuple[Choice, ...] = ()
        self._available: tuple[Choice, ...] = ()

    @property
    def available(self) -> tuple[Choice, ...]:
        """Return the currently selectable choices.

        Returns
        -------
        tuple[Choice, ...]
            Choices whose requirements are satisfied, in presentation order.
        """
        return self._available

    @property
    def is_active(self) -> bool:
        """Return whether at least one choice is selectable.

        Returns
        -------
        bool
            ``True`` if the player must make a choice.
        """
        return bool(self._available)

    def present(self, choices: Sequence[Choice], flags: Set[str] = frozenset()) -> None:
        """Filter choices by flags and make the available ones selectable.

        Parameters
        ----------
        choices : Sequence[Choice]
            Candidate choices from the current scene.
        flags : Set[str], optional
            Flags collected in the current playthrough.
        """
        self._all_choices = tuple(choices)
        self._available = tuple(
            choice for choice in self._all_choices if choice.is_available(flags)
        )

    def select(self, index: int) -> Choice:
        """Select an available choice by index and clear the manager.

        Parameters
        ----------
        index : int
            Zero-based index into :attr:`available`.

        Returns
        -------
        Choice
            The selected choice.

        Raises
        ------
        ChoiceError
            If no choices are active or ``index`` is out of range.
        """
        if not self._available:
            raise ChoiceError("No choices are currently available.")
        if not 0 <= index < len(self._available):
            raise ChoiceError(
                f"Choice index {index} is out of range for {len(self._available)} choices."
            )
        selected = self._available[index]
        self.clear()
        return selected

    def clear(self) -> None:
        """Remove all presented and selectable choices."""
        self._all_choices = ()
        self._available = ()
