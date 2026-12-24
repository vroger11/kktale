# KKTale — Krikri's Tales

A small visual novel engine built with **pygame-ce** and modern Python tooling. It ships the
complete bilingual storyboard of **Krikri's Tales / Les Contes de Krikri** — 67 scenes, branching
paths, conditional dialogue, history, and two endings — rendered as an open storybook.

## Features

- **Logic-first engine** — dialogue, choices, story loading, localization, scene transitions,
  history, and saves are pure Python with no pygame imports.
- **Bilingual by design** — every story field and UI label exists in English (`en`) and French
  (`fr`). The title screen and pause menu offer language selectors that update the interface and
  story text live, and `KKTALE_LOCALE=en|fr` overrides the system locale for tests or launches.
- **Book-style presentation** — the game screen is an open book: the left page shows a framed
  scene illustration and page number, while the right page shows the current line, choices, and
  continuation hint.
- **Pause menu with history** — press `Esc` while playing to open the pause menu: resume,
  history, save, title screen, and live English/French language selection. The history page shows
  every previous line and selected decision; scroll with the mouse wheel, draggable scrollbar,
  Up/Down buttons, arrow keys, `Page Up`/`Page Down`, `Home`, or `End`. `Esc` closes history back
  to the pause menu, and `Esc` again resumes the game.
- **Continue a previous story** — the title screen enables **Continue** when a save exists. Saves
  are versioned JSON snapshots that preserve flags, visited scenes, dialogue position, play time,
  and the history transcript, without storing the active locale.
- **Data-driven story** — scenes, speakers, sprites, choices, flags, conditional lines, and
  endings live in `scripts/story.json`.
- **Works without binary assets** — missing backgrounds and sprites fall back to generated night
  backdrops and stylized character placeholders.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A desktop environment for the pygame window (or `SDL_VIDEODRIVER=dummy` for headless checks)

## Quickstart

```bash
uv sync          # create .venv and install runtime + dev dependencies
uv run kktale      # launch the game
```

### Controls

| Context | Input | Action |
| --- | --- | --- |
| Title | Click / `Enter` / `Space` | Start **New Game** |
| Title | Click **Continue** | Load quick-save slot 1 |
| Title | Click language button / `L` | Switch English / French |
| Title | Click **Quit** / `Esc` | Exit |
| Game | `Space` / `Enter` / click | Complete the line, then advance |
| Game | Click a choice / `1`–`9` | Select a branch |
| Game | `S` / **Save** button | Quick-save to slot 1 |
| Game | `L` | Quick-load slot 1 |
| Game | `Esc` | Open pause menu (resume, history, save, title, language) / close it |
| Pause | Click **Resume** / **History** / **Save** / **Title** | Resume, open history, quick-save, or title screen |
| Pause | Click **English** / **Français** | Switch language live for UI and story text |
| History | Wheel / drag scrollbar / **Up** & **Down** buttons / arrows / `Page Up` / `Page Down` / `Home` / `End` | Scroll through all previous dialogue and decisions |
| History | `Esc` | Close history (returns to the pause menu) |
| Game | **Title** button | Return to the title screen |
| Ending | `Enter` / `Space` | Play again |
| Ending | `Esc` / `Q` | Title screen / quit |

Saves are written to `saves/slot_1.json` relative to the working directory. Environment overrides:

- `KKTALE_SAVE_DIR` — save directory (defaults to `saves/` in the working directory).
- `KKTALE_STORY_PATH` — alternate story JSON file.
- `KKTALE_ASSETS_DIR` — alternate asset root (`backgrounds/`, `sprites/`, `audio/`).
- `KKTALE_LOCALE` — force `en` or `fr`; otherwise `LC_ALL` / `LC_MESSAGES` / `LANG` is inspected
  with English as the fallback.

## Project structure

```text
.
├── pyproject.toml          # project metadata, uv deps, ruff, ty, pytest config
├── uv.lock                 # locked dependency graph
├── prek.toml               # pre-commit hooks: ruff-check, ruff-format, ty-check
├── .python-version         # Python 3.12
├── docs/
│   ├── storyboard.md       # English production storyboard
│   ├── storyboard.fr.md    # French production storyboard
│   └── voice-audition.md   # Non-spoiler voice audition lines
├── assets/
│   ├── backgrounds/        # optional background images named in story.json
│   ├── sprites/            # optional character sprites (expression -> filename)
│   └── audio/              # reserved for music/sound assets
├── scripts/
│   └── story.json          # localized story data (67 scenes, choices, endings)
├── src/kktale/
│   ├── __init__.py
│   ├── main.py             # entry point, window setup, app loop and screen switching
│   ├── game.py             # story models/loading, GameState, history, SceneManager
│   ├── dialogue.py         # DialogueLine, DialogueBox typewriter state
│   ├── choices.py          # Choice, ChoiceManager, ChoiceError
│   ├── localization.py     # localized text, UI string catalog, locale detection
│   ├── save.py             # SaveData, HistoryRecord, SaveManager, SaveError
│   ├── characters.py       # CharacterSprite, CharacterStage (pygame rendering)
│   └── ui.py               # Button, TitleScreen, GameScreen, EndingScreen
└── tests/
    ├── test_dialogue.py
    ├── test_choices.py
    ├── test_save.py
    ├── test_localization.py
    └── test_story.py
```

