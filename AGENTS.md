# AGENTS.md

Small bilingual visual novel ("Krikri's Tales") built with pygame-ce, managed with `uv` and Python 3.12.

## Commands

Use `--locked` so checks match `uv.lock`:

```bash
uv sync
uv run --locked kktale                           # launch the game
uv run --locked pytest
uv run --locked pytest tests/test_save.py::test_name   # single test
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
uv run --locked prek run --all-files             # ruff --fix + ruff-format + ty-check; edits files
SDL_VIDEODRIVER=dummy uv run --locked kktale     # launch headlessly (kill manually; no window)
```

Headless launch also accepts `KKTALE_LOCALE=en|fr`.

## Architecture and constraints

- Entrypoint is `kktale.main:main` (`kktale` script in `pyproject.toml`). `ui.py`, `characters.py`, and `main.py` own pygame rendering; `dialogue.py`, `choices.py`, `save.py`, `localization.py`, and `game.py` are pure logic and must never import pygame.
- Tests in `tests/` cover only pure-logic modules; there are no automated pygame/UI tests. For UI changes, render/smoke-check with `SDL_VIDEODRIVER=dummy` (e.g. load scenes and save a surface to PNG).
- Story content lives in `scripts/story.json` and is validated on load (`StoryError`). Localized fields must provide both `en` and `fr` (plain strings are also accepted). Ending scenes cannot also define `choices` or `next_scene`.
- Assets are resolved by filename from `assets/backgrounds/` and `assets/sprites/`; missing files fall back to generated placeholders, so assets remain optional. Keep new assets in those directories and reference only filenames in `story.json`.
- pygame-ce loads the current `.svg` sprites/backgrounds natively. Character sprites are legless busts anchored flush to the bottom edge of the scene canvas (no bottom gap/ground shadow for loaded sprites) — preserve this when changing staging/drawing code.
- Env overrides: `KKTALE_STORY_PATH`, `KKTALE_ASSETS_DIR` (defaults resolve from repo root via `__file__`), `KKTALE_SAVE_DIR` (defaults to `saves/` in cwd, writing `slot_1.json`), and `KKTALE_LOCALE`.

## Style

- Ruff enforces `line-length = 100`, double quotes, full annotations (`ANN`), and NumPy-style docstrings (`D`, numpy convention) for `src/` and `tests/`; `ty` type-checks those same directories.
- Pre-commit hooks live in `prek.toml` (not `.pre-commit-config.yaml`).
