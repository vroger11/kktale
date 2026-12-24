"""Pygame-ce user interface screens and widgets for KKTale."""

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import cast

import pygame
from pygame.typing import ColorLike, Point, RectLike

from kktale.characters import CharacterStage
from kktale.choices import Choice, ChoiceError
from kktale.game import GameStateError, Scene, SceneManager, Story, StoryError
from kktale.localization import SUPPORTED_LOCALES, ui_text
from kktale.save import DEFAULT_SLOT, SaveError, SaveManager

__all__ = [
    "SCREEN_HEIGHT",
    "SCREEN_WIDTH",
    "Button",
    "EndingScreen",
    "GameScreen",
    "TitleScreen",
    "configure_render_scale",
    "create_frame_canvas",
    "draw_text",
    "wrap_text",
]

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
_QUICK_SAVE_SLOT = DEFAULT_SLOT

COLOR_TEXT = (238, 242, 252)
COLOR_MUTED = (160, 174, 204)
COLOR_DIM = (104, 116, 146)
COLOR_ACCENT = (118, 196, 255)
COLOR_GOLD = (246, 208, 132)
COLOR_ROSE = (232, 132, 158)
COLOR_SLATE = (110, 126, 164)
COLOR_SHADOW = (4, 7, 16)

COLOR_INK = (52, 38, 28)
COLOR_INK_SOFT = (82, 62, 46)
COLOR_GOLD_DARK = (142, 102, 42)
COLOR_PARCHMENT = (236, 224, 198)
COLOR_PARCHMENT_LIGHT = (244, 234, 212)
COLOR_PARCHMENT_DARK = (212, 194, 160)
COLOR_LEATHER = (76, 42, 34)
COLOR_LEATHER_DARK = (42, 22, 20)

_CHOICE_KEYS: dict[int, int] = {
    pygame.K_1: 0,
    pygame.K_2: 1,
    pygame.K_3: 2,
    pygame.K_4: 3,
    pygame.K_5: 4,
    pygame.K_6: 5,
    pygame.K_7: 6,
    pygame.K_8: 7,
    pygame.K_9: 8,
}

_BOOK_COVER_RECT = pygame.Rect(26, 20, 1228, 680)
_LEFT_PAGE_RECT = pygame.Rect(50, 36, 586, 648)
_RIGHT_PAGE_RECT = pygame.Rect(644, 36, 586, 648)
_ILLUSTRATION_RECT = pygame.Rect(104, 104, 478, 269)
_RIGHT_CONTENT_LEFT = _RIGHT_PAGE_RECT.left + 40
_RIGHT_CONTENT_WIDTH = _RIGHT_PAGE_RECT.width - 80
_RIGHT_CONTENT_TOP = _RIGHT_PAGE_RECT.top + 72
_RIGHT_CONTENT_BOTTOM = _RIGHT_PAGE_RECT.bottom - 62
_PAUSE_RECT = pygame.Rect(320, 86, 640, 548)

_RENDER_SCALE = 1.0


def configure_render_scale(scale: float) -> None:
    """Set the design-to-pixel scale used for new surfaces and fonts.

    Layout stays expressed in 1280x720 design coordinates; surfaces and vector
    primitives are created at native resolution using this multiplier.

    Parameters
    ----------
    scale : float
        Native pixels per design pixel. Must be positive.
    """
    global _RENDER_SCALE
    if scale <= 0.0:
        raise ValueError("scale must be positive")
    _RENDER_SCALE = float(scale)


def _scale_of(surface: pygame.Surface) -> float:
    """Return the design-to-pixel scale attached to a surface.

    Parameters
    ----------
    surface : pygame.Surface
        Surface to inspect.

    Returns
    -------
    float
        Scale factor, or ``1.0`` for raw surfaces.
    """
    if isinstance(surface, _Canvas):
        return surface.ui_scale
    return 1.0


def _native_size(size: tuple[float, float], scale: float | None = None) -> tuple[int, int]:
    """Convert a design-space size into native pixel dimensions.

    Parameters
    ----------
    size : tuple[float, float]
        Design width and height.
    scale : float or None, optional
        Scale factor. Defaults to the configured render scale.

    Returns
    -------
    tuple[int, int]
        Native pixel size.
    """
    factor = _RENDER_SCALE if scale is None else scale
    return max(1, round(size[0] * factor)), max(1, round(size[1] * factor))


def _scale_point(point: Point, scale: float) -> tuple[int, int]:
    """Scale a design-space point into native pixels."""
    return round(point[0] * scale), round(point[1] * scale)


def _scale_rect(rect: RectLike, scale: float) -> pygame.Rect:
    """Scale a design-space rectangle into native pixels."""
    source = pygame.Rect(cast(pygame.Rect, rect))
    x = round(source.x * scale)
    y = round(source.y * scale)
    width = max(1, round(source.width * scale))
    height = max(1, round(source.height * scale))
    return pygame.Rect(x, y, width, height)


def _scale_width(width: float, scale: float) -> int:
    """Scale a stroke width, preserving zero (filled shapes)."""
    if width <= 0:
        return 0
    return max(1, round(width * scale))


def _scale_radius(radius: float, scale: float) -> int:
    """Scale a corner radius, preserving negative sentinel values."""
    if radius < 0:
        return int(radius)
    if radius == 0:
        return 0
    return max(1, round(radius * scale))


class _Canvas(pygame.Surface):
    """Native-resolution surface addressed with design-space coordinates.

    It behaves like a regular surface whose pixel size matches the native
    render size, while ``blit``, ``fill`` and clipping accept 1280x720
    design-space coordinates that are scaled on the fly.
    """

    def __init__(self, design_size: tuple[int, int], flags: int = 0) -> None:
        """Create a surface sized for the configured render scale."""
        self.ui_scale = _RENDER_SCALE
        super().__init__(_native_size(design_size, self.ui_scale), flags)

    def blit(
        self,
        source: pygame.Surface,
        dest: Point | RectLike = (0, 0),
        area: RectLike | None = None,
        special_flags: int = 0,
    ) -> pygame.Rect:
        """Blit a native-resolution source at a design-space destination."""
        if isinstance(dest, pygame.Rect):
            native_dest = _scale_rect(dest, self.ui_scale).topleft
        else:
            native_dest = _scale_point(cast(Point, dest), self.ui_scale)
        native_area = None if area is None else _scale_rect(area, self.ui_scale)
        return super().blit(source, native_dest, native_area, special_flags)

    def fill(
        self,
        color: ColorLike,
        rect: RectLike | None = None,
        special_flags: int = 0,
    ) -> pygame.Rect:
        """Fill the whole surface or a design-space rectangle."""
        native_rect = None if rect is None else _scale_rect(rect, self.ui_scale)
        return super().fill(color, native_rect, special_flags)

    def set_clip(self, rect: RectLike | None, /) -> None:
        """Set the clipping rectangle from design-space coordinates."""
        native_rect = None if rect is None else _scale_rect(rect, self.ui_scale)
        super().set_clip(native_rect)

    def get_clip(self) -> pygame.Rect:
        """Return the current clip rectangle in design-space coordinates."""
        clip = super().get_clip()
        factor = self.ui_scale
        return pygame.Rect(
            round(clip.x / factor),
            round(clip.y / factor),
            round(clip.width / factor),
            round(clip.height / factor),
        )


def create_frame_canvas() -> _Canvas:
    """Create the native-resolution frame target in design coordinates.

    Returns
    -------
    _Canvas
        Surface sized for the configured render scale and usable as a regular
        pygame surface for presentation.
    """
    return _Canvas((SCREEN_WIDTH, SCREEN_HEIGHT))


class _ScaledDraw:
    """Proxy for :mod:`pygame.draw` that scales design-space geometry."""

    def _scaled(self, surface: pygame.Surface) -> float | None:
        """Return a non-unit scale factor when scaling is required."""
        if not isinstance(surface, _Canvas):
            return None
        return surface.ui_scale

    def rect(
        self,
        surface: pygame.Surface,
        color: RGB | RGBA,
        rect: RectLike,
        width: int = 0,
        border_radius: int = 0,
        **kwargs: int,
    ) -> pygame.Rect:
        """Draw a rectangle using design-space geometry."""
        scale = self._scaled(surface)
        if scale is None:
            return _raw_draw.rect(
                surface, color, rect, width=width, border_radius=border_radius, **kwargs
            )
        scaled_kwargs = {key: _scale_radius(value, scale) for key, value in kwargs.items()}
        return _raw_draw.rect(
            surface,
            color,
            _scale_rect(rect, scale),
            width=_scale_width(width, scale),
            border_radius=_scale_radius(border_radius, scale),
            **scaled_kwargs,
        )

    def line(
        self,
        surface: pygame.Surface,
        color: RGB | RGBA,
        start_pos: Point,
        end_pos: Point,
        width: int = 1,
    ) -> pygame.Rect:
        """Draw a line segment using design-space geometry."""
        scale = self._scaled(surface)
        if scale is None:
            return _raw_draw.line(surface, color, start_pos, end_pos, width=width)
        return _raw_draw.line(
            surface,
            color,
            _scale_point(start_pos, scale),
            _scale_point(end_pos, scale),
            width=_scale_width(width, scale),
        )

    def circle(
        self,
        surface: pygame.Surface,
        color: RGB | RGBA,
        center: Point,
        radius: float,
        width: int = 0,
        **kwargs: bool,
    ) -> pygame.Rect:
        """Draw a circle using design-space geometry."""
        scale = self._scaled(surface)
        if scale is None:
            return _raw_draw.circle(surface, color, center, radius, width=width, **kwargs)
        return _raw_draw.circle(
            surface,
            color,
            _scale_point(center, scale),
            max(1, round(radius * scale)),
            width=_scale_width(width, scale),
            **kwargs,
        )

    def polygon(
        self,
        surface: pygame.Surface,
        color: RGB | RGBA,
        points: Sequence[Point],
        width: int = 0,
    ) -> pygame.Rect:
        """Draw a polygon using design-space geometry."""
        scale = self._scaled(surface)
        if scale is None:
            return _raw_draw.polygon(surface, color, points, width=width)
        native_points = [_scale_point(point, scale) for point in points]
        return _raw_draw.polygon(surface, color, native_points, width=_scale_width(width, scale))