The dependency direction is one-way: `ui.py` and `characters.py` depend on the pure logic modules,
but `dialogue.py`, `choices.py`, `save.py`, `localization.py`, and `game.py` never import pygame.

## Story data

`scripts/story.json` is the single source of narrative content. It contains 67 scenes following
`docs/storyboard.md` and `docs/storyboard.fr.md`, with shared scene IDs, flags, choices, and
transitions. Localized fields hold an object with both locales:

```json
{
  "title": { "en": "Krikri's Tales", "fr": "Les Contes de Krikri" },
  "start_scene": "village_arrival",
  "characters": {
    "krikri": {
      "name": { "en": "Krikri", "fr": "Krikri" },
      "color": [220, 76, 72],
      "sprites": { "neutral": "krikri_neutral.png", "smile": "krikri_smile.png" }
    }
  },
  "scenes": {
    "example": {
      "background": "bg_tavern.png",
      "tint": [46, 28, 22],
      "music": "tavern_loop.ogg",
      "characters": [
        { "character": "krikri", "position": "left", "expression": "neutral" }
      ],
      "lines": [
        { "speaker": null, "text": { "en": "Narration.", "fr": "Narration." } },
        {
          "speaker": "krikri",
          "expression": "smile",
          "requires": ["companions_joined"],
          "text": { "en": "With friends!", "fr": "Avec des amis !" }
        }
      ],
      "choices": [
        {
          "text": { "en": "Go on.", "fr": "Continuer." },
          "next_scene": "ending_yes",
          "set_flags": ["ready"],
          "requires": ["has_tonic"]
        }
      ]
    }
  }
}
```

Key fields:

- `title`, `subtitle`, `characters.<id>.name`, line `text`, choice `text`, and `ending_title` are
  localized values: either an object with both `en` and `fr` non-empty strings, or (for simple
  tests/custom content) a plain string that applies to every locale. A localized object missing a
  locale raises `StoryError` on load.
- `characters.<id>` — localized `name`, optional RGB `color`, optional `sprites` map of expression
  names to filenames in `assets/sprites/`.
- `scenes.<id>.lines` — localized `text`, optional `speaker` (`null` for narration), optional
  `expression` override, and optional conditional filters: `requires` (all flags must be set) and
  `forbids` (all listed flags must be unset). Hidden lines are filtered out before dialogue and
  save line indexes are applied.
- `scenes.<id>.characters` — `character`, `position` (`left`, `center`, or `right`), and
  `expression`.
- `scenes.<id>.choices` — localized `text`, `next_scene`, optional `set_flags` applied on
  selection, optional `requires` flags that must already be set for the choice to appear.
- `scenes.<id>.next_scene` — automatic continuation when a scene has no choices.
- `scenes.<id>.ending` / `ending_title` — marks a terminal scene. Ending scenes cannot also define
  `choices` or `next_scene`.
- `background` / `tint` — if `assets/backgrounds/<background>` exists it is scaled to the window;
  otherwise a starry backdrop is generated from `tint` and shown in the book illustration plate.
- `music` — stored in scene metadata for future audio integration; audio playback is not part of
  this starter.

Story files are validated on load: missing translations, missing fields, unknown characters, and
broken scene references raise `StoryError` with a descriptive message.

## Development

```bash
uv sync
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
uv run --locked prek run --all-files
```

### Tooling configuration

- **uv** — dependency management and lockfile (`pyproject.toml`, `uv.lock`).
- **ruff** — linting and formatting with `line-length = 100`, `target-version = "py312"`, and
  NumPy docstring / annotation rules enabled.
- **ty** — static type checking targeting Python 3.12 (`[tool.ty.environment]`).
- **prek** — pre-commit hooks in `prek.toml`.

### Testing the UI headlessly

The pygame-ce screens can be rendered without a display:

```bash
SDL_VIDEODRIVER=dummy KKTALE_LOCALE=en uv run --locked kktale
SDL_VIDEODRIVER=dummy KKTALE_LOCALE=fr uv run --locked kktale
```

The unit tests do not import pygame and run fast on any machine.

## Architecture notes

- **Pure logic**
  - `DialogueBox` tracks line index, typewriter progress, locale-resolved text, and completion;
    `update(dt)` and `advance()` are deterministic and unit-tested.
  - `ChoiceManager` filters choices by required flags, returns the selected `Choice`, and clears
    itself; `SceneManager.select_choice()` applies flags and enters the destination scene.
  - `SceneManager` is the gameplay state machine: `start_new_game()`, `advance_dialogue()`,
    `select_choice()`, `update()`, `snapshot()`, and `restore()`. It filters conditional lines and
    records `HistoryEntry` items for displayed lines and selected choices.
  - `SaveManager` serializes `SaveData` (including optional `HistoryRecord` entries) to a
    versioned JSON envelope, validates all fields on load, and uses a temporary file + rename for
    safe writes. Locale is intentionally not stored in saves.
- **Rendering**
  - `TitleScreen`, `GameScreen`, and `EndingScreen` each handle pygame events and draw themselves.
    The title screen is a book cover with localized title/subtitle, language buttons, and
    continue/new-game/quit controls. The game screen is an open book with an illustration page
    and a parchment text page; `Esc` opens the pause menu with live language selection, save,
    title, resume, and the scrollable history page.
  - `GameApp` in `main.py` manages the window, frame loop, locale changes, and screen transitions.
  - `CharacterStage` resolves expressions from dialogue overrides or scene defaults and draws
    sprites or placeholders.
