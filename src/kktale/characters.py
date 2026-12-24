"""Character sprite loading and placeholder rendering with pygame-ce."""

from pathlib import Path

import pygame

from kktale.game import CharacterPlacement, CharacterProfile, Scene, Story

__all__ = ["SPRITE_SIZE", "CharacterSprite", "CharacterStage"]

RGB = tuple[int, int, int]

SPRITE_SIZE = (240, 420)
STAGE_POSITION_X: dict[str, float] = {
    "left": 0.22,
    "center": 0.5,
    "right": 0.78,
}
_DARK_OUTLINE = (10, 14, 28)


def _mix(first: RGB, second: RGB, amount: float) -> RGB:
    """Blend two RGB colors linearly.

    Parameters
    ----------
    first : tuple[int, int, int]
        Color at ``amount = 0``.
    second : tuple[int, int, int]
        Color at ``amount = 1``.
    amount : float
        Blend factor, normally between 0 and 1.

    Returns
    -------
    tuple[int, int, int]
        The blended RGB color.
    """
    return (
        int(first[0] + (second[0] - first[0]) * amount),
        int(first[1] + (second[1] - first[1]) * amount),
        int(first[2] + (second[2] - first[2]) * amount),
    )


class CharacterSprite:
    """Render one staged character with an expression.

    A matching image from ``assets/sprites`` is used when available. When the
    image is missing, a stylized placeholder silhouette is drawn instead so
    the demo runs without binary assets.

    Parameters
    ----------
    profile : CharacterProfile
        Character metadata and color palette.
    placement : CharacterPlacement
        Stage position and default expression.
    sprites_dir : Path
        Directory containing sprite images.
    screen_size : tuple[int, int]
        Size of the render target in pixels.
    """

    def __init__(
        self,
        profile: CharacterProfile,
        placement: CharacterPlacement,
        sprites_dir: Path,
        screen_size: tuple[int, int],
    ) -> None:
        """Initialize the sprite and load its initial expression."""
        self._profile = profile
        self._placement = placement
        self._sprites_dir = sprites_dir
        self._screen_size = screen_size
        self._expression = placement.expression
        self._surface = self._load_sprite()

    @property
    def profile(self) -> CharacterProfile:
        """Return the character profile being rendered.

        Returns
        -------
        CharacterProfile
            Profile metadata for this sprite.
        """
        return self._profile

    @property
    def expression(self) -> str:
        """Return the current expression name.

        Returns
        -------
        str
            Name of the active expression.
        """
        return self._expression

    def set_expression(self, expression: str) -> None:
        """Change the displayed expression.

        Parameters
        ----------
        expression : str
            New expression name. Unknown expressions fall back to the
            character's neutral sprite or placeholder styling.
        """
        if expression == self._expression:
            return
        self._expression = expression
        self._surface = self._load_sprite()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the sprite or placeholder at its configured stage position.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface to draw onto.
        """
        center_x = round(self._screen_size[0] * STAGE_POSITION_X[self._placement.position])
        bottom_y = self._screen_size[1]
        if self._surface is not None:
            rect = self._surface.get_rect(midbottom=(center_x, bottom_y))
            surface.blit(self._surface, rect)
            return
        self._draw_shadow(surface, center_x, bottom_y)
        self._draw_placeholder(surface, center_x, bottom_y)

    def _load_sprite(self) -> pygame.Surface | None:
        """Load and scale the image for the current expression.

        Returns
        -------
        pygame.Surface or None
            The loaded surface, or ``None`` if the image is unavailable or
            cannot be loaded.
        """
        filename = self._profile.sprite_for(self._expression)
        if filename is None:
            return None
        path = self._sprites_dir / filename
        if not path.is_file():
            return None
        try:
            image = pygame.image.load(str(path))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            return pygame.transform.smoothscale(image, SPRITE_SIZE)
        except (OSError, pygame.error):
            return None

    def _draw_shadow(self, surface: pygame.Surface, center_x: int, bottom_y: int) -> None:
        """Draw a soft ground shadow beneath the character.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        center_x : int
            Horizontal center of the sprite.
        bottom_y : int
            Vertical baseline of the sprite.
        """
        shadow_rect = pygame.Rect(0, 0, 190, 30)
        shadow_rect.center = (center_x, bottom_y - 4)
        pygame.draw.ellipse(surface, (5, 8, 18), shadow_rect)

    def _draw_placeholder(self, surface: pygame.Surface, center_x: int, bottom_y: int) -> None:
        """Draw a stylized silhouette representing the character.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface.
        center_x : int
            Horizontal center of the sprite.
        bottom_y : int
            Vertical baseline of the sprite.
        """
        _, height = SPRITE_SIZE
        top_y = bottom_y - height

        accent = self._profile.color
        cloak_dark = _mix(accent, (13, 17, 36), 0.62)
        cloak_mid = _mix(accent, (24, 30, 58), 0.42)
        cloak_light = _mix(accent, (34, 42, 76), 0.24)
        hair = _mix(accent, (20, 24, 46), 0.46)
        hair_highlight = _mix(hair, accent, 0.35)
        skin = _mix((242, 218, 204), accent, 0.1)
        cheek = _mix(skin, (226, 116, 130), 0.45)
        eye_color = (24, 28, 48)
        expression = self._expression.lower()

        body_points = [
            (center_x - 42, top_y + 166),
            (center_x - 90, top_y + 198),
            (center_x - 112, bottom_y - 8),
            (center_x + 112, bottom_y - 8),
            (center_x + 90, top_y + 198),
            (center_x + 42, top_y + 166),
        ]
        pygame.draw.polygon(surface, cloak_dark, body_points)
        pygame.draw.polygon(
            surface,
            cloak_mid,
            [
                (center_x - 34, top_y + 190),
                (center_x - 64, top_y + 216),
                (center_x - 72, bottom_y - 12),
                (center_x + 72, bottom_y - 12),
                (center_x + 64, top_y + 216),
                (center_x + 34, top_y + 190),
            ],
        )
        pygame.draw.line(
            surface,
            accent,
            (center_x - 74, top_y + 232),
            (center_x - 90, bottom_y - 16),
            3,
        )
        pygame.draw.line(
            surface,
            accent,
            (center_x + 74, top_y + 232),
            (center_x + 90, bottom_y - 16),
            3,
        )
        pygame.draw.polygon(
            surface,
            cloak_light,
            [
                (center_x - 20, top_y + 166),
                (center_x, top_y + 280),
                (center_x + 20, top_y + 166),
            ],
        )

        neck_rect = pygame.Rect(0, 0, 40, 48)
        neck_rect.midtop = (center_x, top_y + 128)
        pygame.draw.rect(surface, _mix(skin, (120, 92, 104), 0.2), neck_rect, border_radius=12)

        hair_back = pygame.Rect(0, 0, 136, 154)
        hair_back.midtop = (center_x, top_y + 24)
        pygame.draw.ellipse(surface, hair, hair_back)

        face = pygame.Rect(0, 0, 100, 112)
        face.midtop = (center_x, top_y + 58)
        pygame.draw.ellipse(surface, skin, face)

        fringe = [
            (center_x - 58, top_y + 88),
            (center_x - 42, top_y + 42),
            (center_x - 10, top_y + 28),
            (center_x + 26, top_y + 34),
            (center_x + 54, top_y + 66),
            (center_x + 58, top_y + 92),
            (center_x + 38, top_y + 68),
            (center_x + 18, top_y + 82),
            (center_x - 2, top_y + 62),
            (center_x - 24, top_y + 84),
            (center_x - 40, top_y + 68),
        ]
        pygame.draw.polygon(surface, hair, fringe)
        pygame.draw.line(
            surface,
            hair_highlight,
            (center_x - 28, top_y + 48),
            (center_x + 14, top_y + 42),
            4,
        )

        left_eye = (center_x - 20, top_y + 102)
        right_eye = (center_x + 20, top_y + 102)
        if expression in {"happy", "laugh"}:
            pygame.draw.lines(
                surface,
                eye_color,
                False,
                [
                    (left_eye[0] - 8, left_eye[1] + 2),
                    (left_eye[0], left_eye[1] - 4),
                    (left_eye[0] + 8, left_eye[1] + 2),
                ],
                3,
            )
            pygame.draw.lines(
                surface,
                eye_color,
                False,
                [
                    (right_eye[0] - 8, right_eye[1] + 2),
                    (right_eye[0], right_eye[1] - 4),
                    (right_eye[0] + 8, right_eye[1] + 2),
                ],
                3,
            )
        elif expression == "surprised":
            for eye in (left_eye, right_eye):
                pygame.draw.circle(surface, (250, 250, 255), eye, 8)
                pygame.draw.circle(surface, eye_color, (eye[0], eye[1] + 1), 4)
        else:
            for eye in (left_eye, right_eye):
                pygame.draw.ellipse(
                    surface,
                    eye_color,
                    pygame.Rect(eye[0] - 6, eye[1] - 7, 12, 14),
                )
                pygame.draw.circle(surface, (250, 250, 255), (eye[0] - 2, eye[1] - 3), 2)

        if expression in {"angry", "annoyed"}:
            pygame.draw.line(
                surface,
                eye_color,
                (left_eye[0] - 10, left_eye[1] - 16),
                (left_eye[0] + 8, left_eye[1] - 11),
                3,
            )
            pygame.draw.line(
                surface,
                eye_color,
                (right_eye[0] + 10, right_eye[1] - 16),
                (right_eye[0] - 8, right_eye[1] - 11),
                3,
            )
        elif expression in {"sad", "worried"}:
            pygame.draw.line(
                surface,
                eye_color,
                (left_eye[0] - 9, left_eye[1] - 14),
                (left_eye[0] + 7, left_eye[1] - 17),
                2,
            )
            pygame.draw.line(
                surface,
                eye_color,
                (right_eye[0] + 9, right_eye[1] - 14),
                (right_eye[0] - 7, right_eye[1] - 17),
                2,
            )

        mouth_y = top_y + 134
        if expression in {"smile", "happy", "laugh"}:
            pygame.draw.lines(
                surface,
                _mix(eye_color, (190, 70, 88), 0.6),
                False,
                [
                    (center_x - 16, mouth_y - 2),
                    (center_x - 8, mouth_y + 5),
                    (center_x, mouth_y + 8),
                    (center_x + 8, mouth_y + 5),
                    (center_x + 16, mouth_y - 2),
                ],
                3,
            )
            pygame.draw.ellipse(
                surface,
                cheek,
                pygame.Rect(center_x - 44, top_y + 112, 16, 9),
            )
            pygame.draw.ellipse(
                surface,
                cheek,
                pygame.Rect(center_x + 28, top_y + 112, 16, 9),
            )
        elif expression in {"sad", "worried", "angry", "annoyed"}:
            pygame.draw.lines(
                surface,
                _mix(eye_color, (170, 80, 96), 0.5),
                False,
                [
                    (center_x - 13, mouth_y + 8),
                    (center_x - 6, mouth_y + 2),
                    (center_x, mouth_y),
                    (center_x + 6, mouth_y + 2),
                    (center_x + 13, mouth_y + 8),
                ],
                3,
            )
        elif expression == "surprised":
            pygame.draw.ellipse(
                surface,
                _mix(eye_color, (170, 80, 96), 0.5),
                pygame.Rect(center_x - 7, mouth_y, 14, 15),
                2,
            )
        else:
            pygame.draw.line(
                surface,
                _mix(eye_color, (170, 80, 96), 0.5),
                (center_x - 10, mouth_y + 4),
                (center_x + 10, mouth_y + 4),
                3,
            )

        brooch = pygame.Rect(0, 0, 22, 22)
        brooch.center = (center_x, top_y + 188)
        pygame.draw.ellipse(surface, _DARK_OUTLINE, brooch.inflate(8, 8))
        pygame.draw.polygon(
            surface,
            accent,
            [
                (brooch.centerx, brooch.top),
                (brooch.right, brooch.centery),
                (brooch.centerx, brooch.bottom),
                (brooch.left, brooch.centery),
            ],
        )


class CharacterStage:
    """Manage and draw the characters present in the active scene.

    Parameters
    ----------
    story : Story
        Story supplying character profiles.
    sprites_dir : Path
        Directory containing sprite images.
    screen_size : tuple[int, int], optional
        Size of the render target in pixels.
    """

    def __init__(
        self,
        story: Story,
        sprites_dir: Path,
        screen_size: tuple[int, int] = (1280, 720),
    ) -> None:
        """Initialize an empty character stage."""
        self._story = story
        self._sprites_dir = sprites_dir
        self._screen_size = screen_size
        self._placements: dict[str, CharacterPlacement] = {}
        self._sprites: dict[str, CharacterSprite] = {}

    def load_scene(self, scene: Scene) -> None:
        """Replace the staged characters with those configured for a scene.

        Side characters are drawn first and the center character last so the
        focal character remains in front.

        Parameters
        ----------
        scene : Scene
            Scene whose character placements should be staged.
        """
        self._placements.clear()
        self._sprites.clear()
        placements = sorted(
            scene.characters,
            key=lambda placement: abs(STAGE_POSITION_X[placement.position] - 0.5),
            reverse=True,
        )
        for placement in placements:
            profile = self._story.get_character(placement.character)
            if profile is None:
                continue
            self._placements[placement.character] = placement
            self._sprites[placement.character] = CharacterSprite(
                profile,
                placement,
                self._sprites_dir,
                self._screen_size,
            )

    def set_dialogue_expression(self, speaker: str | None, expression: str | None) -> None:
        """Apply a dialogue line's expression override to the stage.

        Non-speaking characters return to the default expression configured in
        their scene placement.

        Parameters
        ----------
        speaker : str or None
            Identifier of the speaking character, or ``None`` for narration.
        expression : str or None
            Expression override for the speaker.
        """
        for character_id, sprite in self._sprites.items():
            placement = self._placements[character_id]
            if character_id == speaker and expression is not None:
                sprite.set_expression(expression)
            else:
                sprite.set_expression(placement.expression)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all staged characters onto the target surface.

        Parameters
        ----------
        surface : pygame.Surface
            Target surface to draw onto.
        """
        for sprite in self._sprites.values():
            sprite.draw(surface)