_raw_draw = pygame.draw
draw = _ScaledDraw()


class _ScaledFont(pygame.font.Font):
    """Font rendering at native resolution while measuring in design pixels."""

    def __init__(self, size: int, *, bold: bool = False) -> None:
        """Load a native-sized font whose metrics use design pixels."""
        self.ui_scale = _RENDER_SCALE
        self._cache: dict[tuple[object, ...], pygame.Surface] = {}
        super().__init__(None, max(1, round(size * self.ui_scale)))
        super().set_bold(bold)

    def size(self, text: str | bytes, /) -> tuple[int, int]:
        """Return text metrics converted back to design pixels."""
        width, height = super().size(text)
        return round(width / self.ui_scale), round(height / self.ui_scale)

    def get_linesize(self) -> int:
        """Return the line height in design pixels."""
        return max(1, round(super().get_linesize() / self.ui_scale))

    def render(
        self,
        text: str | bytes | None,
        antialias: bool,
        color: ColorLike,
        bgcolor: ColorLike | None = None,
        wraplength: int = 0,
    ) -> pygame.Surface:
        """Render cached native-resolution text."""
        key = (
            text,
            antialias,
            str(color),
            None if bgcolor is None else str(bgcolor),
            wraplength,
        )
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        image = super().render(text, antialias, color, bgcolor, wraplength)
        if len(self._cache) >= 1024:
            self._cache.clear()
        self._cache[key] = image
        return image


def _clamp_channel(value: float) -> int:
    """Clamp a floating-point color channel to an integer in ``0..255``.

    Parameters
    ----------
    value : float
        Channel value to clamp.

    Returns
    -------
    int
        Rounded, clamped channel value.
    """
    return max(0, min(255, round(value)))


def _mix(first: RGB, second: RGB, amount: float) -> RGB:
    """Blend two RGB colors linearly.

    Parameters
    ----------
    first : tuple[int, int, int]
        Color at ``amount = 0``.
    second : tuple[int, int, int]
        Color at ``amount = 1``.
    amount : float
        Blend factor.

    Returns
    -------
    tuple[int, int, int]
        The blended RGB color.
    """
    return (
        _clamp_channel(first[0] + (second[0] - first[0]) * amount),
        _clamp_channel(first[1] + (second[1] - first[1]) * amount),
        _clamp_channel(first[2] + (second[2] - first[2]) * amount),
    )


def _shade(color: RGB, factor: float) -> RGB:
    """Scale the brightness of an RGB color.

    Parameters
    ----------
    color : tuple[int, int, int]
        Color to scale.
    factor : float
        Multiplicative brightness factor.

    Returns
    -------
    tuple[int, int, int]
        The scaled RGB color, clamped to valid channel values.
    """
    return (
        _clamp_channel(color[0] * factor),
        _clamp_channel(color[1] * factor),
        _clamp_channel(color[2] * factor),
    )


def _readable_accent(color: RGB) -> RGB:
    """Darken a character accent color for readable text on parchment.

    Parameters
    ----------
    color : tuple[int, int, int]
        Character accent color.

    Returns
    -------
    tuple[int, int, int]
        A darker color suitable for ink on a parchment page.
    """
    return _mix(color, COLOR_INK, 0.52)


def _load_font(size: int, *, bold: bool = False) -> pygame.font.Font:
    """Load the default pygame font at a given size.

    Parameters
    ----------
    size : int
        Font size in pixels.
    bold : bool, optional
        Whether to enable bold styling.

    Returns
    -------
    pygame.font.Font
        The configured font object.
    """
    return _ScaledFont(size, bold=bold)


def draw_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: RGB,
    position: tuple[float, float],
    *,
    anchor: str = "topleft",
) -> pygame.Rect:
    """Render a single line of text and blit it onto a surface.

    Parameters
    ----------
    surface : pygame.Surface
        Target surface.
    text : str
        Text to render.
    font : pygame.font.Font
        Font used for rendering.
    color : tuple[int, int, int]
        Text color.
    position : tuple[float, float]
        Anchor position in pixels.
    anchor : str, optional
        Name of a :class:`pygame.Rect` anchor attribute such as
        ``"topleft"``, ``"center"``, or ``"bottomright"``.

    Returns
    -------
    pygame.Rect
        The rectangle occupied by the rendered text.
    """
    image = font.render(text, True, color)
    factor = _scale_of(surface)
    rect = pygame.Rect(
        0,
        0,
        max(1, round(image.get_width() / factor)),
        max(1, round(image.get_height() / factor)),
    )
    setattr(rect, anchor, (round(position[0]), round(position[1])))
    surface.blit(image, rect.topleft)
    return rect


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    """Wrap text into lines that fit within a pixel width.

    Whitespace is collapsed at wrap points, while explicit newlines create
    paragraph breaks.

    Parameters
    ----------
    text : str
        Text to wrap.
    font : pygame.font.Font
        Font used to measure and later render the text.
    max_width : int
        Maximum line width in pixels.

    Returns
    -------
    list[str]
        Wrapped lines in display order.
    """
    if not text:
        return []
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if font.size(candidate)[0] <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def _draw_centered_block(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: RGB,
    center_x: int,
    top_y: int,
    max_width: int,
    *,
    shadow: bool = False,
) -> int:
    """Draw wrapped, horizontally centered text and return its bottom edge.

    Parameters
    ----------
    surface : pygame.Surface
        Target surface.
    text : str
        Text to draw.
    font : pygame.font.Font
        Font used for rendering.
    color : tuple[int, int, int]
        Text color.
    center_x : int
        Horizontal center of the text block.
    top_y : int
        Top edge of the text block.
    max_width : int
        Maximum width of wrapped lines in pixels.
    shadow : bool, optional
        Whether to draw a dark offset shadow behind each line.

    Returns
    -------
    int
        Y coordinate just below the last rendered line.
    """
    lines = wrap_text(text, font, max_width)
    line_height = font.get_linesize() + 2
    y = top_y
    for line in lines:
        if shadow:
            draw_text(surface, line, font, COLOR_SHADOW, (center_x + 3, y + 4), anchor="midtop")
        draw_text(surface, line, font, color, (center_x, y), anchor="midtop")
        y += line_height
    return y


def _draw_ornament(surface: pygame.Surface, center_x: int, y: int, width: int, color: RGB) -> None:
    """Draw a small horizontal divider ornament.

    Parameters
    ----------
    surface : pygame.Surface
        Target surface.
    center_x : int
        Horizontal center of the ornament.
    y : int
        Vertical center of the ornament.
    width : int
        Full width of the ornament.
    color : tuple[int, int, int]
        Line and diamond color.
    """
    half = width // 2
    draw.line(surface, color, (center_x - half, y), (center_x - 10, y), 2)
    draw.line(surface, color, (center_x + 10, y), (center_x + half, y), 2)
    draw.polygon(
        surface,
        color,
        [
            (center_x, y - 5),
            (center_x + 6, y),
            (center_x, y + 5),
            (center_x - 6, y),
        ],
    )


