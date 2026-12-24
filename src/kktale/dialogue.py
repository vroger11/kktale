"""Dialogue state and typewriter text logic, independent of rendering."""

from collections.abc import Sequence, Set
from dataclasses import dataclass

from kktale.localization import DEFAULT_LOCALE, LocalizedText, resolve_text

__all__ = ["DialogueBox", "DialogueLine"]


@dataclass(frozen=True, slots=True)
class DialogueLine:
    """Represent one line of dialogue or narration.

    Attributes
    ----------
    text : LocalizedText or str
        Text shown to the player.
    speaker : str or None, optional
        Character identifier, or ``None`` for narration.
    expression : str or None, optional
        Expression override for the speaking character while this line is shown.
    requires : tuple[str, ...], optional
        Flags that must all be set for the line to be displayed.
    forbids : tuple[str, ...], optional
        Flags that must all be unset for the line to be displayed.
    """

    text: LocalizedText | str
    speaker: str | None = None
    expression: str | None = None
    requires: tuple[str, ...] = ()
    forbids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate the line contents.

        Raises
        ------
        ValueError
            If the dialogue text is empty or whitespace only.
        """
        if not resolve_text(self.text, DEFAULT_LOCALE).strip():
            raise ValueError("Dialogue text must not be empty.")

    def text_for(self, locale: str) -> str:
        """Return the line text for a locale.

        Parameters
        ----------
        locale : str
            Requested locale code.

        Returns
        -------
        str
            Localized line text.
        """
        return resolve_text(self.text, locale)

    def is_visible(self, flags: Set[str]) -> bool:
        """Return whether the line should be displayed for collected flags.

        Parameters
        ----------
        flags : Set[str]
            Story flags collected in the current playthrough.

        Returns
        -------
        bool
            ``True`` when all required flags are set and no forbidden flag is.
        """
        return all(flag in flags for flag in self.requires) and all(
            flag not in flags for flag in self.forbids
        )


class DialogueBox:
    """Track dialogue lines and reveal text one character at a time.

    The class is deliberately free of any rendering dependency so that the
    typewriter effect can be tested and reused with any front end.

    Parameters
    ----------
    lines : Sequence[DialogueLine], optional
        Lines to display, in order.
    characters_per_second : float, optional
        Typewriter speed. Must be greater than zero.
    locale : str, optional
        Locale used when resolving localized line text.

    Raises
    ------
    ValueError
        If ``characters_per_second`` is not positive.
    """

    def __init__(
        self,
        lines: Sequence[DialogueLine] = (),
        characters_per_second: float = 45.0,
        *,
        locale: str = DEFAULT_LOCALE,
    ) -> None:
        """Initialize the dialogue box at the first line."""
        if characters_per_second <= 0:
            raise ValueError("characters_per_second must be greater than zero.")
        self._lines: tuple[DialogueLine, ...] = tuple(lines)
        self._characters_per_second = characters_per_second
        self._locale = locale
        self._line_index = 0
        self._visible_characters = 0.0

    @property
    def locale(self) -> str:
        """Return the locale used to resolve line text.

        Returns
        -------
        str
            Active locale code.
        """
        return self._locale

    def set_locale(self, locale: str) -> None:
        """Change the locale used to resolve line text.

        Parameters
        ----------
        locale : str
            New locale code.
        """
        line = self.current_line
        was_complete = self.is_line_complete
        self._locale = locale
        if line is not None:
            if was_complete:
                self._visible_characters = float(len(line.text_for(locale)))
            else:
                self._visible_characters = min(
                    self._visible_characters,
                    float(len(line.text_for(locale))),
                )

    @property
    def lines(self) -> tuple[DialogueLine, ...]:
        """Return all lines managed by this dialogue box.

        Returns
        -------
        tuple[DialogueLine, ...]
            The immutable sequence of dialogue lines.
        """
        return self._lines

    @property
    def characters_per_second(self) -> float:
        """Return the configured typewriter speed.

        Returns
        -------
        float
            Characters revealed per second.
        """
        return self._characters_per_second

    @property
    def line_index(self) -> int:
        """Return the index of the current line.

        Returns
        -------
        int
            Zero-based line index, or ``len(lines)`` once the box is finished.
        """
        return self._line_index

    @property
    def current_line(self) -> DialogueLine | None:
        """Return the line currently being displayed.

        Returns
        -------
        DialogueLine or None
            The current line, or ``None`` when all lines have been consumed.
        """
        if self._line_index >= len(self._lines):
            return None
        return self._lines[self._line_index]

    @property
    def is_finished(self) -> bool:
        """Return whether every line has been consumed.

        Returns
        -------
        bool
            ``True`` when there is no current line left to show.
        """
        return self._line_index >= len(self._lines)

    @property
    def is_line_complete(self) -> bool:
        """Return whether the current line is fully revealed.

        Returns
        -------
        bool
            ``True`` if the current line is fully visible, or if there is no
            current line.
        """
        line = self.current_line
        if line is None:
            return True
        return self._visible_characters >= len(line.text_for(self._locale))

    @property
    def visible_text(self) -> str:
        """Return the portion of the current line revealed so far.

        Returns
        -------
        str
            The visible prefix of the current line, or an empty string.
        """
        line = self.current_line
        if line is None:
            return ""
        visible_count = int(self._visible_characters)
        return line.text_for(self._locale)[:visible_count]

    def update(self, delta_time: float) -> None:
        """Advance the typewriter effect by a time step.

        Parameters
        ----------
        delta_time : float
            Elapsed time in seconds. Non-positive values are ignored.
        """
        line = self.current_line
        if line is None or delta_time <= 0:
            return
        revealed = self._visible_characters + delta_time * self._characters_per_second
        self._visible_characters = min(float(len(line.text_for(self._locale))), revealed)

    def advance(self) -> bool:
        """Complete the current line or move to the next line.

        If the current line is still being revealed, this reveals it in full.
        Otherwise it advances to the next line. Advancing past the final line
        marks the box as finished.

        Returns
        -------
        bool
            ``True`` if there is a current line after the call, ``False`` if
            the dialogue box has been exhausted.
        """
        line = self.current_line
        if line is None:
            return False
        if not self.is_line_complete:
            self._visible_characters = float(len(line.text_for(self._locale)))
            return True
        self._line_index += 1
        self._visible_characters = 0.0
        return self._line_index < len(self._lines)

    def load(
        self,
        lines: Sequence[DialogueLine],
        *,
        start_index: int = 0,
        complete_current: bool = False,
    ) -> None:
        """Replace the dialogue lines and reset or restore the cursor.

        Parameters
        ----------
        lines : Sequence[DialogueLine]
            New lines to display.
        start_index : int, optional
            Line index to start at. May equal ``len(lines)`` to start finished.
        complete_current : bool, optional
            If ``True``, reveal the line at ``start_index`` in full immediately.

        Raises
        ------
        ValueError
            If ``start_index`` is outside ``0..len(lines)``.
        """
        new_lines = tuple(lines)
        if not 0 <= start_index <= len(new_lines):
            raise ValueError(
                f"start_index {start_index} is out of range for {len(new_lines)} dialogue lines."
            )
        self._lines = new_lines
        self._line_index = start_index
        if start_index < len(new_lines) and complete_current:
            self._visible_characters = float(len(new_lines[start_index].text_for(self._locale)))
        else:
            self._visible_characters = 0.0

    def reset(self) -> None:
        """Restart the current lines from the first line."""
        self.load(self._lines, start_index=0, complete_current=False)