def _build_backdrop(
    size: tuple[int, int],
    top_color: RGB,
    bottom_color: RGB,
    *,
    seed: int,
    moon: bool = True,
    horizon: float = 0.72,
    moon_position: tuple[float, float] = (0.79, 0.2),
) -> pygame.Surface:
    """Create a deterministic starry-night backdrop with a horizon.

    Parameters
    ----------
    size : tuple[int, int]
        Width and height of the surface in pixels.
    top_color : tuple[int, int, int]
        Sky color at the top.
    bottom_color : tuple[int, int, int]
        Sky and water color at the bottom.
    seed : int
        Seed controlling star positions and reflection dashes.
    moon : bool, optional
        Whether to draw a moon, glow, and water reflection.
    horizon : float, optional
        Horizon position as a fraction of the height.
    moon_position : tuple[float, float], optional
        Moon center as fractions of width and height.

    Returns
    -------
    pygame.Surface
        Newly created backdrop surface.
    """
    width, height = size
    surface = pygame.Surface(size)
    horizon_y = int(height * horizon)
    rng = random.Random(seed)

    for y in range(height):
        ratio = y / max(1, height - 1)
        draw.line(surface, _mix(top_color, bottom_color, ratio), (0, y), (width - 1, y))

    for _ in range(110):
        x = rng.randint(0, width - 1)
        y = rng.randint(0, max(1, horizon_y - 12))
        star_color = _mix(top_color, (255, 250, 235), rng.uniform(0.35, 0.95))
        draw.circle(surface, star_color, (x, y), rng.choice((1, 1, 1, 2)))

    moon_x = int(width * moon_position[0])
    moon_y = int(height * moon_position[1])
    if moon:
        glow = pygame.Surface(size, pygame.SRCALPHA)
        draw.circle(glow, (246, 226, 170, 20), (moon_x, moon_y), 98)
        draw.circle(glow, (246, 226, 170, 34), (moon_x, moon_y), 68)
        surface.blit(glow, (0, 0))
        draw.circle(surface, (247, 234, 194), (moon_x, moon_y), 40)
        draw.circle(surface, (230, 214, 174), (moon_x - 12, moon_y - 9), 8)
        draw.circle(surface, (230, 214, 174), (moon_x + 14, moon_y + 10), 6)
        draw.circle(surface, (230, 214, 174), (moon_x + 4, moon_y - 18), 4)

    hill_color = _mix(bottom_color, (4, 7, 18), 0.7)
    draw.polygon(
        surface,
        hill_color,
        [
            (0, horizon_y),
            (0, horizon_y - 58),
            (int(width * 0.08), horizon_y - 106),
            (int(width * 0.17), horizon_y - 74),
            (int(width * 0.27), horizon_y - 24),
            (int(width * 0.34), horizon_y),
        ],
    )
    draw.polygon(
        surface,
        hill_color,
        [
            (int(width * 0.66), horizon_y),
            (int(width * 0.72), horizon_y - 26),
            (int(width * 0.82), horizon_y - 84),
            (int(width * 0.91), horizon_y - 52),
            (width, horizon_y - 96),
            (width, horizon_y),
        ],
    )

    reflection_center = moon_x if moon else width // 2
    base_reflection = _mix(bottom_color, (250, 230, 178), 0.35) if moon else bottom_color
    for index in range(28):
        reflection_y = horizon_y + 8 + index * max(3, (height - horizon_y) // 30)
        if reflection_y >= height - 4:
            break
        spread = 26 + index * 4
        x = reflection_center - spread // 2 + rng.randint(-18, 18)
        segment_width = rng.randint(26, 42 + spread)
        color = _mix(base_reflection, bottom_color, min(0.8, index / 34))
        draw.line(surface, color, (x, reflection_y), (x + segment_width, reflection_y), 2)

    draw.line(
        surface,
        _mix(bottom_color, (225, 235, 255), 0.45),
        (0, horizon_y),
        (width - 1, horizon_y),
        2,
    )
    return surface


def _build_desk_backdrop(size: tuple[int, int], *, seed: int = 7) -> pygame.Surface:
    """Create a dark wooden desk background for the book interface.

    Parameters
    ----------
    size : tuple[int, int]
        Width and height of the surface in pixels.
    seed : int, optional
        Seed controlling the wood grain lines.

    Returns
    -------
    pygame.Surface
        Newly created desk surface.
    """
    width, height = size
    surface = _Canvas(size)
    rng = random.Random(seed)
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = _mix((28, 18, 16), (49, 31, 24), ratio)
        draw.line(surface, color, (0, y), (width - 1, y))
    for _ in range(70):
        y = rng.randint(0, height - 1)
        x = rng.randint(-80, width)
        length = rng.randint(100, 420)
        grain = _mix((38, 24, 20), (66, 44, 32), rng.uniform(0.2, 0.8))
        draw.line(surface, grain, (x, y), (x + length, y), 1)
    vignette = _Canvas(size, pygame.SRCALPHA)
    for step in range(90):
        alpha = int(step * 1.6)
        draw.rect(
            vignette,
            (0, 0, 0, alpha),
            (step, step, width - step * 2, height - step * 2),
            width=1,
        )
    surface.blit(vignette, (0, 0))
    return surface


def _build_title_backdrop(size: tuple[int, int]) -> pygame.Surface:
    """Create the closed-book cover backdrop for the title screen.

    Parameters
    ----------
    size : tuple[int, int]
        Width and height of the surface in pixels.

    Returns
    -------
    pygame.Surface
        Title screen backdrop surface.
    """
    width, height = size
    surface = _build_desk_backdrop(size, seed=11)
    cover = pygame.Rect((width - 940) // 2, (height - 672) // 2, 940, 672)
    draw.rect(surface, (8, 5, 5), cover.move(8, 10), border_radius=22)
    draw.rect(surface, COLOR_LEATHER, cover, border_radius=22)
    draw.rect(surface, COLOR_LEATHER_DARK, cover, width=6, border_radius=22)
    inner = cover.inflate(-34, -34)
    draw.rect(surface, COLOR_GOLD_DARK, inner, width=3, border_radius=14)
    draw.rect(surface, COLOR_GOLD, inner.inflate(-12, -12), width=1, border_radius=10)

    spine = pygame.Rect(cover.left, cover.top, 58, cover.height)
    draw.rect(surface, _shade(COLOR_LEATHER, 0.72), spine, border_radius=22)
    draw.line(
        surface,
        COLOR_GOLD_DARK,
        (spine.right - 4, cover.top + 18),
        (spine.right - 4, cover.bottom - 18),
        2,
    )
    for y in (cover.top + 54, cover.bottom - 54):
        draw.rect(surface, COLOR_GOLD, (spine.left + 16, y - 10, 26, 20), border_radius=4)

    for corner_x, corner_y in (
        (inner.left + 26, inner.top + 26),
        (inner.right - 26, inner.top + 26),
        (inner.left + 26, inner.bottom - 26),
        (inner.right - 26, inner.bottom - 26),
    ):
        draw.circle(surface, COLOR_GOLD_DARK, (corner_x, corner_y), 10, 2)
        draw.circle(surface, COLOR_GOLD, (corner_x, corner_y), 3)
    return surface


def _build_ending_backdrop(size: tuple[int, int]) -> pygame.Surface:
    """Create the dark desk backdrop for the ending screen.

    Parameters
    ----------
    size : tuple[int, int]
        Width and height of the surface in pixels.

    Returns
    -------
    pygame.Surface
        Ending screen backdrop surface.
    """
    surface = _build_desk_backdrop(size, seed=23)
    rng = random.Random(23)
    for _ in range(60):
        x = rng.randint(0, size[0] - 1)
        y = rng.randint(0, size[1] // 2)
        draw.circle(surface, (214, 194, 152), (x, y), rng.choice((1, 1, 2)))
    return surface


def _build_book_base(size: tuple[int, int]) -> pygame.Surface:
    """Create the static open-book layout shared by all game frames.

    Parameters
    ----------
    size : tuple[int, int]
        Width and height of the surface in pixels.

    Returns
    -------
    pygame.Surface
        Pre-rendered desk, book cover, and parchment pages.
    """
    surface = _build_desk_backdrop(size, seed=5)
    draw.rect(surface, (10, 6, 6), _BOOK_COVER_RECT.move(0, 8), border_radius=22)
    draw.rect(surface, COLOR_LEATHER, _BOOK_COVER_RECT, border_radius=20)
    draw.rect(surface, COLOR_LEATHER_DARK, _BOOK_COVER_RECT, width=4, border_radius=20)

    for page in (_LEFT_PAGE_RECT, _RIGHT_PAGE_RECT):
        draw.rect(surface, COLOR_PARCHMENT, page, border_radius=6)
        draw.rect(surface, (176, 154, 118), page, width=2, border_radius=6)
        for offset in range(1, 4):
            edge_x = page.left - offset
            draw.line(
                surface,
                _mix(COLOR_PARCHMENT_DARK, COLOR_LEATHER, offset / 5),
                (edge_x, page.top + 10),
                (edge_x, page.bottom - 10),
                1,
            )

    spine = _Canvas((40, _LEFT_PAGE_RECT.height), pygame.SRCALPHA)
    for x in range(40):
        alpha = int(70 * (1 - x / 39))
        draw.line(spine, (60, 40, 28, alpha), (x, 0), (x, _LEFT_PAGE_RECT.height))
    surface.blit(spine, (_RIGHT_PAGE_RECT.left, _RIGHT_PAGE_RECT.top))
    surface.blit(
        pygame.transform.flip(spine, True, False),
        (_LEFT_PAGE_RECT.right - 40, _LEFT_PAGE_RECT.top),
    )
    draw.line(
        surface,
        (92, 62, 48),
        (_LEFT_PAGE_RECT.right + 4, _LEFT_PAGE_RECT.top + 8),
        (_LEFT_PAGE_RECT.right + 4, _LEFT_PAGE_RECT.bottom - 8),
        3,
    )
    return surface


class Button:
    """Clickable rectangular UI button rendered with pygame-ce.

    Parameters
    ----------
    label : str
        Text shown on the button.
    rect : pygame.Rect
        Position and size of the button.
    callback : Callable[[], None]
        Function invoked when the button is clicked.
    font_size : int, optional
        Size of the button label.
    enabled : bool, optional
        Whether the button accepts hover and click input.
    accent : tuple[int, int, int], optional
        Accent color used for the border and hover fill.
    """

    def __init__(
        self,
        label: str,
        rect: pygame.Rect,
        callback: Callable[[], None],
        *,
        font_size: int = 30,
        enabled: bool = True,
        accent: RGB = COLOR_ACCENT,
    ) -> None:
        """Initialize the button and its label font."""
        self.label = label
        self.rect = pygame.Rect(rect)
        self._callback = callback
        self._font = _load_font(font_size, bold=True)
        self._enabled = enabled
        self._hovered = False
        self._accent = accent

    @property
    def enabled(self) -> bool:
        """Return whether the button accepts input.

        Returns
        -------
        bool
            ``True`` when the button is enabled.
        """
        return self._enabled

    @property
    def hovered(self) -> bool:
        """Return whether the pointer is currently hovering the button.

        Returns
        -------
        bool
            ``True`` when the button is both enabled and hovered.
        """
        return self._hovered

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the button.

        Parameters
        ----------
        enabled : bool
            New enabled state. Disabling also clears hover state.
        """
        self._enabled = enabled
        if not enabled:
            self._hovered = False

    def update_hover(self, position: tuple[int, int]) -> None:
        """Update hover state from a pointer position.

        Parameters
        ----------
        position : tuple[int, int]
            Pointer coordinates in window pixels.
        """
        self._hovered = self._enabled and self.rect.collidepoint(position)

    def click(self, position: tuple[int, int]) -> bool:
        """Trigger the callback when the button is clicked.

        Parameters
        ----------
        position : tuple[int, int]
            Click coordinates in window pixels.

        Returns
        -------
        bool
            ``True`` if the button was enabled and the click hit its rectangle.
        """
        if not self._enabled or not self.rect.collidepoint(position):
            return False
        self._callback()
        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the button onto a surface.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        shadow_rect = self.rect.move(4, 5)
        draw.rect(surface, COLOR_SHADOW, shadow_rect, border_radius=12)
        if not self._enabled:
            fill = (27, 33, 55)
            border = (54, 64, 92)
            label_color = COLOR_DIM
            bar_color = (66, 76, 104)
        elif self._hovered:
            fill = _mix(self._accent, (22, 28, 54), 0.58)
            border = _mix(self._accent, (255, 255, 255), 0.25)
            label_color = (255, 255, 255)
            bar_color = _mix(self._accent, (255, 255, 255), 0.2)
        else:
            fill = _mix(self._accent, (15, 20, 42), 0.76)
            border = _mix(self._accent, (108, 122, 158), 0.35)
            label_color = COLOR_TEXT
            bar_color = self._accent

        draw.rect(surface, fill, self.rect, border_radius=12)
        draw.rect(surface, border, self.rect, width=2, border_radius=12)
        bar_rect = pygame.Rect(self.rect.left + 12, self.rect.top + 13, 5, self.rect.height - 26)
        draw.rect(surface, bar_color, bar_rect, border_radius=3)
        draw_text(
            surface,
            self.label,
            self._font,
            label_color,
            self.rect.center,
            anchor="center",
        )


class _BookChoice:
    """Draw and hit-test one parchment-styled choice on the book page.

    Parameters
    ----------
    label : str
        Localized choice label including its numeric shortcut.
    rect : pygame.Rect
        Position and size of the choice.
    callback : Callable[[], None]
        Callback invoked when the choice is clicked.
    font : pygame.font.Font
        Font used to render the wrapped label.
    """

    def __init__(
        self,
        label: str,
        rect: pygame.Rect,
        callback: Callable[[], None],
        font: pygame.font.Font,
    ) -> None:
        """Initialize the choice widget and wrap its label."""
        self.label = label
        self.rect = pygame.Rect(rect)
        self._callback = callback
        self._font = font
        self._lines = wrap_text(label, font, self.rect.width - 34)
        self._line_height = font.get_linesize() + 1
        self._hovered = False

    def update_hover(self, position: tuple[int, int]) -> None:
        """Update hover state from a pointer position.

        Parameters
        ----------
        position : tuple[int, int]
            Pointer coordinates in window pixels.
        """
        self._hovered = self.rect.collidepoint(position)

    def click(self, position: tuple[int, int]) -> bool:
        """Trigger the callback when the choice is clicked.

        Parameters
        ----------
        position : tuple[int, int]
            Click coordinates in window pixels.

        Returns
        -------
        bool
            ``True`` when the click hit the choice rectangle.
        """
        if not self.rect.collidepoint(position):
            return False
        self._callback()
        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the choice option onto a surface.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        fill = (226, 206, 162) if self._hovered else COLOR_PARCHMENT_LIGHT
        border = COLOR_GOLD_DARK if self._hovered else (158, 130, 92)
        draw.rect(surface, fill, self.rect, border_radius=8)
        draw.rect(surface, border, self.rect, width=2, border_radius=8)
        bar = pygame.Rect(self.rect.left + 10, self.rect.top + 10, 5, self.rect.height - 20)
        draw.rect(surface, COLOR_GOLD_DARK, bar, border_radius=2)
        y = self.rect.top + 9
        for line in self._lines:
            draw_text(
                surface,
                line,
                self._font,
                COLOR_INK,
                (self.rect.left + 24, y),
                anchor="topleft",
            )
            y += self._line_height


class TitleScreen:
    """Title screen offering language selection and game navigation.

    Parameters
    ----------
    story : Story
        Story whose localized title and subtitle are displayed.
    save_manager : SaveManager
        Save manager used to enable the Continue button.
    locale : str, optional
        Active locale code.
    on_start : Callable[[], None]
        Callback that starts a new game.
    on_continue : Callable[[], None]
        Callback that loads the quick-save slot.
    on_quit : Callable[[], None]
        Callback that exits the application.
    on_locale_change : Callable[[str], None] or None, optional
        Callback invoked when the player selects another language.
    """

    def __init__(
        self,
        story: Story,
        save_manager: SaveManager,
        *,
        locale: str = "en",
        on_start: Callable[[], None],
        on_continue: Callable[[], None],
        on_quit: Callable[[], None],
        on_locale_change: Callable[[str], None] | None = None,
    ) -> None:
        """Initialize the title screen, backdrop, and buttons."""
        self._story = story
        self._save_manager = save_manager
        self._locale = locale
        self._on_start = on_start
        self._on_continue = on_continue
        self._on_quit = on_quit
        self._on_locale_change = on_locale_change
        self._overline_font = _load_font(23, bold=True)
        self._title_font = _load_font(78, bold=True)
        self._subtitle_font = _load_font(28)
        self._label_font = _load_font(22, bold=True)
        self._hint_font = _load_font(20)
        self._message_font = _load_font(22)
        self._backdrop = _build_title_backdrop((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._message = ""
        self._message_timer = 0.0

        center_x = SCREEN_WIDTH // 2
        button_width = 360
        button_height = 56
        gap = 12
        start_y = 344
        self._start_button = Button(
            ui_text("new_game", locale),
            pygame.Rect(center_x - button_width // 2, start_y, button_width, button_height),
            self._on_start,
            font_size=31,
            accent=COLOR_ACCENT,
        )
        self._continue_button = Button(
            ui_text("continue", locale),
            pygame.Rect(
                center_x - button_width // 2,
                start_y + button_height + gap,
                button_width,
                button_height,
            ),
            self._on_continue,
            font_size=31,
            enabled=self._save_manager.exists(_QUICK_SAVE_SLOT),
            accent=COLOR_GOLD,
        )
        self._quit_button = Button(
            ui_text("quit", locale),
            pygame.Rect(
                center_x - button_width // 2,
                start_y + 2 * (button_height + gap),
                button_width,
                button_height,
            ),
            self._on_quit,
            font_size=31,
            accent=COLOR_SLATE,
        )
        self._buttons = [self._start_button, self._continue_button, self._quit_button]

        language_y = 594
        language_width = 160
        language_gap = 22
        total_width = language_width * 2 + language_gap
        left_x = center_x - total_width // 2
        self._language_buttons: list[Button] = []
        for index, code in enumerate(SUPPORTED_LOCALES):
            key = "english" if code == "en" else "french"
            button = Button(
                ui_text(key, locale),
                pygame.Rect(
                    left_x + index * (language_width + language_gap),
                    language_y,
                    language_width,
                    42,
                ),
                partial(self._select_locale, code),
                font_size=23,
                accent=COLOR_GOLD if code == locale else COLOR_SLATE,
            )
            self._language_buttons.append(button)

    @property
    def locale(self) -> str:
        """Return the active locale code.

        Returns
        -------
        str
            Active locale.
        """
        return self._locale

    @property
    def buttons(self) -> tuple[Button, ...]:
        """Return the interactive title screen buttons in display order.

        Returns
        -------
        tuple[Button, ...]
            Game action buttons followed by language buttons.
        """
        return tuple((*self._buttons, *self._language_buttons))

    def _select_locale(self, locale: str) -> None:
        """Request a locale change from the application.

        Parameters
        ----------
        locale : str
            Requested locale code.
        """
        if locale == self._locale:
            return
        if self._on_locale_change is not None:
            self._on_locale_change(locale)
        else:
            self._locale = locale

    def set_message(self, message: str, duration: float = 4.0) -> None:
        """Display a temporary status message below the buttons.

        Parameters
        ----------
        message : str
            Message text to display.
        duration : float, optional
            Seconds the message remains visible.
        """
        self._message = message
        self._message_timer = duration

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a pygame event for the title screen.

        Parameters
        ----------
        event : pygame.event.Event
            Event to process. Keyboard shortcuts start, quit, or toggle
            language; mouse events update hover and click state.
        """
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._on_start()
            elif event.key == pygame.K_ESCAPE:
                self._on_quit()
            elif event.key == pygame.K_l:
                next_index = (SUPPORTED_LOCALES.index(self._locale) + 1) % len(SUPPORTED_LOCALES)
                self._select_locale(SUPPORTED_LOCALES[next_index])
            return
        if event.type == pygame.MOUSEMOTION:
            for button in self.buttons:
                button.update_hover(event.pos)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.click(event.pos):
                    return

    def update(self, delta_time: float) -> None:
        """Update transient UI state.

        Parameters
        ----------
        delta_time : float
            Elapsed time in seconds since the previous frame.
        """
        if self._message_timer > 0.0:
            self._message_timer = max(0.0, self._message_timer - delta_time)
        self._continue_button.set_enabled(self._save_manager.exists(_QUICK_SAVE_SLOT))

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the title screen.

        Parameters
        ----------
        surface : pygame.Surface
            Target display surface.
        """
        surface.blit(self._backdrop, (0, 0))
        center_x = SCREEN_WIDTH // 2

        draw_text(
            surface,
            ui_text("overline", self._locale),
            self._overline_font,
            COLOR_GOLD,
            (center_x, 88),
            anchor="center",
        )
        title_bottom = _draw_centered_block(
            surface,
            self._story.title_for(self._locale),
            self._title_font,
            COLOR_TEXT,
            center_x,
            132,
            760,
            shadow=True,
        )
        subtitle = self._story.subtitle_for(self._locale)
        subtitle_top = max(228, title_bottom + 8)
        if subtitle:
            subtitle_bottom = _draw_centered_block(
                surface,
                subtitle,
                self._subtitle_font,
                COLOR_MUTED,
                center_x,
                subtitle_top,
                740,
            )
        else:
            subtitle_bottom = subtitle_top
        divider_y = max(306, subtitle_bottom + 10)
        _draw_ornament(surface, center_x, divider_y, 300, COLOR_GOLD_DARK)

        for button in self._buttons:
            button.draw(surface)
        for button in self._language_buttons:
            button.draw(surface)
        draw_text(
            surface,
            ui_text("language", self._locale),
            self._label_font,
            COLOR_MUTED,
            (center_x, 574),
            anchor="center",
        )

        if self._message and self._message_timer > 0.0:
            draw_text(
                surface,
                self._message,
                self._message_font,
                COLOR_GOLD,
                (center_x, 662),
                anchor="center",
            )
        draw_text(
            surface,
            ui_text("title_hint", self._locale),
            self._hint_font,
            COLOR_MUTED,
            (center_x, 688),
            anchor="center",
        )


@dataclass(frozen=True, slots=True)
class _HistoryDrawOp:
    """Pre-measured drawing operation for the history overlay.

    Attributes
    ----------
    kind : str
        Operation kind: ``"scene"``, ``"choice"``, or ``"line"``.
    offset : int
        Vertical offset within the full transcript content.
    lines : tuple[str, ...]
        Wrapped text lines to draw.
    height : int
        Vertical space reserved for the operation.
    name : str, optional
        Speaker display name for line entries.
    color : tuple[int, int, int], optional
        Speaker accent color for line entries.
    """

    kind: str
    offset: int
    lines: tuple[str, ...]
    height: int
    name: str = ""
    color: RGB = COLOR_INK


class GameScreen:
    """Render the active scene as an open storybook with a history overlay.

    Parameters
    ----------
    manager : SceneManager
        Gameplay state machine for the current playthrough.
    save_manager : SaveManager
        Save manager used for the quick-save and quick-load controls.
    assets_dir : Path
        Directory containing ``backgrounds`` and ``sprites`` subdirectories.
    locale : str, optional
        Active locale code.
    on_title : Callable[[], None]
        Callback that returns to the title screen.
    on_ending : Callable[[Scene], None]
        Callback invoked with the final scene when the story ends.
    on_quit : Callable[[], None]
        Callback that exits the application.
    on_locale_change : Callable[[str], None] or None, optional
        Callback invoked when the player selects another language.
    """

    def __init__(
        self,
        manager: SceneManager,
        save_manager: SaveManager,
        assets_dir: Path,
        *,
        locale: str = "en",
        on_title: Callable[[], None],
        on_ending: Callable[[Scene], None],
        on_quit: Callable[[], None],
        on_locale_change: Callable[[str], None] | None = None,
    ) -> None:
        """Initialize the game screen and synchronize its first scene."""
        self._manager = manager
        self._save_manager = save_manager
        self._assets_dir = assets_dir
        self._locale = locale
        self._on_title = on_title
        self._on_ending = on_ending
        self._on_quit = on_quit
        self._on_locale_change = on_locale_change
        self._screen_size = (SCREEN_WIDTH, SCREEN_HEIGHT)

        self._name_font = _load_font(29, bold=True)
        self._hint_font = _load_font(19)
        self._page_font = _load_font(20)
        self._caption_font = _load_font(28, bold=True)
        self._message_font = _load_font(23, bold=True)
        self._choice_heading_font = _load_font(22, bold=True)
        self._choice_font = _load_font(21)
        self._body_fonts = {size: _load_font(size) for size in (25, 23, 21, 19, 17, 15)}
        self._history_title_font = _load_font(40, bold=True)
        self._history_subtitle_font = _load_font(22)
        self._history_name_font = _load_font(23, bold=True)
        self._history_body_font = _load_font(23)
        self._history_choice_font = _load_font(23, bold=True)
        self._history_scene_font = _load_font(24, bold=True)
        self._history_hint_font = _load_font(19)
        self._pause_title_font = _load_font(44, bold=True)
        self._pause_label_font = _load_font(22, bold=True)

        self._stage = CharacterStage(manager.story, assets_dir / "sprites", self._screen_size)
        self._background_cache: dict[tuple[str, RGB], pygame.Surface] = {}
        self._background = _build_backdrop(
            self._screen_size,
            (8, 14, 34),
            (24, 42, 76),
            seed=5,
        )
        self._book_base = _build_book_base(self._screen_size)
        self._scene_canvas = pygame.Surface(self._screen_size)
        self._illustration: pygame.Surface | None = None
        self._art_dirty = True
        self._scene_id: str | None = None
        self._line_signature: tuple[int, str | None, str | None] | None = None
        self._choice_signature: tuple[str, ...] = ()
        self._choice_widgets: list[_BookChoice] = []
        self._choices_block_top = _RIGHT_CONTENT_BOTTOM
        self._page_number = 1
        self._message = ""
        self._message_timer = 0.0
        self._ending_sent = False
        self._pause_open = False
        self._history_open = False
        self._history_scroll = 0.0
        self._history_content_height = 0.0
        self._history_ops: list[_HistoryDrawOp] = []
        self._history_view_rect = pygame.Rect(130, 166, 1020, 458)
        self._history_scrollbar_rect = pygame.Rect(
            self._history_view_rect.right + 4,
            self._history_view_rect.top,
            8,
            self._history_view_rect.height,
        )
        self._history_dragging = False

        top_y = 7
        top_height = 38
        self._save_button = Button(
            ui_text("save", locale),
            pygame.Rect(SCREEN_WIDTH - 172, top_y, 140, top_height),
            self._save_game,
            font_size=22,
            accent=COLOR_ACCENT,
        )
        self._title_button = Button(
            ui_text("title", locale),
            pygame.Rect(SCREEN_WIDTH - 326, top_y, 140, top_height),
            self._on_title,
            font_size=22,
            accent=COLOR_SLATE,
        )
        self._top_buttons = [self._save_button, self._title_button]
        self._history_up_button = Button(
            ui_text("scroll_up", locale),
            pygame.Rect(112, 642, 80, 34),
            lambda: self._scroll_history(-self._history_view_rect.height * 0.8),
            font_size=20,
            accent=COLOR_SLATE,
        )
        self._history_down_button = Button(
            ui_text("scroll_down", locale),
            pygame.Rect(198, 642, 80, 34),
            lambda: self._scroll_history(self._history_view_rect.height * 0.8),
            font_size=20,
            accent=COLOR_SLATE,
        )
        self._history_buttons = [self._history_up_button, self._history_down_button]
        self._pause_buttons: list[Button] = []
        self._pause_language_buttons: list[Button] = []
        self._build_pause_buttons()
        self._sync_scene(force=True)

    def _build_dialogue_panel(self) -> pygame.Surface:
        """Retained helper returning an empty transparent layering surface.

        Returns
        -------
        pygame.Surface
            Small transparent surface.
        """
        return pygame.Surface((1, 1), pygame.SRCALPHA)

    def _get_background(self, scene: Scene) -> pygame.Surface:
        """Load or generate the backdrop for a scene.

        Parameters
        ----------
        scene : Scene
            Scene whose background image or tint should be used.

        Returns
        -------
        pygame.Surface
            Cached background surface sized for the window.
        """
        key = (scene.background or "", scene.tint)
        cached = self._background_cache.get(key)
        if cached is not None:
            return cached

        background: pygame.Surface | None = None
        if scene.background is not None:
            path = self._assets_dir / "backgrounds" / scene.background
            if path.is_file():
                try:
                    image = pygame.image.load(str(path))
                    if pygame.display.get_surface() is not None:
                        image = image.convert()
                    background = pygame.transform.smoothscale(image, self._screen_size)
                except (OSError, pygame.error):
                    background = None
        if background is None:
            seed = sum(scene.tint) + len(key[0]) * 17
            background = _build_backdrop(
                self._screen_size,
                _shade(scene.tint, 0.42),
                _shade(scene.tint, 1.45),
                seed=seed,
                horizon=0.7,
            )
        self._background_cache[key] = background
        return background

    def _sync_scene(self, *, force: bool = False) -> None:
        """Synchronize rendered state with the scene manager.

        Parameters
        ----------
        force : bool, optional
            Reload the scene even when its identifier has not changed. Used
            after restoring a save or selecting a self-looping choice.
        """
        scene = self._manager.current_scene
        if scene is None:
            return
        if force or self._scene_id != scene.id:
            if self._scene_id is not None:
                self._page_number += 1
            self._scene_id = scene.id
            self._stage.load_scene(scene)
            self._background = self._get_background(scene)
            self._line_signature = None
            self._choice_signature = ()
            self._rebuild_choice_widgets(())
            self._art_dirty = True

        line = self._manager.dialogue.current_line
        speaker = None if line is None else line.speaker
        expression = None if line is None else line.expression
        line_signature = (self._manager.dialogue.line_index, speaker, expression)
        if line_signature != self._line_signature:
            self._line_signature = line_signature
            self._stage.set_dialogue_expression(speaker, expression)
            self._art_dirty = True

        available = self._manager.choices.available if self._manager.is_waiting_for_choice else ()
        choice_signature = tuple(choice.text_for(self._locale) for choice in available)
        if choice_signature != self._choice_signature:
            self._choice_signature = choice_signature
            self._rebuild_choice_widgets(available)

    def _refresh_illustration(self) -> None:
        """Render the current scene art and cache the scaled page plate."""
        if not self._art_dirty and self._illustration is not None:
            return
        self._scene_canvas.blit(self._background, (0, 0))
        self._stage.draw(self._scene_canvas)
        self._illustration = pygame.transform.smoothscale(
            self._scene_canvas,
            _native_size(_ILLUSTRATION_RECT.size),
        )
        self._art_dirty = False

    def _display_line(self) -> tuple[str, str | None, str | None]:
        """Return visible text, speaker, and expression for the current line.

        Returns
        -------
        tuple[str, str or None, str or None]
            Text to display, speaker identifier, and expression override.
        """
        dialogue = self._manager.dialogue
        line = dialogue.current_line
        if line is not None:
            return dialogue.visible_text, line.speaker, line.expression
        if self._manager.is_waiting_for_choice and dialogue.lines:
            last = dialogue.lines[-1]
            return last.text_for(self._locale), last.speaker, last.expression
        scene = self._manager.current_scene
        if scene is not None:
            visible = scene.visible_lines(self._manager.state.flags)
            if visible:
                last = visible[-1]
                return last.text_for(self._locale), last.speaker, last.expression
        return "", None, None

    def _rebuild_choice_widgets(self, choices: Sequence[Choice]) -> None:
        """Create choice widgets anchored to the bottom of the right page.

        Parameters
        ----------
        choices : Sequence[Choice]
            Choices to present, in display order.
        """
        self._choice_widgets.clear()
        count = len(choices)
        if count == 0:
            self._choices_block_top = _RIGHT_CONTENT_BOTTOM
            return
        width = _RIGHT_CONTENT_WIDTH
        gap = 8
        blocks: list[tuple[str, pygame.Rect]] = []
        y = 0
        for index, choice in enumerate(choices):
            label = f"{index + 1}. {choice.text_for(self._locale)}"
            lines = wrap_text(label, self._choice_font, width - 34)
            line_height = self._choice_font.get_linesize() + 1
            height = max(42, len(lines) * line_height + 16)
            blocks.append((label, pygame.Rect(0, y, width, height)))
            y += height + gap
        total_height = 32 + y - gap
        block_top = _RIGHT_CONTENT_BOTTOM - total_height
        self._choices_block_top = block_top
        for index, (label, rel_rect) in enumerate(blocks):
            rect = pygame.Rect(
                _RIGHT_CONTENT_LEFT,
                block_top + 32 + rel_rect.top,
                rel_rect.width,
                rel_rect.height,
            )
            self._choice_widgets.append(
                _BookChoice(
                    label,
                    rect,
                    partial(self._select_choice, index),
                    self._choice_font,
                )
            )

    def _show_message(self, message: str, duration: float = 3.0) -> None:
        """Show a temporary status message near the top of the screen.

        Parameters
        ----------
        message : str
            Message text.
        duration : float, optional
            Seconds the message remains visible.
        """
        self._message = message
        self._message_timer = duration

    def _advance(self) -> None:
        """Advance dialogue and refresh the rendered scene state."""
        if self._manager.is_waiting_for_choice or self._manager.is_ending:
            return
        self._manager.advance_dialogue()
        self._sync_scene()

    def _select_choice(self, index: int) -> None:
        """Select a visible choice and reload the resulting scene.

        Parameters
        ----------
        index : int
            Zero-based index of the selected choice.
        """
        try:
            self._manager.select_choice(index)
        except ChoiceError as exc:
            self._show_message(str(exc))
            return
        self._sync_scene(force=True)

    def _save_game(self) -> None:
        """Quick-save the current progress to the default slot."""
        try:
            snapshot = self._manager.snapshot()
            self._save_manager.save(_QUICK_SAVE_SLOT, snapshot)
        except (GameStateError, SaveError) as exc:
            self._show_message(ui_text("save_failed", self._locale, error=exc))
            return
        self._show_message(ui_text("saved", self._locale, slot=_QUICK_SAVE_SLOT))

    def _load_game(self) -> None:
        """Quick-load the default slot and refresh the scene."""
        try:
            snapshot = self._save_manager.load(_QUICK_SAVE_SLOT)
        except SaveError as exc:
            self._show_message(ui_text("load_failed", self._locale, error=exc))
            return
        if snapshot is None:
            self._show_message(ui_text("no_save", self._locale))
            return
        try:
            self._manager.restore(snapshot)
        except (GameStateError, StoryError) as exc:
            self._show_message(ui_text("load_failed", self._locale, error=exc))
            return
        self._ending_sent = False
        self._sync_scene(force=True)
        self._show_message(ui_text("loaded", self._locale, slot=_QUICK_SAVE_SLOT))

    def _history_max_scroll(self) -> float:
        """Return the largest valid history scroll offset.

        Returns
        -------
        float
            Maximum scroll offset in pixels.
        """
        view_height = self._history_view_rect.height
        return max(0.0, self._history_content_height - view_height)

    def _build_pause_buttons(self) -> None:
        """Create or rebuild the localized pause-menu buttons."""
        center_x = _PAUSE_RECT.centerx
        button_width = 340
        button_height = 44
        gap = 10
        start_y = _PAUSE_RECT.top + 100
        self._pause_buttons = [
            Button(
                ui_text("resume", self._locale),
                pygame.Rect(
                    center_x - button_width // 2,
                    start_y,
                    button_width,
                    button_height,
                ),
                self._close_pause,
                font_size=25,
                accent=COLOR_ACCENT,
            ),
            Button(
                ui_text("history", self._locale),
                pygame.Rect(
                    center_x - button_width // 2,
                    start_y + button_height + gap,
                    button_width,
                    button_height,
                ),
                self._open_history_from_pause,
                font_size=25,
                accent=COLOR_GOLD,
            ),
            Button(
                ui_text("save", self._locale),
                pygame.Rect(
                    center_x - button_width // 2,
                    start_y + 2 * (button_height + gap),
                    button_width,
                    button_height,
                ),
                self._save_game,
                font_size=25,
                accent=COLOR_ACCENT,
            ),
            Button(
                ui_text("title", self._locale),
                pygame.Rect(
                    center_x - button_width // 2,
                    start_y + 3 * (button_height + gap),
                    button_width,
                    button_height,
                ),
                self._on_title,
                font_size=25,
                accent=COLOR_SLATE,
            ),
            Button(
                ui_text("quit", self._locale),
                pygame.Rect(
                    center_x - button_width // 2,
                    start_y + 4 * (button_height + gap),
                    button_width,
                    button_height,
                ),
                self._on_quit,
                font_size=25,
                accent=COLOR_SLATE,
            ),
        ]
        language_y = _PAUSE_RECT.top + 398
        language_width = 150
        language_gap = 18
        total_width = language_width * 2 + language_gap
        left_x = center_x - total_width // 2
        self._pause_language_buttons = []
        for index, code in enumerate(SUPPORTED_LOCALES):
            key = "english" if code == "en" else "french"
            self._pause_language_buttons.append(
                Button(
                    ui_text(key, self._locale),
                    pygame.Rect(
                        left_x + index * (language_width + language_gap),
                        language_y,
                        language_width,
                        40,
                    ),
                    partial(self._request_locale, code),
                    font_size=23,
                    accent=COLOR_GOLD if code == self._locale else COLOR_SLATE,
                )
            )

    def _close_pause(self) -> None:
        """Close the pause menu and any history overlay opened from it."""
        self._pause_open = False
        self._history_open = False
        self._history_dragging = False

    def _toggle_pause(self) -> None:
        """Open or close the pause menu."""
        if self._pause_open:
            self._close_pause()
            return
        self._history_open = False
        self._history_dragging = False
        self._pause_open = True

    def _open_history_from_pause(self) -> None:
        """Open the history overlay while leaving the pause menu behind it."""
        self._history_open = True
        self._history_dragging = False
        self._build_history_layout()
        self._history_scroll = self._history_max_scroll()

    def _request_locale(self, locale: str) -> None:
        """Request a live language change while the game is paused.

        Parameters
        ----------
        locale : str
            Requested locale code.
        """
        if locale == self._locale:
            return
        if self._on_locale_change is not None:
            self._on_locale_change(locale)
        else:
            self.apply_locale(locale)

    def apply_locale(self, locale: str) -> None:
        """Apply a new locale to the active game screen and pause menu.

        Parameters
        ----------
        locale : str
            New locale code.
        """
        self._locale = locale
        self._manager.dialogue.set_locale(locale)
        self._save_button.label = ui_text("save", locale)
        self._title_button.label = ui_text("title", locale)
        self._history_up_button.label = ui_text("scroll_up", locale)
        self._history_down_button.label = ui_text("scroll_down", locale)
        self._build_pause_buttons()
        self._choice_signature = ()
        if self._history_open:
            self._build_history_layout()
            self._history_scroll = min(self._history_scroll, self._history_max_scroll())
        self._sync_scene()

    def _scroll_history(self, delta: float) -> None:
        """Scroll the history overlay by a pixel delta.

        Parameters
        ----------
        delta : float
            Positive values scroll toward earlier content.
        """
        max_scroll = self._history_max_scroll()
        self._history_scroll = max(0.0, min(max_scroll, self._history_scroll + delta))

    def _scroll_history_to(self, scroll: float) -> None:
        """Set the history scroll offset, clamped to the valid range.

        Parameters
        ----------
        scroll : float
            Requested scroll offset in pixels.
        """
        self._history_scroll = max(0.0, min(self._history_max_scroll(), scroll))

    def _scroll_history_from_y(self, y: int) -> None:
        """Set the history scroll offset from a vertical mouse position.

        Parameters
        ----------
        y : int
            Mouse y coordinate in window pixels.
        """
        max_scroll = self._history_max_scroll()
        if max_scroll <= 0:
            return
        view = self._history_view_rect
        ratio = (y - view.top) / max(1, view.height)
        self._history_scroll = max(0.0, min(max_scroll, max_scroll * ratio))

    def _history_scrollbar_hit(self, position: tuple[int, int]) -> bool:
        """Return whether a point falls on the history scrollbar face.

        Parameters
        ----------
        position : tuple[int, int]
            Pointer coordinates in window pixels.

        Returns
        -------
        bool
            ``True`` when the scrollbar is active and the point is on it.
        """
        if self._history_max_scroll() <= 0:
            return False
        track = self._history_scrollbar_rect
        hit_rect = pygame.Rect(track.left - 8, track.top, track.width + 16, track.height)
        return hit_rect.collidepoint(position)

    def _history_speaker_name(self, speaker: str | None) -> tuple[str, RGB]:
        """Resolve a history speaker label and color.

        Parameters
        ----------
        speaker : str or None
            Speaker identifier, or ``None`` for narration.

        Returns
        -------
        tuple[str, tuple[int, int, int]]
            Display name and readable accent color.
        """
        if speaker is None:
            return ui_text("narration", self._locale), COLOR_GOLD_DARK
        profile = self._manager.story.get_character(speaker)
        if profile is None:
            return speaker, COLOR_INK_SOFT
        return profile.display_name(self._locale), _readable_accent(profile.color)

    def _build_history_layout(self) -> None:
        """Measure and prepare drawing commands for the history transcript."""
        ops: list[_HistoryDrawOp] = []
        width = self._history_view_rect.width - 28
        cursor = 0
        last_scene: str | None = None
        for entry in self._manager.history:
            if entry.scene_id is not None and entry.scene_id != last_scene:
                last_scene = entry.scene_id
                scene_height = 22
                ops.append(
                    _HistoryDrawOp(
                        kind="scene",
                        offset=cursor,
                        lines=(),
                        height=scene_height,
                    )
                )
                cursor += scene_height
            if entry.kind == "choice":
                label = ui_text("choice_label", self._locale)
                text = f"{label}: {entry.text_for(self._locale)}"
                lines = wrap_text(text, self._history_choice_font, width - 26)
                line_height = self._history_choice_font.get_linesize() + 3
                height = len(lines) * line_height + 18
                ops.append(
                    _HistoryDrawOp(
                        kind="choice",
                        offset=cursor,
                        lines=tuple(lines),
                        height=height,
                    )
                )
                cursor += height + 8
            else:
                name, color = self._history_speaker_name(entry.speaker)
                lines = wrap_text(entry.text_for(self._locale), self._history_body_font, width)
                line_height = self._history_body_font.get_linesize() + 3
                name_height = self._history_name_font.get_linesize() + 1
                height = name_height + len(lines) * line_height + 8
                ops.append(
                    _HistoryDrawOp(
                        kind="line",
                        offset=cursor,
                        lines=tuple(lines),
                        height=height,
                        name=name,
                        color=color,
                    )
                )
                cursor += height
        self._history_ops = ops
        self._history_content_height = float(max(0, cursor))

    def _handle_key(self, key: int) -> None:
        """Handle a key press.

        Parameters
        ----------
        key : int
            Pygame key constant.
        """
        if self._history_open:
            if key == pygame.K_ESCAPE:
                self._history_open = False
                self._history_dragging = False
            elif key in (pygame.K_UP, pygame.K_k):
                self._scroll_history(-60.0)
            elif key in (pygame.K_DOWN, pygame.K_j):
                self._scroll_history(60.0)
            elif key == pygame.K_PAGEUP:
                self._scroll_history(-self._history_view_rect.height * 0.8)
            elif key == pygame.K_PAGEDOWN:
                self._scroll_history(self._history_view_rect.height * 0.8)
            elif key == pygame.K_HOME:
                self._history_scroll = 0.0
            elif key == pygame.K_END:
                self._scroll_history(self._history_content_height)
            return
        if self._pause_open:
            if key == pygame.K_ESCAPE:
                self._close_pause()
            return
        if key == pygame.K_ESCAPE:
            self._toggle_pause()
            return
        if key == pygame.K_s:
            self._save_game()
            return
        if key == pygame.K_l:
            self._load_game()
            return
        if self._manager.is_waiting_for_choice:
            choice_index = _CHOICE_KEYS.get(key)
            if choice_index is not None and choice_index < len(self._manager.choices.available):
                self._select_choice(choice_index)
            return
        if key in (pygame.K_SPACE, pygame.K_RETURN):
            self._advance()

    def _handle_click(self, position: tuple[int, int]) -> None:
        """Handle a primary mouse click.

        Parameters
        ----------
        position : tuple[int, int]
            Click coordinates in window pixels.
        """
        if self._history_open:
            for button in self._history_buttons:
                if button.click(position):
                    return
            if self._history_scrollbar_hit(position):
                self._history_dragging = True
                self._scroll_history_from_y(position[1])
            return
        if self._pause_open:
            for button in (*self._pause_buttons, *self._pause_language_buttons):
                if button.click(position):
                    return
            return
        for button in self._top_buttons:
            if button.click(position):
                return
        for widget in tuple(self._choice_widgets):
            if widget.click(position):
                return
        if not self._manager.is_waiting_for_choice:
            self._advance()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a pygame event for the game screen.

        Parameters
        ----------
        event : pygame.event.Event
            Event to process.
        """
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
            return
        if event.type == pygame.MOUSEWHEEL and self._history_open:
            self._scroll_history(-event.y * 52.0)
            return
        if event.type == pygame.MOUSEMOTION:
            if self._history_open:
                for button in self._history_buttons:
                    button.update_hover(event.pos)
                if self._history_dragging:
                    self._scroll_history_from_y(event.pos[1])
                return
            if self._pause_open:
                for button in (*self._pause_buttons, *self._pause_language_buttons):
                    button.update_hover(event.pos)
                return
            for button in self._top_buttons:
                button.update_hover(event.pos)
            for widget in self._choice_widgets:
                widget.update_hover(event.pos)
            return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._history_dragging = False
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)

    def update(self, delta_time: float) -> None:
        """Advance gameplay, update UI timers, and detect the ending.

        Parameters
        ----------
        delta_time : float
            Elapsed time in seconds since the previous frame.
        """
        self._manager.update(delta_time)
        if self._message_timer > 0.0:
            self._message_timer = max(0.0, self._message_timer - delta_time)
        self._sync_scene()
        scene = self._manager.current_scene
        if self._manager.is_ending and scene is not None and not self._ending_sent:
            self._ending_sent = True
            self._on_ending(scene)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the active scene, book pages, and history overlay.

        Parameters
        ----------
        surface : pygame.Surface
            Target display surface.
        """
        surface.blit(self._book_base, (0, 0))
        scene = self._manager.current_scene
        if scene is None:
            return
        self._draw_left_page(surface, scene)
        self._draw_dialogue(surface, scene)
        self._draw_choices(surface)
        draw_text(
            surface,
            ui_text("history_short_hint", self._locale),
            self._hint_font,
            COLOR_INK_SOFT,
            (_RIGHT_PAGE_RECT.left + 40, _RIGHT_PAGE_RECT.bottom - 34),
            anchor="bottomleft",
        )
        for button in self._top_buttons:
            button.draw(surface)
        self._draw_message(surface)
        if self._pause_open:
            self._draw_pause(surface)
        if self._history_open:
            self._draw_history(surface)

    def _draw_left_page(self, surface: pygame.Surface, scene: Scene) -> None:
        """Draw the story title, framed illustration, and page number.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        scene : Scene
            Active scene.
        """
        center_x = _LEFT_PAGE_RECT.centerx
        title = self._manager.story.title_for(self._locale)
        draw_text(
            surface,
            title,
            self._caption_font,
            COLOR_INK_SOFT,
            (center_x, _LEFT_PAGE_RECT.top + 20),
            anchor="midtop",
        )
        _draw_ornament(surface, center_x, _LEFT_PAGE_RECT.top + 74, 220, COLOR_GOLD_DARK)

        draw.rect(surface, (98, 76, 52), _ILLUSTRATION_RECT.inflate(12, 12), border_radius=4)
        draw.rect(
            surface,
            COLOR_PARCHMENT_DARK,
            _ILLUSTRATION_RECT.inflate(6, 6),
            border_radius=2,
        )
        self._refresh_illustration()
        if self._illustration is not None:
            surface.blit(self._illustration, _ILLUSTRATION_RECT.topleft)
        draw.rect(surface, (64, 44, 30), _ILLUSTRATION_RECT, width=2)

        del scene
        _draw_ornament(surface, center_x, _ILLUSTRATION_RECT.bottom + 52, 180, COLOR_GOLD_DARK)
        draw_text(
            surface,
            ui_text("page", self._locale, page=self._page_number),
            self._page_font,
            COLOR_INK_SOFT,
            (center_x, _LEFT_PAGE_RECT.bottom - 34),
            anchor="center",
        )

    def _choose_body_layout(
        self,
        text: str,
        max_height: int,
    ) -> tuple[pygame.font.Font, list[str], int]:
        """Choose the largest body font whose wrapped text fits the page area.

        Parameters
        ----------
        text : str
            Text to display.
        max_height : int
            Available vertical space in pixels.

        Returns
        -------
        tuple[pygame.font.Font, list[str], int]
            Selected font, wrapped lines, and line height.
        """
        chosen_font = self._body_fonts[15]
        chosen_lines = wrap_text(text, chosen_font, _RIGHT_CONTENT_WIDTH)
        chosen_height = chosen_font.get_linesize() + 1
        for size in (25, 23, 21, 19, 17, 15):
            font = self._body_fonts[size]
            lines = wrap_text(text, font, _RIGHT_CONTENT_WIDTH)
            line_height = font.get_linesize() + 1
            if len(lines) * line_height <= max_height:
                return font, lines, line_height
        return chosen_font, chosen_lines, chosen_height

    def _draw_dialogue(self, surface: pygame.Surface, scene: Scene) -> None:
        """Draw the speaker label and wrapped dialogue on the right page.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        scene : Scene
            Active scene, used for fallback dialogue state.
        """
        del scene
        left = _RIGHT_CONTENT_LEFT
        top = _RIGHT_CONTENT_TOP
        body_text, speaker, _ = self._display_line()
        if not body_text and not speaker:
            return
        if speaker is None:
            speaker_name = ui_text("narration", self._locale)
            speaker_color = COLOR_GOLD_DARK
        else:
            profile = self._manager.story.get_character(speaker)
            if profile is None:
                speaker_name = speaker
                speaker_color = COLOR_INK_SOFT
            else:
                speaker_name = profile.display_name(self._locale)
                speaker_color = _readable_accent(profile.color)

        draw.rect(surface, speaker_color, pygame.Rect(left, top - 2, 6, 28), border_radius=3)
        draw_text(
            surface,
            speaker_name,
            self._name_font,
            speaker_color,
            (left + 18, top + 13),
            anchor="midleft",
        )

        body_top = top + 42
        max_height = max(80, self._choices_block_top - 22 - body_top)
        body_color = COLOR_INK if speaker is not None else COLOR_INK_SOFT
        font, lines, line_height = self._choose_body_layout(body_text, max_height)
        y = body_top
        for line in lines:
            draw_text(surface, line, font, body_color, (left, y), anchor="topleft")
            y += line_height

        if (
            not self._manager.is_waiting_for_choice
            and self._manager.dialogue.is_line_complete
            and self._manager.dialogue.current_line is not None
        ):
            draw_text(
                surface,
                ui_text("continue_hint", self._locale),
                self._hint_font,
                COLOR_GOLD_DARK,
                (_RIGHT_PAGE_RECT.right - 44, _RIGHT_PAGE_RECT.bottom - 34),
                anchor="bottomright",
            )

    def _draw_choices(self, surface: pygame.Surface) -> None:
        """Draw the choice heading and parchment choice options.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        if not self._choice_widgets:
            return
        heading_y = self._choices_block_top + 2
        draw_text(
            surface,
            ui_text("choice_prompt", self._locale),
            self._choice_heading_font,
            COLOR_GOLD_DARK,
            (_RIGHT_CONTENT_LEFT, heading_y),
            anchor="topleft",
        )
        for widget in self._choice_widgets:
            widget.draw(surface)

    def _draw_message(self, surface: pygame.Surface) -> None:
        """Draw the temporary status message when active.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        if not self._message or self._message_timer <= 0.0:
            return
        if self._history_open or self._pause_open:
            return
        center_x = SCREEN_WIDTH // 2
        draw_text(
            surface,
            self._message,
            self._message_font,
            COLOR_SHADOW,
            (center_x + 2, 57),
            anchor="center",
        )
        draw_text(
            surface,
            self._message,
            self._message_font,
            COLOR_GOLD,
            (center_x, 55),
            anchor="center",
        )

    def _draw_pause(self, surface: pygame.Surface) -> None:
        """Draw the pause menu with resume, history, save, title, quit, and language options.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        overlay = _Canvas((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 8, 176))
        surface.blit(overlay, (0, 0))

        card = _PAUSE_RECT
        draw.rect(surface, (10, 7, 6), card.move(8, 10), border_radius=20)
        draw.rect(surface, COLOR_PARCHMENT, card, border_radius=16)
        draw.rect(surface, COLOR_LEATHER_DARK, card, width=4, border_radius=16)
        draw.rect(
            surface,
            COLOR_GOLD_DARK,
            card.inflate(-22, -22),
            width=2,
            border_radius=12,
        )

        center_x = card.centerx
        draw_text(
            surface,
            ui_text("pause_title", self._locale),
            self._pause_title_font,
            COLOR_INK,
            (center_x, card.top + 50),
            anchor="center",
        )
        _draw_ornament(surface, center_x, card.top + 88, 260, COLOR_GOLD_DARK)

        for button in self._pause_buttons:
            button.draw(surface)
        draw_text(
            surface,
            ui_text("language", self._locale),
            self._pause_label_font,
            COLOR_INK_SOFT,
            (center_x, card.top + 382),
            anchor="center",
        )
        for button in self._pause_language_buttons:
            button.draw(surface)

        if self._message and self._message_timer > 0.0:
            draw_text(
                surface,
                self._message,
                self._message_font,
                COLOR_GOLD_DARK,
                (center_x, card.top + 466),
                anchor="center",
            )
        draw_text(
            surface,
            ui_text("pause_hint", self._locale),
            self._history_hint_font,
            COLOR_INK_SOFT,
            (center_x, card.top + 510),
            anchor="center",
        )

    def _draw_history(self, surface: pygame.Surface) -> None:
        """Draw the scrollable history of previous lines and decisions.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        """
        overlay = _Canvas((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 8, 196))
        surface.blit(overlay, (0, 0))

        page_rect = pygame.Rect(74, 36, 1132, 648)
        draw.rect(surface, (10, 7, 6), page_rect.move(8, 10), border_radius=20)
        draw.rect(surface, COLOR_PARCHMENT, page_rect, border_radius=16)
        draw.rect(surface, COLOR_LEATHER_DARK, page_rect, width=4, border_radius=16)
        draw.rect(surface, COLOR_GOLD_DARK, page_rect.inflate(-22, -22), width=2, border_radius=12)

        center_x = SCREEN_WIDTH // 2
        draw_text(
            surface,
            ui_text("history", self._locale),
            self._history_title_font,
            COLOR_INK,
            (center_x, 78),
            anchor="center",
        )
        draw_text(
            surface,
            ui_text("history_subtitle", self._locale),
            self._history_subtitle_font,
            COLOR_INK_SOFT,
            (center_x, 114),
            anchor="center",
        )
        _draw_ornament(surface, center_x, 138, 320, COLOR_GOLD_DARK)

        view = self._history_view_rect
        if not self._history_ops:
            draw_text(
                surface,
                ui_text("history_empty", self._locale),
                self._history_body_font,
                COLOR_INK_SOFT,
                (center_x, view.centery),
                anchor="center",
            )
        else:
            previous_clip = surface.get_clip()
            surface.set_clip(view)
            for op in self._history_ops:
                y = view.top - int(self._history_scroll) + op.offset
                if y + op.height < view.top or y > view.bottom:
                    continue
                if op.kind == "scene":
                    _draw_ornament(
                        surface,
                        view.centerx,
                        y + op.height // 2,
                        240,
                        (188, 162, 122),
                    )
                elif op.kind == "choice":
                    box = pygame.Rect(view.left + 8, y, view.width - 16, op.height)
                    draw.rect(surface, (222, 202, 162), box, border_radius=8)
                    draw.rect(surface, COLOR_GOLD_DARK, box, width=2, border_radius=8)
                    bar = pygame.Rect(box.left + 8, box.top + 8, 5, box.height - 16)
                    draw.rect(surface, COLOR_GOLD_DARK, bar, border_radius=2)
                    line_y = box.top + 8
                    for line in op.lines:
                        draw_text(
                            surface,
                            line,
                            self._history_choice_font,
                            COLOR_INK,
                            (box.left + 22, line_y),
                            anchor="topleft",
                        )
                        line_y += self._history_choice_font.get_linesize() + 3
                else:
                    draw_text(
                        surface,
                        op.name,
                        self._history_name_font,
                        op.color,
                        (view.left + 14, y),
                        anchor="topleft",
                    )
                    line_y = y + self._history_name_font.get_linesize() + 1
                    for line in op.lines:
                        draw_text(
                            surface,
                            line,
                            self._history_body_font,
                            COLOR_INK,
                            (view.left + 14, line_y),
                            anchor="topleft",
                        )
                        line_y += self._history_body_font.get_linesize() + 3
            surface.set_clip(previous_clip)

            max_scroll = self._history_max_scroll()
            if max_scroll > 0:
                track = self._history_scrollbar_rect
                draw.rect(surface, (200, 180, 146), track, border_radius=4)
                thumb_height = max(
                    34, int(view.height * view.height / self._history_content_height)
                )
                thumb_y = view.top + int(
                    (view.height - thumb_height) * (self._history_scroll / max_scroll)
                )
                thumb = pygame.Rect(track.left, thumb_y, track.width, thumb_height)
                thumb_color = COLOR_GOLD if self._history_dragging else COLOR_GOLD_DARK
                draw.rect(surface, thumb_color, thumb, border_radius=4)

        max_scroll = self._history_max_scroll()
        for button in self._history_buttons:
            button.set_enabled(max_scroll > 0)
            button.draw(surface)
        draw_text(
            surface,
            ui_text("history_hint", self._locale),
            self._history_hint_font,
            COLOR_INK_SOFT,
            (center_x, 660),
            anchor="center",
        )


class EndingScreen:
    """Show the reached ending and replay navigation.

    Parameters
    ----------
    story : Story
        Story metadata displayed on the ending card.
    ending_scene : Scene
        Final scene whose ``ending_title`` is shown.
    locale : str, optional
        Active locale code.
    on_play_again : Callable[[], None]
        Callback that starts a new playthrough.
    on_title : Callable[[], None]
        Callback that returns to the title screen.
    on_quit : Callable[[], None]
        Callback that exits the application.
    """

    def __init__(
        self,
        story: Story,
        ending_scene: Scene,
        *,
        locale: str = "en",
        on_play_again: Callable[[], None],
        on_title: Callable[[], None],
        on_quit: Callable[[], None],
    ) -> None:
        """Initialize the ending screen, backdrop, and buttons."""
        self._story = story
        self._ending_scene = ending_scene
        self._locale = locale
        self._on_play_again = on_play_again
        self._on_title = on_title
        self._on_quit = on_quit
        self._overline_font = _load_font(27, bold=True)
        self._ending_font = _load_font(58, bold=True)
        self._story_font = _load_font(30)
        self._body_font = _load_font(27)
        self._hint_font = _load_font(20)
        self._backdrop = _build_ending_backdrop((SCREEN_WIDTH, SCREEN_HEIGHT))
        page_rect = pygame.Rect(150, 34, 980, 650)
        self._page_base = _Canvas((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        draw.rect(self._page_base, (10, 6, 6, 180), page_rect.move(6, 8), border_radius=18)
        draw.rect(self._page_base, (*COLOR_PARCHMENT, 255), page_rect, border_radius=14)
        draw.rect(self._page_base, COLOR_LEATHER_DARK, page_rect, width=4, border_radius=14)
        draw.rect(
            self._page_base,
            COLOR_GOLD_DARK,
            page_rect.inflate(-24, -24),
            width=2,
            border_radius=10,
        )

        center_x = SCREEN_WIDTH // 2
        button_width = 340
        button_height = 54
        gap = 12
        start_y = 430
        self._play_again_button = Button(
            ui_text("play_again", locale),
            pygame.Rect(center_x - button_width // 2, start_y, button_width, button_height),
            self._on_play_again,
            font_size=29,
            accent=COLOR_GOLD,
        )
        self._title_button = Button(
            ui_text("title_screen", locale),
            pygame.Rect(
                center_x - button_width // 2,
                start_y + button_height + gap,
                button_width,
                button_height,
            ),
            self._on_title,
            font_size=29,
            accent=COLOR_SLATE,
        )
        self._quit_button = Button(
            ui_text("quit", locale),
            pygame.Rect(
                center_x - button_width // 2,
                start_y + 2 * (button_height + gap),
                button_width,
                button_height,
            ),
            self._on_quit,
            font_size=29,
            accent=COLOR_SLATE,
        )
        self._buttons = [self._play_again_button, self._title_button, self._quit_button]

    @property
    def buttons(self) -> tuple[Button, ...]:
        """Return the ending screen buttons in display order.

        Returns
        -------
        tuple[Button, ...]
            Play Again, Title Screen, and Quit buttons.
        """
        return tuple(self._buttons)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a pygame event for the ending screen.

        Parameters
        ----------
        event : pygame.event.Event
            Event to process.
        """
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._on_play_again()
            elif event.key == pygame.K_ESCAPE:
                self._on_title()
            elif event.key == pygame.K_q:
                self._on_quit()
            return
        if event.type == pygame.MOUSEMOTION:
            for button in self._buttons:
                button.update_hover(event.pos)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self._buttons:
                if button.click(event.pos):
                    return

    def update(self, delta_time: float) -> None:
        """Update the ending screen.

        Parameters
        ----------
        delta_time : float
            Elapsed time in seconds since the previous frame. The ending
            screen is static, so the value is intentionally unused.
        """
        _ = delta_time

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the ending card.

        Parameters
        ----------
        surface : pygame.Surface
            Target display surface.
        """
        surface.blit(self._backdrop, (0, 0))
        surface.blit(self._page_base, (0, 0))
        center_x = SCREEN_WIDTH // 2

        draw_text(
            surface,
            ui_text("the_end", self._locale),
            self._overline_font,
            COLOR_GOLD_DARK,
            (center_x, 104),
            anchor="center",
        )
        title_bottom = _draw_centered_block(
            surface,
            self._ending_scene.ending_title_for(self._locale),
            self._ending_font,
            COLOR_INK,
            center_x,
            140,
            860,
        )
        story_top = max(238, title_bottom + 14)
        draw_text(
            surface,
            self._story.title_for(self._locale),
            self._story_font,
            COLOR_INK_SOFT,
            (center_x, story_top),
            anchor="midtop",
        )
        _draw_ornament(surface, center_x, story_top + 44, 250, COLOR_GOLD_DARK)
        draw_text(
            surface,
            ui_text("thanks", self._locale),
            self._body_font,
            COLOR_INK,
            (center_x, story_top + 88),
            anchor="center",
        )

        for button in self._buttons:
            button.draw(surface)

        draw_text(
            surface,
            ui_text("ending_hint", self._locale),
            self._hint_font,
            COLOR_MUTED,
            (center_x, 698),
            anchor="center",
        )
