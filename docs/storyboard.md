# Storyboard — Krikri's Tales (kktales)

Production storyboard for the original burlesque medieval adventure of Krikri, built on the
existing KKTale engine. Nothing in `scripts/story.json` or the engine has been changed yet; this
document is the story/design source for the next session to turn into story data and assets.

## Story overview

- **Title:** Krikri's Tales
- **Subtitle:** A burlesque adventure of swords, ale, and very rude trolls
- **Premise:** Krikri, a red-haired foreign knight, arrives alone by boat at the village of
  Le Trépord searching for her kidnapped friend Nicolas—without any idea where he is being held.
  A letter from a neighbor sends her to warn the king at Dame Carcasse of the danger the
  kidnappers bring. With the dubious help of Sir Benoit and his servant Guigui, she crosses the
  forest to Dame Carcasse, where to her shock she finds Nicolas himself serving as the king's
  strange new advisor under a dark influence. To save the kingdom and free her friend, Krikri must
  out-drink, out-joke, and out-fight everyone from tavern regulars to a shadow-faced villain
  named D.
- **Tone:** Fun, burlesque medieval fantasy: comic fights, terrible insults, friendly lies,
  gambling, a tipsy drinking contest, and a light royal romance.
- **Scope:** 67 scenes, 3 main endings, ~15–20 minutes per route.
- **Places:** Le Trépord (village), the Forest of Forked Paths, Dame Carcasse (castle), the
  troll-origin cave.

### Engine mapping notes

The current engine supports only static scenes, dialogue, flag-filtered choices, `next_scene`,
and endings. The storyboard therefore expresses fights, drinking contests, and QTEs as short
choice sequences ("narrative minigames") that work in `scripts/story.json` today:

- Each choice may set flags with `set_flags`; choices are filtered by all flags in `requires`.
- Every choice scene keeps at least one always-available option.
- Ending scenes set `ending: true` and `ending_title` and define no `choices` or `next_scene`.
- `tint` is only used for the generated fallback backdrop when an image is missing.
- `music` is stored as metadata only; the current engine does not play audio.
- Sprites are optional; missing files use generated placeholders and missing expressions fall
  back to `neutral`.

If custom timed QTEs, combat stats, an inventory, or real audio are added later, the marked
scenes below (`QTE`, `MINIGAME`, `FIGHT`) are the integration points.

**Conditional dialogue convention:** lines labelled `If <flag>` or `If not <flag>` (such as
`companions_joined` or `drunk`) play only on that branch. The current engine has no conditional
line field, so the build session must implement conditional lines (for example, optional positive
and negative flag checks on `DialogueLine`) or split the affected scenes into variants. Keep
English and French conditions and line counts aligned.

## Localization — English and French

English (`en`) and French (`fr`) are both first-class languages, not an afterthought. The
complete French script — title, subtitle, UI labels, choice labels, and every scene line with the
same scene IDs and line counts — is in [`docs/storyboard.fr.md`](storyboard.fr.md).

| Item | English (`en`) | French (`fr`) |
| --- | --- | --- |
| Title | Krikri's Tales | Les Contes de Krikri |
| Subtitle | A burlesque adventure of swords, ale, and very rude trolls | Une aventure burlesque d'épées, de bière et de trolls très mal élevés |
| Ending yes | Ending: A Crown and a Red Plume | Fin : Une couronne et une plume rousse |
| Ending no | Ending: Friends of the Realm | Fin : Amis du royaume |

Recommended implementation for the build session:

- Keep **one story graph** (shared scene IDs, flags, choices, transitions) with localized text
  values rather than maintaining two divergent `story.json` files. For example, text fields hold
  `{"en": "...", "fr": "..."}` for `title`, `subtitle`, character `name`, line `text`, choice
  `text`, and `ending_title`. Every localized field must contain both locales.
- Put fixed UI strings in a small translation catalog (`en`/`fr`), covering title screen buttons
  and hints, Save/Title buttons, status messages, narration label, choice prompt, ending screen
  buttons/hints, and startup/save error messages. The full French label list is in
  `docs/storyboard.fr.md`.
- Select locale with `KKTALE_LOCALE=en|fr` (useful for tests), otherwise follow the system locale
  with `en` fallback. Offer an in-game language toggle on the title screen, and ensure switching
  updates visible UI and story text. Keep locale out of the versioned save envelope unless it can
  be added without breaking existing saves.
- The default pygame font renders French accents (`é`, `à`, `ç`, `œ`, guillemets, ellipsis);
  verify line wrapping and fixed-width button labels with the longer French strings. "Save" is
  intentionally shortened to "Sauver" to fit the 140px button.
- Add tests for locale selection, missing translations raising `StoryError`, an `en`/`fr` parity
  check (same scene IDs, line counts, choice counts, flags, and transitions), and save/load still
  working in both languages.

## Characters

| ID | Display name | RGB accent | Role | Staged? |
| --- | --- | --- | --- | --- |
| `krikri` | Krikri | `[220, 76, 72]` | Red-haired foreign woman knight on a rescue quest | Yes |
| `benoit` | Benoit | `[132, 176, 224]` | Local knight; boastful but good-hearted | Yes |
| `guigui` | Guigui | `[196, 164, 96]` | Benoit's scrawny, sneaky, loyal servant; secretly in love with Benoit | Yes |
| `loris` | Loris | `[140, 216, 152]` | Gambling elf of the moonlit clearing | Yes |
| `louloute` | Louloute | `[188, 150, 224]` | Moon-reading witch of the wood | Yes |
| `david` | David | `[222, 184, 110]` | Kind village musician who tells lies in riddles | Yes |
| `emilien` | Emilien | `[210, 128, 96]` | King Roro's pompous advisor | Yes |
| `roro` | Roro | `[238, 196, 92]` | King of the kingdom; fond of ale, swords, and Krikri | Yes |
| `nicolas` | Nicolas | `[150, 168, 210]` | Krikri's closest friend; briefly D.'s puppet | Yes |
| `d.` | D. | `[92, 44, 70]` | Shadow-faced villain; red hair, face never revealed; original troll mocker, creator of trolls, wanted Krikri as his pet | Yes |
| `trolls` | *(not a speaker)* | — | Insulting trolls created by D.; delivered through narration | No |

`trolls` is not a `characters` entry and has no sprites; troll dialogue is quoted in narration.

**Benoit's appearance:** broad, well-built knight with a full, evenly shaped beard and no
mustache. All Benoit sprites must show the beard without a mustache.

**Loris and David:** they have no family links and are not related. The cousin each mentions in
his own scene is a separate, unrelated character; never imply a connection between the elf and
the musician.

**Royal court:** there is no queen; King Roro is unmarried. If Krikri accepts his invitation in
`ending_yes`, she later becomes the realm's new queen. Do not mention a queen or queen mother
before that ending.

### Sprite requirements

Sprites are transparent PNGs in `assets/sprites/`, scaled to `240x420` and placed bottom-center
at stage x positions `left = 0.22`, `center = 0.5`, `right = 0.78` in the 1280×720 window. Deliver
vertical half/full-body art near a 4:7 ratio with transparent background. A missing expression
falls back to `neutral`; a missing file draws a colored placeholder silhouette.

| Character | Required expressions and filenames |
| --- | --- |
| `krikri` | `neutral` → `krikri_neutral.png`, `determined` → `krikri_determined.png`, `worried` → `krikri_worried.png`, `smile` → `krikri_smile.png`, `tipsy` → `krikri_tipsy.png` |
| `benoit` | `neutral` → `benoit_neutral.png`, `boastful` → `benoit_boastful.png`, `friendly` → `benoit_friendly.png` |
| `guigui` | `neutral` → `guigui_neutral.png`, `sneaky` → `guigui_sneaky.png`, `friendly` → `guigui_friendly.png`, `furious` → `guigui_furious.png` |
| `loris` | `neutral` → `loris_neutral.png`, `grin` → `loris_grin.png`, `pout` → `loris_pout.png` |
| `louloute` | `neutral` → `louloute_neutral.png`, `mystic` → `louloute_mystic.png`, `warm` → `louloute_warm.png` |
| `david` | `cheerful` → `david_cheerful.png`, `sheepish` → `david_sheepish.png` (`neutral` optional fallback) |
| `emilien` | `smug` → `emilien_smug.png`, `tipsy` → `emilien_tipsy.png`, `defeated` → `emilien_defeated.png` (`neutral` optional fallback) |
| `roro` | `neutral` → `roro_neutral.png`, `intrigued` → `roro_intrigued.png`, `weak` → `roro_weak.png`, `heroic` → `roro_heroic.png`, `smitten` → `roro_smitten.png` |
| `nicolas` | `controlled` → `nicolas_controlled.png`, `free` → `nicolas_free.png` (`neutral` optional fallback) |
| `d.` | `neutral` → `d_neutral.png` (red hair, face permanently hidden in shadow) |

## Backgrounds and audio

Backgrounds live in `assets/backgrounds/` as opaque 1280×720 PNGs; the engine scales them to the
window. Audio filenames are placeholders under `assets/audio/` stored in each scene's `music`
metadata; playback is not implemented yet.

| Background file | Description | Used by scenes | Suggested fallback tints |
| --- | --- | --- | --- |
| `bg_village_dock.png` | Rainy dock at Le Trépord, ferry arriving | `village_arrival` | `[34, 52, 72]` |
| `bg_tavern.png` | Sticky-floor medieval tavern, fireplace, tables | `tavern`, `bar_drink`, `bar_slap_benoit`, `bar_slap_resolution`, `bar_fight_guigui`, `bar_fight_both`, `bar_truce`, `bar_leave_alone` | `[46, 28, 22]` |
| `bg_village_square.png` | Village square with well and forest gate | `village_music`, `david_riddle_1`, `david_riddle_2`, `david_mock_1`, `david_mock_2`, `back_to_david` | `[42, 58, 74]` |
| `bg_forest_fork.png` | Dark forest path splitting left and right | `forest_fork` | `[18, 34, 28]` |
| `bg_moonlit_clearing.png` | Silver-lit forest clearing with Loris's table | `moonlit_path`, `loris_meet`, `loris_talk`, `loris_cups`, `loris_win`, `loris_lose` | `[28, 38, 64]` |
| `bg_louloute_grove.png` | Crooked witch cottage grown into an oak, lanterns | `louloute_glade_1`, `louloute_1_warning`, `louloute_direct`, `louloute_via_david`, `potion_ritual` | `[24, 44, 42]` |
| `bg_troll_glade.png` | Muddy clearing with rocks, clubs, insult signs | `troll_glade`, `troll_insult_win`, `troll_fight` | `[38, 42, 26]` |
| `bg_castle_gate.png` | Black-stone gate of Dame Carcasse on a hill | `castle_gate`, `castle_escape` | `[36, 34, 48]` |
| `bg_castle_hall.png` | Castle great hall with long tables and ale barrels | `emilien_welcome`, `drinking_game_1`, `drinking_game_2`, `drinking_game_sober`, `drinking_game_drunk`, `drinking_game_tonic`, `fight_emilien`, `fight_emilien_win` | `[48, 38, 34]` |
| `bg_throne_room.png` | Throne room with red banners and stone dais | `throne_drunk`, `throne_sober`, `free_roro`, `free_roro_fight`, `free_roro_yield`, `free_roro_argue`, `free_roro_awaken` | `[42, 34, 52]` |
| `bg_prison.png` | Damp dungeon cell and torchlit corridor | `prison_cell`, `prison_qte_2`, `prison_corridor`, `quest_accept`, `quest_decline` | `[18, 22, 30]` |
| `bg_cave.png` | Deep cave of the first trolls, roots and shadow | `cave_entrance`, `cave_fight_1`, `cave_fight_1_parry`, `cave_fight_1_sweep`, `cave_fight_2`, `cave_fight_2_pin`, `cave_fight_2_name`, `louloute_arrives`, `d_appears`, `d_destroyed`, `d_redeemed`, `d_defeated` | `[24, 20, 30]` |
| `bg_feast.png` | Torchlit castle feast table with food and music | `roro_asks_out`, `ending_yes`, `ending_no` | `[50, 40, 42]` |

| Audio placeholder | Mood | Used by scenes |
| --- | --- | --- |
| `arrival_theme.ogg` | Breezy arrival fanfare | `village_arrival` |
| `tavern_loop.ogg` | Rowdy tavern tune | `tavern`, `bar_drink`, `bar_slap_resolution`, `bar_truce`, `bar_leave_alone` |
| `tavern_brawl.ogg` | Comic brawl percussion | `bar_slap_benoit`, `bar_fight_guigui`, `bar_fight_both` |
| `david_pipe.ogg` | Wooden flute melody | `village_music`, `david_riddle_1`, `david_riddle_2`, `david_mock_1`, `david_mock_2`, `back_to_david` |
| `forest_wind.ogg` | Eerie forest wind | `forest_fork`, `castle_escape` |
| `moonlit_music.ogg` | Shimmering night music | `moonlit_path` |
| `gambler_tune.ogg` | Jaunty plucked strings | `loris_meet`, `loris_talk`, `loris_cups`, `loris_win`, `loris_lose` |
| `witch_moon.ogg` | Mystical chimes and drone | `louloute_glade_1`, `louloute_1_warning`, `louloute_direct`, `louloute_via_david`, `louloute_arrives`, `d_redeemed` |
| `troll_drums.ogg` | Stomping comic drums | `troll_glade`, `troll_insult_win` |
| `troll_brawl.ogg` | Clumsy battle rhythm | `troll_fight` |
| `castle_fanfare.ogg` | Pompous royal fanfare | `castle_gate` |
| `castle_hall.ogg` | Tapestry-and-torch hall ambience | `emilien_welcome`, `free_roro`, `free_roro_argue` |
| `drinking_song.ogg` | Rowdy drinking song | `drinking_game_1`, `drinking_game_2`, `drinking_game_sober`, `drinking_game_drunk` |
| `moon_chime.ogg` | Clear magical chime | `drinking_game_tonic`, `potion_ritual`, `free_roro_awaken` |
| `duel_horns.ogg` | Comic duel fanfare | `fight_emilien`, `fight_emilien_win`, `free_roro_fight` |
| `dungeon_drip.ogg` | Dripping dungeon echo | `prison_cell`, `prison_qte_2`, `prison_corridor`, `quest_accept`, `quest_decline` |
| `cave_echo.ogg` | Hollow cave ambience | `cave_entrance` |
| `cave_battle.ogg` | Tense cave battle | `cave_fight_1`, `cave_fight_1_parry`, `cave_fight_1_sweep`, `cave_fight_2`, `cave_fight_2_pin`, `cave_fight_2_name`, `d_destroyed` |
| `shadow_theme.ogg` | Dark villain theme | `free_roro_yield`, `d_appears` |
| `victory_theme.ogg` | Triumphant strings | `d_defeated` |
| `feast_theme.ogg` | Warm celebratory music | `roro_asks_out`, `ending_yes`, `ending_no` |

## Scene flow

```text
village_arrival -> tavern
  ├─ share a round ──────────────> bar_drink ─────────────┐
  ├─ slap Benoit ─> bar_slap_benoit -> bar_slap_resolution┤
  ├─ knock Guigui off his stool ─> bar_fight_guigui       │
  │    ├─ fight Benoit too ──────> bar_fight_both ────────┤
  │    └─ offer a toast ─────────> bar_truce ─────────────┤
  └─ leave alone ────────────────> bar_leave_alone ───────┤
                                                           v
                                                    village_music
  ├─ listen to David ─> david_riddle_1                     │
  │    ├─ wrong ─> david_mock_1 -> retry / troll_glade     │
  │    └─ right ─> david_riddle_2                          │
  │         ├─ wrong ─> david_mock_2 -> retry / troll_glade│
  │         └─ right ─> moonlit_path -> loris_meet         │
  │              ├─ play cups -> loris_cups -> win/lose ───┤
  │              └─ talk/decline ──────────────────────────┤
  └─ skip music ───────> forest_fork                       │
       ├─ lantern light ─> louloute_glade_1 ───────────────┤
       └─ snarls ─────────> troll_glade                    │
                             ├─ out-joke ─> troll_insult_win┤
                             ├─ charge ───> troll_fight ────┤
                             └─ slip to light ─> louloute_glade_1
                                                           v
                                                       castle_gate
                                                           v
                                                    emilien_welcome
  ├─ drink -> drinking_game_1 -> drinking_game_2 -> drunk/sober
  ├─ tonic (requires has_tonic) -> drinking_game_tonic -> sober
  └─ fight -> fight_emilien -> fight_emilien_win -> sober
                           │
             ┌─────────────┴─────────────┐
             v                           v
        throne_drunk                 throne_sober
             └─────────────┬─────────────┘
                           v
                      prison_cell -> prison_qte_2 -> prison_corridor
                           ├─ accept quest -> quest_accept -> louloute_direct ──┐
                           └─ decline ──────> quest_decline -> castle_escape     │
                                                -> back_to_david -> louloute_via_david ┤
                                                                                      v
                                                                              potion_ritual
                                                                                v
                                                                           free_roro
                                              ├─ fight -> free_roro_fight ──────┐
                                              ├─ yield -> free_roro_yield ──────┤
                                              └─ argue -> free_roro_argue ──────┤
                                                                                v
                                                                       free_roro_awaken
                                                                                v
                                          cave_entrance -> cave_fight_1 -> parry/sweep reaction -> cave_fight_2
                                                -> pin/name reaction -> louloute_arrives -> d_appears
                                                     ├─ destroy -> d_destroyed ──┐
                                                     └─ moonlight -> d_redeemed ─┤
                                                                                 v
                                                                           d_defeated -> roro_asks_out
                                                     ├─ yes -> ending_yes
                                                     └─ no ──> ending_no
```

## Flag ledger

| Flag | Set by | Read by |
| --- | --- | --- |
| `shared_round` | `tavern` "Take a seat and share a round." | Unused; flavor |
| `companions_joined` | `tavern` "Take a seat and share a round." / "Slap Benoit across the cheek."; `bar_fight_guigui` both choices | Conditional troll-scene dialogue and `castle_gate` reveal |
| `slapped_benoit` | `tavern` "Slap Benoit across the cheek." | Unused; flavor |
| `bar_truce` | `bar_fight_guigui` "Offer a toast and call it even." | Unused; flavor |
| `answered_david` | `david_riddle_2` correct answer | Unused; flavor/achievement |
| `won_tonic`, `has_tonic` | `loris_cups` correct cup | `emilien_welcome` tonic option (`requires: ["has_tonic"]`) |
| `met_louloute` | `louloute_glade_1` either choice | Unused; flavor |
| `beat_trolls` | `troll_glade` "Out-joke the trolls." | Unused; flavor |
| `fought_trolls` | `troll_glade` "Draw your sword and charge." | Unused; flavor |
| `sober` | `drinking_game_1` fern choice, `drinking_game_2` careful choice, `drinking_game_tonic`, both `fight_emilien` choices | Unused; records non-drunk route |
| `used_tonic` | `emilien_welcome` tonic option | Unused; flavor |
| `drunk` | `drinking_game_2` "Finish the second mug." | `prison_cell` hangover lines |
| `fought_emilien` | `fight_emilien` choices | Unused; flavor |
| `qte_catch`, `qte_pry` | `prison_cell` choices | Unused; flavor |
| `accepted_quest` | `prison_corridor` accept choice | Unused; records quest path |
| `declined_quest` | `prison_corridor` decline choice | Unused; records David detour path |
| `free_roro_fought`, `free_roro_yielded`, `free_roro_argued` | `free_roro` choices | Unused; flavor for the chosen rescue approach |
| `cave_fight_parried`, `cave_fight_swept`, `cave_fight_pinned`, `cave_fight_named` | Cave fight choices | Unused; flavor for the chosen combat move |
| `destroyed_d` | `d_appears` "Step between D. and your friends, sword high." | Unused; records D. destroyed |
| `redeemed_d` | `d_appears` "Let Louloute take back D.'s powers." | Unused; records D. taken to the forest |

## Scene-by-scene storyboard

Notation: **narration** = `speaker: null`; **expression** overrides the staged default for that
line; placements list `character` at `position` with default expression.

### 1. `village_arrival` (start scene)

- **Background:** `bg_village_dock.png` | **Tint:** `[34, 52, 72]` | **Music:** `arrival_theme.ogg`
- **Staged:** `krikri` at `center` (`neutral`)
- **Lines:**
  1. narration: The ferry bumps against the dock of Le Trépord with the grace of a cow sitting down. A lone red-haired knight steps off, armor salt-stained and eyes set on the forest.
  2. `krikri` (`neutral`): Le Trépord. Strange name. Strange little village. Still no sign of Nicolas.
  3. narration: She carries a letter from a neighbor: Nicolas was taken by monsters, and the letter begs her to warn the king at Dame Carcasse of the danger the kidnappers bring.
  4. narration: She has no idea where Nicolas is being held. Somewhere in the village, an alehouse is making noise.
  5. `krikri` (`neutral`): Let's start with this place.
- **Transition:** `next_scene: "tavern"`

### 2. `tavern`

- **Background:** `bg_tavern.png` | **Tint:** `[46, 28, 22]` | **Music:** `tavern_loop.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`boastful`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Inside the tavern, the floor is sticky and the fire is loud. A broad knight in fine armor is telling a story to a scrawny servant with a tray.
  2. `benoit` (`boastful`): —and so I said to the dragon: "Not on a Tuesday!" And it apologized.
  3. `guigui` (`sneaky`): He didn't say that. He hid behind me. I have the singe marks to prove it.
  4. `benoit` (`boastful`): Ignore Guigui, stranger. I am Sir Benoit, knight of the king, and this is my loyal headache.
  5. `krikri` (`neutral`): I'm Krikri. I'm looking for a friend. Dark hair, kind smile, probably kidnapped by monsters.
  6. `guigui` (`sneaky`): Kidnapped, you say? Sounds like a job for a knight. Not him—an actual one.
  7. narration: Guigui snickers and slides a tankard toward the edge of the table. Benoit leans back, waiting to see what the foreign knight will do.
- **Choices:**
  1. "Take a seat and share a round." → `bar_drink`, `set_flags: ["shared_round", "companions_joined"]`
  2. "Slap Benoit across the cheek." → `bar_slap_benoit`, `set_flags: ["slapped_benoit", "companions_joined"]`
  3. "Knock Guigui off his stool." → `bar_fight_guigui`
  4. "Ignore them and walk out alone." → `bar_leave_alone` (no `companions_joined`; Benoit and Guigui secretly follow from afar)

### 3. `bar_drink`

- **Background:** `bg_tavern.png` | **Tint:** `[52, 30, 24]` | **Music:** `tavern_loop.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`boastful`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri pulls up a chair. Benoit pours four fingers of ale into a mug the size of a helmet, and Guigui pretends not to notice the extra cup he pours for himself.
  2. `benoit` (`friendly`): To friends not yet rescued!
  3. `krikri` (`smile`): And to headaches that come with good company.
  4. `guigui` (`friendly`): I like her. Benoit, she's already smarter than you.
  5. narration: By the time the mugs are empty, Benoit has sworn to warn the king, Guigui has stolen a loaf for the road, and both of them are following Krikri out the door.
- **Transition:** `next_scene: "village_music"`

### 4. `bar_fight_guigui`

- **Background:** `bg_tavern.png` | **Tint:** `[50, 24, 22]` | **Music:** `tavern_brawl.ogg`
- **Staged:** `krikri` at `left` (`determined`), `benoit` at `center` (`boastful`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri hooks her boot behind Guigui's stool and tips him backward. He lands in a barrel of turnips with a squeak.
  2. `guigui` (`sneaky`): Assault! Treason! Turnip infringement!
  3. `benoit` (`boastful`): Ha! Well struck! But nobody tumbles my servant except me. Care to try a real knight, stranger?
  4. narration: Benoit stands and swings his arms like a man warming up for a very loud dance. Guigui crawls out of the barrel, grinning.
- **Choices:**
  1. "Accept Benoit's challenge too." → `bar_fight_both`, `set_flags: ["companions_joined"]`
  2. "Offer a toast and call it even." → `bar_truce`, `set_flags: ["bar_truce", "companions_joined"]`

### 5. `bar_fight_both`

- **Background:** `bg_tavern.png` | **Tint:** `[50, 22, 20]` | **Music:** `tavern_brawl.ogg`
- **Staged:** `krikri` at `left` (`determined`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Benoit charges with a roar that rattles the mugs. Krikri sidesteps, taps his knee with her pommel, and lets him skid into a bench. Guigui tries to trip her and ends up on the floor again.
  2. `benoit` (`friendly`): Hah! You fight like a proper knight—no fair tricks, only clever ones. We're coming with you!
  3. `guigui` (`friendly`): Someone has to carry the snacks. And warn the king. And carry the snacks.
  4. `krikri` (`smile`): Then keep up. We leave for the forest before the ale wears off.
- **Transition:** `next_scene: "village_music"`

### 6. `bar_truce`

- **Background:** `bg_tavern.png` | **Tint:** `[48, 34, 26]` | **Music:** `tavern_loop.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri raises her mug instead of her sword. Benoit blinks, then laughs hard enough to shake his beard.
  2. `benoit` (`friendly`): A toast! I haven't lost a fight this gracefully in years. Guigui, fetch our cloaks. We're escorting the foreign knight to the king.
  3. `guigui` (`sneaky`): Fine. But I'm billing the crown for the turnips.
- **Transition:** `next_scene: "village_music"`

### 7. `bar_leave_alone`

- **Background:** `bg_tavern.png` | **Tint:** `[46, 28, 22]` | **Music:** `tavern_loop.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri leaves without a word. The tavern door swings shut behind her.
  2. `guigui` (`sneaky`): She didn't take our ale. Or our advice. I almost respect it.
  3. `benoit` (`boastful`): A stranger heading toward the forest alone? Nonsense. Guigui, grab the cheese. We're following her.
  4. narration: Boots thud behind Krikri in the muddy lane, then stop abruptly whenever she glances back. Benoit and Guigui sneak after her from bush to bush, convinced they are being extremely subtle.
- **Transition:** `next_scene: "village_music"`

### 8. `bar_slap_benoit`

- **Background:** `bg_tavern.png` | **Tint:** `[52, 22, 20]` | **Music:** `tavern_brawl.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri's palm cracks across Benoit's cheek with a sound that makes the fireplace flicker. The whole tavern goes silent.
  2. `benoit` (`neutral`): Did... did she just slap me? Guigui, did you see that?
  3. narration: Guigui's tray clatters to the floor. He plants himself between Krikri and Benoit, eyes blazing, a serving spoon raised like a rapier.
  4. `guigui` (`furious`): How dare you slap my Benoit! That cheek is under my protection—and my secret, blazing, extremely dignified affection! En garde!
  5. narration: He lunges with the spoon. Krikri parries with a chair leg.
- **Choices:**
  1. "Win the duel without hurting him." → `bar_slap_resolution`
  2. "Let him have a point for love." → `bar_slap_resolution`

### 9. `bar_slap_resolution`

- **Background:** `bg_tavern.png` | **Tint:** `[48, 34, 26]` | **Music:** `tavern_loop.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: After a brief, clattering duel, Guigui lands a spoon-tap on Krikri's pauldron and freezes, appalled at his own victory. Benoit picks up the fallen spoon, deeply moved.
  2. `benoit` (`friendly`): Guigui, you defended my honor with a serving spoon. I always knew you had it in you.
  3. `guigui` (`friendly`): Someone has to! You certainly won't do it yourself, you gorgeous, thick-skulled oaf.
  4. narration: Guigui turns scarlet while Benoit pats his shoulder, entirely unaware. Nobody in the tavern has the heart to explain it to him.
  5. `krikri` (`smile`): If you two are finished, I still need to warn the king. Coming?
  6. narration: Guigui tucks the spoon into his belt like a trophy. Benoit laughs, grabs his cloak, and both follow Krikri toward the forest.
- **Transition:** `next_scene: "village_music"`

### 10. `village_music`

- **Background:** `bg_village_square.png` | **Tint:** `[42, 58, 74]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `david` at `center` (`cheerful`)
- **Lines:**
  1. narration: At the village square, a thin man in a patched green coat plays a wooden flute while two pigeons and one very confused chicken listen. Benoit and Guigui can be heard arguing about directions.
  2. `david` (`cheerful`): Ah, a traveler! I am David, teller of truths, player of pipes, and owner of the finest singing hat in Le Trépord.
  3. `krikri` (`neutral`): Your hat is not singing.
  4. `david` (`sheepish`): It's shy. Give it time.
  5. narration: His tune is merry enough to make the road feel shorter. The forest gate looms beyond the well.
- **Choices:**
  1. "Stay and listen to David's tune." → `david_riddle_1`
  2. "Skip the music and head straight into the forest." → `forest_fork`

### 11. `david_riddle_1`

- **Background:** `bg_village_square.png` | **Tint:** `[40, 56, 70]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `david` at `center` (`cheerful`)
- **Lines:**
  1. `david` (`cheerful`): The forest is full of fork-tongued paths and fork-tongued trolls. Answer my riddles! First: what has four legs in the morning, two at noon, and steals my lunch at supper?
  2. narration: He taps his pipe against his palm and winks at the sky. The chicken edges closer, waiting for an answer.
- **Choices (player answers the riddle):**
  1. "A troll with a walking stick." → `david_mock_1`
  2. "Your cousin." → `david_riddle_2`
  3. "A very honest musician." → `david_mock_1`

### 12. `david_mock_1`

- **Background:** `bg_village_square.png` | **Tint:** `[40, 56, 70]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`worried`), `david` at `center` (`cheerful`)
- **Lines:**
  1. narration: David doubles over with laughter. The chicken clucks what sounds suspiciously like agreement.
  2. `david` (`cheerful`): Wrong! Magnificent! I asked a riddle, not for a lost sheep's opinion. Even my singing hat is embarrassed, and it's shy!
  3. `krikri` (`worried`): It's a trick riddle, isn't it?
  4. `david` (`sheepish`): Every good riddle is half trick and half lunch. Try again—or take the loud path and let the trolls grade your answers.
- **Choices:**
  1. "Try the first riddle again." → `david_riddle_1`
  2. "Give up and follow the loudest singing." → `troll_glade`

### 13. `david_riddle_2`

- **Background:** `bg_village_square.png` | **Tint:** `[40, 56, 70]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `david` at `center` (`cheerful`)
- **Lines:**
  1. `david` (`cheerful`): Correct! My cousin will be furious you knew him. Now the second riddle: it has no torch, no feet, and no manners, yet it lights the honest road. What is it?
  2. narration: He winks at the sky. Somewhere above the clouds, the moon is doing its best.
- **Choices (player answers the riddle):**
  1. "The moon—it never lies." → `moonlit_path`, `set_flags: ["answered_david"]`
  2. "A troll's lantern—the louder the better." → `david_mock_2`
  3. "Your singing hat." → `david_mock_2`

### 14. `david_mock_2`

- **Background:** `bg_village_square.png` | **Tint:** `[40, 56, 70]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`worried`), `david` at `center` (`cheerful`)
- **Lines:**
  1. narration: David cackles and nearly drops his pipe. The chicken fluffs its feathers in secondhand embarrassment.
  2. `david` (`cheerful`): Wrong! I asked what lights the honest road, not what steals my lunch or sings in my hat! Look up, knight—the sky has been dropping hints all night.
  3. `krikri` (`worried`): The sky doesn't have feet or manners...
  4. `david` (`sheepish`): Exactly! Now try again, or take the loud path and let the trolls grade you.
- **Choices:**
  1. "Try the second riddle again." → `david_riddle_2`
  2. "Give up and follow the loudest singing." → `troll_glade`

### 15. `forest_fork`

- **Background:** `bg_forest_fork.png` | **Tint:** `[18, 34, 28]` | **Music:** `forest_wind.ogg`
- **Staged:** `krikri` at `center` (`neutral`)
- **Lines:**
  1. narration: The trees close over the path like a curtain. One trail glows with soft lantern light; the other rings with snorting laughter and the clatter of wooden clubs.
  2. `krikri` (`neutral`): A quiet light or a loud argument. Nicolas would say the loud one is definitely a trap.
  3. narration: Somewhere in the branches, a night bird laughs at her.
- **Choices:**
  1. "Follow the warm lantern light." → `louloute_glade_1`
  2. "Follow the laughter and snarls." → `troll_glade`

### 16. `moonlit_path`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[26, 38, 62]` | **Music:** `moonlit_music.ogg`
- **Staged:** `krikri` at `center` (`neutral`)
- **Lines:**
  1. narration: The moonlight gathers on the path like spilled silver. The trees thin into a round clearing where a small figure sits behind a folding table, shuffling cups.
  2. `krikri` (`neutral`): A table in the middle of a forest. That's either a trap or a very ambitious picnic.
- **Transition:** `next_scene: "loris_meet"`

### 17. `loris_meet`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[30, 40, 68]` | **Music:** `gambler_tune.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `loris` at `right` (`grin`)
- **Lines:**
  1. `loris` (`grin`): A customer! Welcome, tall knight! I am Loris, humble elf, honest gambler, and owner of the second-finest table in the forest.
  2. `krikri` (`neutral`): What happened to the finest table?
  3. `loris` (`pout`): My cousin won it. A tragic story. Play a game with me and win it back? One coin to enter—or a good story—and I pay out potions, trinkets, and wisdom of questionable value!
- **Choices:**
  1. "Play his cup game." → `loris_cups`
  2. "Ask what he wants in return." → `loris_talk`
  3. "Decline politely and head for the castle." → `castle_gate`

### 18. `loris_talk`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[30, 40, 68]` | **Music:** `gambler_tune.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `loris` at `right` (`grin`)
- **Lines:**
  1. `loris` (`grin`): What do I want? Only the joy of watching someone lose gracefully! And maybe a coin. And perhaps the satisfaction of a clever winner.
  2. `krikri` (`neutral`): That's three things.
  3. `loris` (`neutral`): I am an ambitious elf. The prize today is a Moonwater Tonic—keeps your head clear as a bell, even in a castle full of bad ale.
- **Choices:**
  1. "Play the cup game after all." → `loris_cups`
  2. "Leave him to his cups." → `castle_gate`

### 19. `loris_cups`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[34, 42, 72]` | **Music:** `gambler_tune.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `loris` at `right` (`grin`)
- **Lines:**
  1. narration: Loris sets three wooden cups on the table and hides a moon-white pebble under the middle one. His hands blur into a lively shuffle.
  2. `loris` (`grin`): Watch closely! Left, right, middle, wobble, flourish! Now, where is the moon?
  3. narration: He taps the cups, then taps his heart. The middle cup sits closest to his sleeve, which he is trying very hard not to look at.
- **Choices:**
  1. "Pick the middle cup." → `loris_win`, `set_flags: ["won_tonic", "has_tonic"]`
  2. "Pick the left cup." → `loris_lose`
  3. "Pick the right cup." → `loris_lose`

### 20. `loris_win`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[36, 54, 66]` | **Music:** `gambler_tune.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `loris` at `right` (`grin`)
- **Lines:**
  1. narration: Krikri lifts the middle cup. The moon-white pebble glints underneath, and Loris gasps with theatrical despair.
  2. `loris` (`pout`): Robbed! Fleeced! Out-bluffed by a knight with a straight face! Take your prize, you terrifying woman.
  3. narration: He presses a small silver vial into her hand. The Moonwater Tonic tastes of cold mint and luck.
  4. `krikri` (`smile`): And the table?
  5. `loris` (`grin`): Ah, I'll win it back from my cousin next week. The path to Dame Carcasse is straight ahead—mind the shadows.
- **Transition:** `next_scene: "castle_gate"`

### 21. `loris_lose`

- **Background:** `bg_moonlit_clearing.png` | **Tint:** `[26, 32, 54]` | **Music:** `gambler_tune.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `loris` at `right` (`grin`)
- **Lines:**
  1. narration: Krikri lifts the left cup. It contains a mushroom. The right cup also contains a mushroom, though a much smugger one.
  2. `loris` (`grin`): A classic! The moon was under my heart the whole time—and my heart was under my sleeve! No potion for you, friend, but I'll tell you a secret: the castle's ale is terrible.
  3. `krikri` (`neutral`): Worth knowing.
  4. narration: Loris waves her toward the path to Dame Carcasse, already arranging his cups for the next traveler.
- **Transition:** `next_scene: "castle_gate"`

### 22. `louloute_glade_1`

- **Background:** `bg_louloute_grove.png` | **Tint:** `[24, 44, 42]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `louloute` at `right` (`mystic`)
- **Lines:**
  1. narration: The lantern path ends at a crooked cottage grown into an ancient oak. A witch sits on the porch, reading moonbeams out of a steaming cup.
  2. `louloute` (`mystic`): Sit, red-haired child. The moon has been shouting about you all evening. Very rude of it.
  3. `krikri` (`neutral`): I'm looking for someone. Nicolas. Taken by monsters.
  4. `louloute` (`mystic`): The moon shows a castle with a crown that is not sitting right. When you meet the king, speak softly. He is under a heavy shadow.
  5. `louloute` (`warm`): And an old friend of mine may have turned to evil. If you see a red-haired stranger whose face is all darkness, remember: the voice you know is not the hand that holds it.
- **Choices:**
  1. "Ask who this old friend is." → `louloute_1_warning`, `set_flags: ["met_louloute"]`
  2. "Thank her and take the road to Dame Carcasse." → `castle_gate`, `set_flags: ["met_louloute"]`

### 23. `louloute_1_warning`

- **Background:** `bg_louloute_grove.png` | **Tint:** `[22, 38, 46]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`worried`), `louloute` at `right` (`neutral`)
- **Lines:**
  1. `krikri` (`worried`): Who is this old friend?
  2. `louloute` (`mystic`): His name is D. He was the cleverest child in the wood, and the moon loved him. Then he decided he would rather own the light than share it.
  3. `louloute` (`warm`): He hides his face behind shadow now. Never trust a red-haired man who will not show it.
  4. `krikri` (`determined`): Red hair and no face. I'll remember.
- **Transition:** `next_scene: "castle_gate"`

### 24. `troll_glade`

- **Background:** `bg_troll_glade.png` | **Tint:** `[38, 42, 26]` | **Music:** `troll_drums.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: A pack of lumpy trolls tumbles out from behind the rocks. They are short, wide, and smell like a cellar that has learned to argue.
  2. narration: Troll: "Hey, shiny knight! Your helmet looks like a soup pot that failed!"
  3. narration: Troll: "And your friend's beard looks like a squirrel moved in and started a family!"
  4. `guigui` (conditional):
     - If `companions_joined`: `guigui` (`sneaky`): That's weirdly specific.
     - If not `companions_joined`: narration: From behind a boulder at the edge of the clearing, Guigui's voice squeaks: "That's weirdly specific!" A bush rustles, and Benoit whispers, "Shh, she'll hear us!"
  5. narration: The trolls cackle and bang their clubs on the rocks, blocking the path to Dame Carcasse.
- **Choices:**
  1. "Out-joke the trolls." → `troll_insult_win`, `set_flags: ["beat_trolls"]`
  2. "Draw your sword and charge." → `troll_fight`, `set_flags: ["fought_trolls"]`
  3. "Slip away toward the lantern light." → `louloute_glade_1`

### 25. `troll_insult_win`

- **Background:** `bg_troll_glade.png` | **Tint:** `[44, 50, 30]` | **Music:** `troll_drums.ogg`
- **Staged:** `krikri` at `left` (`smile`), `benoit` at `center` (`friendly`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. `krikri` (`smile`): At least I have a helmet. You three look like three dumplings that lost a fight with a pot of glue!
  2. narration: The trolls gasp. One clutches its chest. Another sits down heavily, as if shot by a very rude arrow.
  3. narration: Troll: "She... she used our own insult against us! And it was better! Run away!"
  4. `benoit` (conditional):
     - If `companions_joined`: `benoit` (`friendly`): A duel of wits! Guigui, write that down. We must tell the king.
     - If not `companions_joined`: narration: From behind the boulder, Benoit's voice booms: "A duel of wits! Guigui, write that down. We must tell the king!" A bush frantically shushes him.
  5. `guigui` (conditional):
     - If `companions_joined`: `guigui` (`sneaky`): I'm writing "trolls cried like onions."
     - If not `companions_joined`: narration: From a little farther away, Guigui's voice replies: "I'm writing 'trolls cried like onions.'" The bush sneezes.
- **Transition:** `next_scene: "castle_gate"`

### 26. `troll_fight`

- **Background:** `bg_troll_glade.png` | **Tint:** `[44, 30, 22]` | **Music:** `troll_brawl.ogg`
- **Staged:** `krikri` at `left` (`determined`), `benoit` at `center` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: Krikri charges with her sword held high. The trolls swing wildly with their clubs, missing by a comfortable margin and hitting each other three times.
  2. narration: She knocks one club into a pond, another troll into a bush, and the third troll turns out to be two trolls standing under one hat.
  3. `guigui` (conditional):
     - If `companions_joined`: `guigui` (`sneaky`): Now that's a headline! "Knight defeats trolls; hat surrenders."
     - If not `companions_joined`: narration: From the safety of a very distant bush, Guigui calls out: "Now that's a headline! 'Knight defeats trolls; hat surrenders.'" The bush ducks behind a rock.
  4. `benoit` (conditional):
     - If `companions_joined`: `benoit` (`boastful`): I helped by standing heroically out of the way!
     - If not `companions_joined`: narration: From somewhere in the undergrowth, Benoit adds: "I helped by standing heroically out of the way!" A helmet hastily disappears behind a fern.
- **Transition:** `next_scene: "castle_gate"`

### 27. `castle_gate`

- **Background:** `bg_castle_gate.png` | **Tint:** `[36, 34, 48]` | **Music:** `castle_fanfare.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `benoit` at `center` (`boastful`), `guigui` at `right` (`sneaky`). If `companions_joined` is unset, Benoit and Guigui are initially hidden offstage/behind cover until Krikri calls them out; use a hidden variant scene if the engine cannot reveal characters mid-scene.
- **Lines:**
  1. narration: On the northern hill stands Dame Carcasse, a castle built from black stone and stubbornness. Its banners snap in the wind like laundry with opinions.
  2. **If not `companions_joined`** — narration: Behind Krikri, a bush hisses loudly. Two helmets peek over a boulder—Benoit and Guigui, trying to look as if they were not following her all along.
  3. **If not `companions_joined`** — `krikri` (`neutral`): You two can come out now. I don't bite.
  4. **If not `companions_joined`** — `benoit` (`boastful`): We weren't hiding! We were... tactically admiring the shrubbery.
  5. **If not `companions_joined`** — `guigui` (`sneaky`): She said she won't bite. That's practically a royal invitation.
  6. `benoit` (`boastful`): Dame Carcasse! I once guarded that gate for a whole afternoon. Nothing happened, and it was glorious.
  7. `guigui` (`sneaky`): You fell asleep, and a goose ate your lunch. Shall I tell the king that part too?
  8. narration: An advisor in a very tall hat appears on the steps and sweeps past them. Guards quietly steer Benoit and Guigui toward the guardhouse.
  9. `emilien` (`smug`): A foreign knight! His Majestic Radiance will want to meet you. Step inside—mind the drawbridge, it bites.
- **Transition:** `next_scene: "emilien_welcome"`

### 28. `emilien_welcome`

- **Background:** `bg_castle_hall.png` | **Tint:** `[48, 38, 34]` | **Music:** `castle_hall.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `emilien` at `right` (`smug`)
- **Lines:**
  1. narration: The gate of Dame Carcasse groans open. Benoit and Guigui are whisked off to the guardhouse to polish their armor—whether they like it or not.
  2. `emilien` (`smug`): Welcome, foreign knight! I am Emilien, advisor to His Majestic Radiance, the king of this realm. You look thirsty.
  3. `krikri` (`neutral`): I look like a knight with urgent news.
  4. `emilien` (`smug`): Urgent news is best delivered after a friendly drinking contest. House rule. The king adores a champion.
  5. narration: A servant sets down two enormous mugs, a jug of ale, and one small potted fern.
- **Choices (MINIGAME branch):**
  1. "Accept Emilien's drinking challenge." → `drinking_game_1`
  2. "Palm the moonwater tonic and drink safely." → `drinking_game_tonic`, `set_flags: ["sober", "used_tonic"]`, `requires: ["has_tonic"]`
  3. "Refuse and draw your sword." → `fight_emilien`

### 29. `drinking_game_1`

- **Background:** `bg_castle_hall.png` | **Tint:** `[52, 36, 28]` | **Music:** `drinking_song.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `emilien` at `right` (`smug`)
- **Lines:**
  1. narration: Emilien drinks the first mug in one long gulp and slams it down. Froth leaps into the air.
  2. `emilien` (`smug`): Your turn, Dame Knight. Bottoms up—unless the sea air has weakened your grip?
  3. narration: The second mug arrives. The potted fern watches with what might be hope.
- **Choices:**
  1. "Down the mug and call for another." → `drinking_game_2`
  2. "Pour half into the potted fern." → `drinking_game_sober`, `set_flags: ["sober"]`

### 30. `drinking_game_2`

- **Background:** `bg_castle_hall.png` | **Tint:** `[54, 32, 26]` | **Music:** `drinking_song.ogg`
- **Staged:** `krikri` at `left` (`tipsy`), `emilien` at `right` (`tipsy`)
- **Lines:**
  1. narration: Emilien's second mug wobbles like a ship in a storm. He squints at Krikri and misses his own mouth once.
  2. `emilien` (`tipsy`): Ha! You... you have the head of a... a large-headed thing. Round two!
  3. narration: The third mug is placed between them. The room is beginning to feel pleasantly warm.
- **Choices:**
  1. "Finish the second mug." → `drinking_game_drunk`, `set_flags: ["drunk"]`
  2. "Set the mug down and claim victory." → `drinking_game_sober`, `set_flags: ["sober"]`

### 31. `drinking_game_sober`

- **Background:** `bg_castle_hall.png` | **Tint:** `[46, 42, 46]` | **Music:** `drinking_song.ogg`
- **Staged:** `krikri` at `left` (`smile`), `emilien` at `right` (`tipsy`)
- **Lines:**
  1. narration: Emilien drains his share and slumps sideways with a happy sigh. Krikri's head stays wonderfully clear.
  2. `emilien` (`tipsy`): Unfair... entirely unfair... I declare you the court champion of ale!
  3. narration: He pulls a bell rope, announcing her victory to the entire castle.
- **Transition:** `next_scene: "throne_sober"`

### 32. `drinking_game_drunk`

- **Background:** `bg_castle_hall.png` | **Tint:** `[60, 30, 28]` | **Music:** `drinking_song.ogg`
- **Staged:** `krikri` at `left` (`tipsy`), `emilien` at `right` (`tipsy`)
- **Lines:**
  1. narration: The third mug goes down easily—too easily. Krikri grins at the ceiling, which is definitely swaying.
  2. `emilien` (`tipsy`): A worthy champion! Come, come, the king must meet... hic... the ceiling... I mean the king!
  3. narration: Emilien presents her with a grand flourish as the room tilts gently under her boots.
- **Transition:** `next_scene: "throne_drunk"`

### 33. `drinking_game_tonic`

- **Background:** `bg_castle_hall.png` | **Tint:** `[38, 48, 58]` | **Music:** `moon_chime.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `emilien` at `right` (`smug`)
- **Lines:**
  1. narration: While Emilien turns to fetch another mug, Krikri uncorks the moonwater tonic and empties it into her drink. The ale turns faintly silver.
  2. `emilien` (`smug`): A toast to Dame Carcasse! May your liver be as brave as your sword!
  3. narration: Emilien collapses happily on his third mug. Krikri sets hers down without a single hiccup, clear as moonlight.
- **Transition:** `next_scene: "throne_sober"`

### 34. `fight_emilien`

- **Background:** `bg_castle_hall.png` | **Tint:** `[48, 26, 24]` | **Music:** `duel_horns.ogg`
- **Staged:** `krikri` at `left` (`determined`), `emilien` at `right` (`smug`)
- **Lines:**
  1. narration: Krikri declines the drinking contest in the traditional fashion: by drawing her sword and pointing it at the ale mugs.
  2. `emilien` (`smug`): A duel! Splendid! I once fought a barrel and won on points.
  3. narration: Emilien seizes a ceremonial rapier and knocks over two chairs. The potted fern takes cover behind a pillar.
- **Choices (FIGHT):**
  1. "Disarm him with a flourish." → `fight_emilien_win`, `set_flags: ["fought_emilien", "sober"]`
  2. "Tackle him into the ale barrel." → `fight_emilien_win`, `set_flags: ["fought_emilien", "sober"]`

### 35. `fight_emilien_win`

- **Background:** `bg_castle_hall.png` | **Tint:** `[42, 38, 44]` | **Music:** `duel_horns.ogg`
- **Staged:** `krikri` at `left` (`smile`), `emilien` at `right` (`defeated`)
- **Lines:**
  1. narration: Emilien sprawls beside the ale barrel, hoisting his rapier in surrender and laughing too hard to stand.
  2. `emilien` (`defeated`): Excellent form! Brutal, but excellent! I haven't been beaten this well since the royal tournament.
  3. narration: He straightens his collar, offers Krikri his arm, and leads her to the throne room to meet the king.
- **Transition:** `next_scene: "throne_sober"`

### 36. `throne_drunk`

- **Background:** `bg_throne_room.png` | **Tint:** `[50, 34, 42]` | **Music:** `castle_hall.ogg`
- **Staged:** `krikri` at `left` (`tipsy`), `roro` at `center` (`neutral`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Emilien presents a very swaying Krikri to the king. She hears his name for the first time—King Roro—as the court falls silent and quietly bets on whether she will curtsy or fall over.
  2. `roro` (`neutral`): A foreign knight, smelling of my best ale. What do you think, Nicolas? Shall we crown her or roll her to the stables?
  3. narration: Krikri's head snaps up at the name. A young man in dark robes steps into the torchlight beside the throne—it is Nicolas.
  4. `krikri` (`tipsy`): Nicolas?! What are you doing here? And why does the room have two of you?
  5. `nicolas` (`controlled`): She is a danger to your reign, sire. Put her in the prison until morning.
  6. `krikri` (`tipsy`): Prison? B-but I haven't even had dessert...
  7. narration: The guards take her by both arms. She does not remember the cell being this dizzy.
- **Transition:** `next_scene: "prison_cell"`

### 37. `throne_sober`

- **Background:** `bg_throne_room.png` | **Tint:** `[42, 34, 52]` | **Music:** `castle_hall.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `roro` at `center` (`intrigued`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Emilien presents Krikri to the king. She hears his name for the first time—King Roro—as he leans forward, suddenly very interested in the foreign knight.
  2. `roro` (`intrigued`): Red hair, steady eyes, and you out-drank my advisor. Where has Dame Carcasse been hiding you?
  3. narration: Roro reaches for his cup—and his hand shakes. The hall goes cold.
  4. `roro` (`weak`): Nicolas... I feel... cold. My head...
  5. narration: A young man in dark robes steps out from behind the throne. Krikri's breath catches—it is Nicolas.
  6. `krikri` (`determined`): Nicolas?! What have they done to you?
  7. `nicolas` (`controlled`): She is the reason the king feels ill! The foreign knight has cursed him—seize her and take her to the prison at once!
  8. `krikri` (`determined`): Wait—who gave you the right to command a king?
  9. narration: The guards seize her before she can reach the throne. Nicolas watches with a smile that does not reach his eyes.
- **Transition:** `next_scene: "prison_cell"`

### 38. `prison_cell`

- **Background:** `bg_prison.png` | **Tint:** `[18, 22, 30]` | **Music:** `dungeon_drip.ogg`
- **Staged:** `krikri` at `center` (`worried`; use `tipsy` if `drunk`)
- **Lines:**
  1. narration: The cell is cold, narrow, and decorated in early dungeon. Somewhere down the hall, a guard snores with professional dedication.
  2. `krikri` (`worried`): No Nicolas. No king. No plan. Wonderful. First thing I need is a way out.
  3. **If `drunk`** — narration: A hangover slams through her skull like a troll drum. She remembers the third mug and deeply regrets the second.
  4. **If `drunk`** — `krikri` (`tipsy`): Next time I save a kingdom, I'm stopping at two mugs. Maybe one.
  5. narration: A loose iron ring lies beside the guard's stool, just out of reach. A cracked stone shifts under her boot.
- **Choices (QTE step 1):**
  1. "Catch the guard's key ring before it drops." → `prison_qte_2`, `set_flags: ["qte_catch"]`
  2. "Pry the loose stone from the wall." → `prison_qte_2`, `set_flags: ["qte_pry"]`

### 39. `prison_qte_2`

- **Background:** `bg_prison.png` | **Tint:** `[16, 20, 28]` | **Music:** `dungeon_drip.ogg`
- **Staged:** `krikri` at `center` (`determined`)
- **Lines:**
  1. narration: Quick! The guard snorts and shifts on his stool. The cell door creaks open a finger's width.
  2. `krikri` (`determined`): Quiet feet, Krikri. Think of Nicolas. Think of dessert.
  3. narration: Torchlight sweeps across the corridor. Two guards are coming—one carrying a very loud bunch of keys.
- **Choices (QTE step 2):**
  1. "Roll behind the ale cart." → `prison_corridor`
  2. "Hide inside the empty armor stand." → `prison_corridor`

### 40. `prison_corridor`

- **Background:** `bg_prison.png` | **Tint:** `[20, 24, 32]` | **Music:** `dungeon_drip.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. narration: The guards rumble past. Krikri, already free of her cell, slips through the corridor—and nearly collides with a familiar scrawny figure creeping out from behind a suit of armor with a ring of stolen keys and a tray of bread.
  2. `guigui` (`neutral`): Krikri?! By Benoit's beard—I was just coming to rescue you! How did you get out? Did you pick the lock? I had a whole plan!
  3. `krikri` (`neutral`): Loose stone, quick hands, and a sleepy guard. You were saying?
  4. `guigui` (`sneaky`): I borrowed the guard's keys, some bread, and a plan—well, half a plan. Never mind! Listen: Nicolas has been in this kingdom since last month. The king has been strange around him, and the trolls have been everywhere since he arrived.
  5. `guigui` (`friendly`): Save the kingdom, and I'll swear on Benoit's beard that the crown will help you find your friend. Please? I've already picked out a heroic ballad.
- **Choices:**
  1. "I'll save the kingdom. What do you need me to do?" → `quest_accept`, `set_flags: ["accepted_quest"]`
  2. "No. I only came for Nicolas." → `quest_decline`, `set_flags: ["declined_quest"]`

### 41. `quest_accept`

- **Background:** `bg_prison.png` | **Tint:** `[22, 28, 36]` | **Music:** `dungeon_drip.ogg`
- **Staged:** `krikri` at `left` (`determined`), `guigui` at `right` (`friendly`)
- **Lines:**
  1. narration: Guigui straightens his coat, points toward the servant stairs, and then gestures to a trail of tiny lantern lights glowing beyond the castle wall.
  2. `guigui` (`friendly`): Follow those lanterns through the wood and they'll take you straight to Louloute, the moon witch. She's the only one who can tell you how to break the king's spell—she's better at explaining impossible things than I am.
  3. `krikri` (`determined`): Then I'll find Louloute. And then I'll have a long, loud talk with Nicolas.
  4. `guigui` (`sneaky`): Take the servant stairs first. The guards never use them because the stairs complain.
- **Transition:** `next_scene: "louloute_direct"`

### 42. `quest_decline`

- **Background:** `bg_prison.png` | **Tint:** `[18, 20, 28]` | **Music:** `dungeon_drip.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `guigui` at `right` (`sneaky`)
- **Lines:**
  1. `krikri` (`neutral`): I'm sorry. I didn't come to save a kingdom. I came for Nicolas—I can still reason with him.
  2. `guigui` (`sneaky`): Reason with him? He's under a shadow, and the trolls are everywhere!
  3. `krikri` (`worried`): The trolls are another problem. I don't want to deal with them. I just need a way to get close to Nicolas.
  4. `guigui` (`friendly`): Then get out of this castle while you still can. Go back to Le Trépord and think—but don't take too long.
  5. `krikri` (`neutral`): Then back to Le Trépord it is.
- **Transition:** `next_scene: "castle_escape"`

### 43. `castle_escape`

- **Background:** `bg_castle_gate.png` | **Tint:** `[28, 30, 44]` | **Music:** `forest_wind.ogg`
- **Staged:** `krikri` at `center` (`neutral`)
- **Lines:**
  1. narration: Krikri slips down the complaining servant stairs and out through a side door of Dame Carcasse. Nobody stops her; one guard merely waves at what he assumes is a very tall laundry basket.
  2. narration: By the time the moon is high, she is back in Le Trépord, pacing beside the well and trying to prepare a plan to approach Nicolas without the trolls or the royal guard getting in her way.
  3. `krikri` (`determined`): First, find a way to talk to Nicolas. Second, avoid every troll in the forest. Third—
  4. narration: A cheerful wooden flute starts up somewhere nearby. The tune is loud, bouncy, and deeply committed to ruining her concentration.
  5. `krikri` (`worried`): Not now. Not the singing hat.
- **Transition:** `next_scene: "back_to_david"`

### 44. `back_to_david`

- **Background:** `bg_village_square.png` | **Tint:** `[32, 42, 56]` | **Music:** `david_pipe.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `david` at `center` (`cheerful`)
- **Lines:**
  1. narration: David sits on the well, playing his wooden pipe with tremendous enthusiasm. Each note lands on Krikri's plan like a dropped spoon.
  2. `krikri` (`worried`): David, I am trying to plan how to reach Nicolas. Your music is drilling a hole through my thoughts.
  3. `david` (`cheerful`): Then my work here is done! I was just composing a song about you: "The Strong Red-Headed Knight."
  4. `krikri` (`neutral`): I need a way to approach Nicolas—and I don't want to deal with the trolls. Do you know someone who can help?
  5. `david` (`sheepish`): There is one person. Louloute, the moon witch in the wood, knows paths that don't show up on maps. I know the lantern path to her grove.
  6. narration: He plays three soft notes, and a trail of fireflies lifts from the well toward the forest.
  7. `david` (`cheerful`): Follow the flickers. And when you see Louloute, tell her David owes her a rhubarb pie and one apology.
- **Transition:** `next_scene: "louloute_via_david"`

### 45. `louloute_direct`

- **Background:** `bg_louloute_grove.png` | **Tint:** `[26, 46, 48]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `louloute` at `right` (`mystic`)
- **Lines:**
  1. narration: The lantern path leads Krikri back to the crooked cottage. Louloute is waiting on the porch with her cup of moonbeams, as if she never moved.
  2. `louloute` (`mystic`): Guigui sent you, and empty-handed—good. A king's curse will not be broken by anything in a servant's pocket.
  3. `krikri` (`neutral`): He said you're the only one who can tell me how to break the king's spell.
  4. `louloute` (`warm`): A Moonwater Antidote. It takes moonwater, a circle of moonlight, and Loris's lucky hands to stir it. My old friend D. has been whispering through Nicolas—cut the puppet's strings and the shadow will show its face.
  5. `louloute` (`mystic`): Come. We will brew it now, and then you will wake your king.
- **Transition:** `next_scene: "potion_ritual"`

### 46. `louloute_via_david`

- **Background:** `bg_louloute_grove.png` | **Tint:** `[24, 42, 46]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `louloute` at `right` (`mystic`)
- **Lines:**
  1. narration: Fireflies dance ahead of Krikri and stop at the crooked cottage in the oak. Louloute looks up from her moon-reading and smiles as if she has been expecting her for years.
  2. `louloute` (`warm`): David sent you. I can hear his bad conscience from here. He is kind, even when he is fibbing.
  3. `krikri` (`neutral`): I need to reach Nicolas. And the king is under some spell.
  4. `louloute` (`mystic`): Then we will brew a Moonwater Antidote—moonwater, moonlight, and Loris's lucky hands to stir. My old friend D. is pulling Nicolas's strings; free the king and we may free your friend too.
  5. `louloute` (`warm`): Come, red-haired knight. The gambling elf is already complaining about being late to a ritual he hasn't been invited to yet.
- **Transition:** `next_scene: "potion_ritual"`

### 47. `potion_ritual`

- **Background:** `bg_louloute_grove.png` | **Tint:** `[30, 48, 58]` | **Music:** `moon_chime.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `louloute` at `center` (`mystic`), `loris` at `right` (`grin`)
- **Lines:**
  1. narration: Louloute clears a circle in the grass and sets out a bowl of moonwater, three cups, and one very serious-looking spoon. From the trees trots Loris, clutching his folding table like a shield.
  2. `loris` (`grin`): Did someone call for a legally distinct ritual? I brought my lucky cups, my second-finest table, and a fresh batch of moonwater—stirred, not shaken!
  3. `louloute` (`mystic`): Stand there, Loris, and do not gamble with the moon. Now, red-haired knight: a drop of moonwater, a pinch of dawn dew, and a knight's promise. When it flashes silver, the antidote is ready.
  4. narration: Loris tips the moonwater into the bowl. Louloute stirs once, twice, and the mixture flashes silver. She pours it into a small vial and presses it into Krikri's palm.
  5. `louloute` (`warm`): There. One Moonwater Antidote, brewed with moonlight and a little bit of cheating. Pour it on the king's brow and say: "Rise, sun's own fool."
  6. `loris` (`pout`): I wasn't cheating! I was... improving the odds of the moon. Come back and play cards after you save the kingdom—I'll give you a hero's discount.
  7. `krikri` (`smile`): Deal. First, a king to wake.
- **Transition:** `next_scene: "free_roro"`

### 48. `free_roro`

- **Background:** `bg_throne_room.png` | **Tint:** `[48, 38, 48]` | **Music:** `castle_hall.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`weak`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri reaches the throne room with Louloute's vial hidden in her fist. King Roro sits slumped in his chair while Nicolas stands beside him—and a ring of palace guards closes around her, swords drawn. Guigui and Benoit are conspicuously not among them.
  2. `nicolas` (`controlled`): The foreign knight has come to finish her curse! Guards, seize her!
  3. narration: Guigui and Benoit edge out from behind a pillar, trying very hard to look like they were never on the guards' side. Krikri has a heartbeat to choose.
- **Choices (all lead to the same rescue):**
  1. "Fight your way to the throne." → `free_roro_fight`, `set_flags: ["free_roro_fought"]`
  2. "Yield to Nicolas." → `free_roro_yield`, `set_flags: ["free_roro_yielded"]`
  3. "Argue your case." → `free_roro_argue`, `set_flags: ["free_roro_argued"]`

### 49. `free_roro_fight`

- **Background:** `bg_throne_room.png` | **Tint:** `[54, 36, 38]` | **Music:** `duel_horns.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`weak`), `nicolas` at `right` (`controlled`). Emilien enters with a beer in hand; stage him as an extra placement or offstage voice if the engine caps staging at three positions.
- **Lines:**
  1. narration: Krikri ducks the first guard's sword and shoulders through the circle. Benoit tackles a guard into a tapestry with a heroic apology, Guigui trips another with a serving tray, and Emilien bursts in behind them with a full beer in one hand, fending off a guard with the other.
  2. `emilien` (`tipsy`): House rule! Nobody arrests a guest before the toast—and nobody spills my beer! I knew Nicolas was cursed the day he called my ale "too bubbly" and asked for a glass of water!
  3. `benoit` (`friendly`): For the king! And for not being sent back to the guardhouse!
  4. `guigui` (`sneaky`): I've always wanted to bonk a guard! Ten out of ten, would bonk again!
  5. `nicolas` (`controlled`): Useless fools! Stop her!
  6. narration: The guards tumble like barrels, and Krikri reaches the throne with the vial raised.
- **Transition:** `next_scene: "free_roro_awaken"`

### 50. `free_roro_yield`

- **Background:** `bg_throne_room.png` | **Tint:** `[40, 32, 48]` | **Music:** `shadow_theme.ogg`
- **Staged:** `krikri` at `left` (`worried`), `roro` at `center` (`weak`), `nicolas` at `right` (`controlled`). Emilien helps with a beer in hand (extra placement or offstage voice if staging is capped at three).
- **Lines:**
  1. narration: Krikri slowly raises her hands. Nicolas throws his head back and laughs—a cold, borrowed laugh that does not sound like him.
  2. `nicolas` (`controlled`): The great Krikri, surrendering? How disappointing. Guards, take her sword!
  3. narration: As a guard steps forward, Guigui loudly faints onto the keys, Benoit "accidentally" knocks the guard's sword away while trying to bow, and Emilien, beer in hand, lets his tray clatter across the floor so the guards turn toward the noise. In the confusion, Krikri slips past and reaches the king.
  4. `guigui` (`friendly`): Oops. My heroic faint. For the king!
  5. `benoit` (`boastful`): And that was my extremely noble stumble!
  6. `emilien` (`tipsy`): And I am merely a thirsty advisor who has dropped his beer. Honestly, the real crime here is that Nicolas refuses to drink it—a man who turns down a free beer is clearly plotting something!
- **Transition:** `next_scene: "free_roro_awaken"`

### 51. `free_roro_argue`

- **Background:** `bg_throne_room.png` | **Tint:** `[48, 42, 54]` | **Music:** `castle_hall.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`weak`), `nicolas` at `right` (`controlled`). Emilien backs Krikri up with a beer in hand (extra placement or offstage voice if staging is capped at three).
- **Lines:**
  1. narration: Krikri raises her voice instead of her sword.
  2. `krikri` (`determined`): I came to save your king, not curse him! Nicolas, you're under a spell—you threatened me, ordered my imprisonment, and now you're hiding behind guards!
  3. `guigui` (`friendly`): She's right! Nicolas has been strange since last month—and he made me polish armor for a living!
  4. `benoit` (`boastful`): And I'm a knight of the realm! Even I can tell a puppet when he's shouting orders!
  5. `emilien` (`tipsy`): And I am the king's advisor, beer in hand! I have seen Nicolas act strangely all month—he winces at my ale, drinks nothing but water, and once ordered a salad in a castle! Guards, hear the knight out before arresting anyone.
  6. narration: The guards glance at one another. Nicolas's borrowed smile flickers. In the hesitation, Krikri steps around the nearest sword and reaches the throne.
  7. `nicolas` (`controlled`): Idiots! Stop her!
- **Transition:** `next_scene: "free_roro_awaken"`

### 52. `free_roro_awaken`

- **Background:** `bg_throne_room.png` | **Tint:** `[54, 44, 50]` | **Music:** `moon_chime.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`weak`), `nicolas` at `right` (`controlled`). Emilien cheers from the doorway with his beer in hand (extra placement or offstage voice if staging is capped at three).
- **Lines:**
  1. narration: Krikri uncorks the vial and touches it to Roro's brow.
  2. `krikri` (`determined`): Rise, sun's own fool.
  3. narration: The grey film over his eyes breaks like frost in sunlight.
  4. `roro` (`heroic`): By my crown—what a witch of a headache. Who put a puppet string on my throne?
  5. narration: Roro snatches his long sword from behind the throne, where it has been sulking since his coronation, and lifts it with a grin. Guigui and Benoit cheer from the doorway, and Emilien lifts his beer high without spilling a drop.
  6. `emilien` (`tipsy`): To the king! To the knight! To my family, to Marine, and to this beer—which has bravely survived a coup and is just as important as the other two! Nicolas never even finished his—I should have known he was evil!
  7. `nicolas` (`controlled`): This is not over, Krikri. The shadow remembers you.
  8. narration: Nicolas bolts through a side door toward the old cave at the edge of the wood—the place where the first trolls appeared.
  9. `roro` (`heroic`): You saved my kingdom and my wits, foreign knight. My sword is yours until your friend is free. After him!
- **Transition:** `next_scene: "cave_entrance"`

### 53. `cave_entrance`

- **Background:** `bg_cave.png` | **Tint:** `[24, 22, 32]` | **Music:** `cave_echo.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`heroic`)
- **Lines:**
  1. narration: The cave mouth yawns beneath twisted roots. Broken clubs and abandoned insult signs litter the entrance: "YOUR MOTHER DRESSES YOU FUNNY" and "SOUR MILK FOR KINGS."
  2. `roro` (`heroic`): This is where the first trolls crawled out. The whole place smells like bad decisions.
  3. `krikri` (`determined`): Nicolas is in there. I'll go first—if I'm not back in ten minutes, complain loudly.
  4. `roro` (`heroic`): Ten minutes? I'll give you five and then I'm coming in with the sword and a very stern speech.
- **Transition:** `next_scene: "cave_fight_1"`

### 54. `cave_fight_1`

- **Background:** `bg_cave.png` | **Tint:** `[30, 20, 26]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`determined`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: In the deepest chamber, Nicolas waits with a sword in his hand and a shadow over his face that does not belong to him. His smile is wrong.
  2. `nicolas` (`controlled`): Krikri. You came all this way. D. said you would. He says you arrived too late.
  3. `krikri` (`worried`): Nicolas, listen to me. You hate fighting. You once lost an argument to a loaf of bread.
  4. `nicolas` (`controlled`): That was before. Now I serve the dark face.
  5. narration: He lunges. The clash of blades echoes through the cave like a cracked bell.
- **Choices (FIGHT):**
  1. "Parry his strike and shove him back." → `cave_fight_1_parry`, `set_flags: ["cave_fight_parried"]`
  2. "Duck under his blade and sweep his legs." → `cave_fight_1_sweep`, `set_flags: ["cave_fight_swept"]`

### 55. `cave_fight_1_parry`

- **Background:** `bg_cave.png` | **Tint:** `[32, 20, 26]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`determined`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri catches his blade with a ringing clang and shoves him back into the cave wall. A stalactite rattles somewhere above them.
  2. `nicolas` (`controlled`): Oi! Mind the wall! D. just had that cave decorated in Early Foreboding!
  3. `krikri` (`determined`): Then he can send you the bill.
- **Transition:** `next_scene: "cave_fight_2"`

### 56. `cave_fight_1_sweep`

- **Background:** `bg_cave.png` | **Tint:** `[32, 20, 26]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`determined`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri ducks under his wild swing and sweeps his legs clean out from under him. Nicolas lands flat on his back in a puddle of cave water.
  2. `nicolas` (`controlled`): You vicious woman! You swept my legs like an angry farmhand! D. never said you fought dirty!
- **Transition:** `next_scene: "cave_fight_2"`

### 57. `cave_fight_2`

- **Background:** `bg_cave.png` | **Tint:** `[30, 22, 30]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`worried`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri turns his blade aside and catches him by the sleeve. For one heartbeat, Nicolas's eyes focus—then the shadow tightens around him like a fist.
  2. `nicolas` (`controlled`): Finish it... or run... I can't hold it...
  3. `krikri` (`worried`): I'm not fighting you. I'm fighting that shadow. Hold on, Nicolas.
- **Choices (FIGHT):**
  1. "Pin his sword arm without wounding him." → `cave_fight_2_pin`, `set_flags: ["cave_fight_pinned"]`
  2. "Call his name and remind him of home." → `cave_fight_2_name`, `set_flags: ["cave_fight_named"]`

### 58. `cave_fight_2_pin`

- **Background:** `bg_cave.png` | **Tint:** `[30, 22, 30]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`worried`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri twists the sword out of his hand and pins his arm against the cave wall. Nicolas squawks like a scandalized goose.
  2. `nicolas` (`controlled`): Ow! That's my sword arm! Do you know how long it took to get a sword arm this dramatic?
  3. `krikri` (`worried`): Nicolas, I know you're in there. Stop letting that shadow do your talking.
- **Transition:** `next_scene: "louloute_arrives"`

### 59. `cave_fight_2_name`

- **Background:** `bg_cave.png` | **Tint:** `[30, 22, 30]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`worried`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Krikri lets the sword fall and calls his name—really calls it, the way she used to across the market square. Nicolas freezes.
  2. `nicolas` (`controlled`): Don't... don't say my name like that. It makes the shadow itch.
  3. `krikri` (`determined`): Good. Then I'll say it again. Nicolas. Nicolas. Nicolas.
  4. narration: For one heartbeat, his sword tip drops—and then the dark ribbons tighten around him.
- **Transition:** `next_scene: "louloute_arrives"`

### 60. `louloute_arrives`

- **Background:** `bg_cave.png` | **Tint:** `[30, 34, 50]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`worried`), `louloute` at `center` (`mystic`), `nicolas` at `right` (`controlled`)
- **Lines:**
  1. narration: Moonlight spills into the cave as Louloute steps out of a swirl of fireflies, her wooden staff tapping the stone.
  2. `louloute` (`mystic`): Hold him still, knight. The shadow on him belongs to my old friend, and I have been waiting a long time to scold it.
  3. narration: She draws a circle of silver light around Nicolas and whispers to the moon. The dark ribbons around him snap one by one, hissing like wet fire.
  4. `nicolas` (`free`): Krikri? ... Why does my head feel like a troll sat on it?
  5. `krikri` (`smile`): Long story. Very bad tavern food. I'll tell you after we deal with the shadow.
  6. narration: The cave floor trembles. From the darkness behind them comes a laugh like a door dragging over stone.
- **Transition:** `next_scene: "d_appears"`

### 61. `d_appears`

- **Background:** `bg_cave.png` | **Tint:** `[22, 14, 26]` | **Music:** `shadow_theme.ogg`
- **Staged:** `krikri` at `left` (`determined`), `d.` at `center` (`neutral`), `roro` at `right` (`heroic`)
- **Lines:**
  1. narration: He steps into the lantern light—red hair like a warning, face lost in a black shadow that never lifts. D. The maker of trolls, the voice in the dark.
  2. `d.` (`neutral`): Little moon-witch, meddling knight. I was the original troll—the first voice to mock your kind from the dark—and I built the rest in my own image. I turned your friend into a puppet, and still you stand in my cave.
  3. `d.` (`neutral`): I took your friend and laid every trail through this kingdom to lure you here—alone, tired, and far from your own country. A red-haired knight would make a magnificent pet.
  4. `roro` (`heroic`): You picked the wrong kingdom, trollish shadow! Let me show you how a king—
  5. narration: Roro charges. D. flicks one dark finger, and the king skids backward across the stone, sword ringing against the wall.
  6. `d.` (`neutral`): Kings break. Trolls obey. Only a knight's true strike can end me, and no knight has ever—
  7. `krikri` (`determined`): Then it's a good thing you've never met a foreign knight who belongs to no one—and who has a very bad headache.
- **Choices (FINAL FIGHT; each changes how D. is dealt with):**
  1. "Step between D. and your friends, sword high." → `d_destroyed`, `set_flags: ["destroyed_d"]`
  2. "Let Louloute take back D.'s powers." → `d_redeemed`, `set_flags: ["redeemed_d"]`

### 62. `d_destroyed`

- **Background:** `bg_cave.png` | **Tint:** `[36, 20, 26]` | **Music:** `cave_battle.ogg`
- **Staged:** `krikri` at `left` (`determined`), `d.` at `center` (`neutral`), `roro` at `right` (`heroic`)
- **Lines:**
  1. narration: Krikri raises her sword and steps between D. and her friends. The cave goes quiet except for the drip of water.
  2. `roro` (`heroic`): DO IT!
  3. `d.` (`neutral`): You would strike me? Then strike true—
  4. narration: Krikri's blade cuts through the dark shadow around him. D.'s red hair flares like a warning flame; his face is never revealed, even as the shadow begins to break apart.
  5. `d.` (`neutral`): You vicious woman...
  6. narration: His laugh crumbles into smoke, and the last of the shadow scatters into sparks. The only things left behind are a faint smell of bad ale and a very offended echo.
- **Transition:** `next_scene: "d_defeated"`

### 63. `d_redeemed`

- **Background:** `bg_cave.png` | **Tint:** `[32, 36, 52]` | **Music:** `witch_moon.ogg`
- **Staged:** `krikri` at `left` (`determined`), `louloute` at `center` (`mystic`), `d.` at `right` (`neutral`)
- **Lines:**
  1. narration: Krikri doesn't strike. She lets Louloute's moonlight flow past her blade into the dark around D. Louloute lifts her staff, and the shadow shrinks away from him like a scolded cat.
  2. `louloute` (`mystic`): That is enough, old friend. You wanted power; I am taking it back. All of it.
  3. `d.` (`neutral`): No—wait! I had a whole dramatic villain speech prepared!
  4. narration: His power drains into the moonlight, leaving only a thin grey shadow wrapped across his face—never revealed, even now. Louloute takes him firmly by the ear.
  5. `louloute` (`warm`): You are coming back to the wood to redeem yourself. We will start with weeding my garden and apologizing for all the trolls you fed.
  6. `d.` (`neutral`): Not the garden... anything but the garden...
  7. `krikri` (`smile`): I'll leave him to you, Louloute. Something tells me he's in good hands.
  8. narration: Louloute marches D. off toward the forest, lecturing him about manners. The cave feels lighter already.
- **Transition:** `next_scene: "d_defeated"`

### 64. `d_defeated`

- **Background:** `bg_cave.png` | **Tint:** `[44, 36, 44]` | **Music:** `victory_theme.ogg`
- **Staged:** `krikri` at `left` (`determined`), `roro` at `center` (`heroic`), `nicolas` at `right` (`free`)
- **Lines:**
  1. narration: With D.'s hold broken, the cave seems much smaller and far less dramatic. Around them, the remaining trolls blink, drop their clubs, and suddenly remember they were supposed to be guarding a bridge somewhere.
  2. `nicolas` (`free`): Krikri. You came for me.
  3. `krikri` (`smile`): Of course I did. Someone has to keep you out of trouble.
  4. `roro` (`heroic`): The kingdom is free, the trolls are unemployed, and I owe you a feast, Dame Krikri.
- **Transition:** `next_scene: "roro_asks_out"`

### 65. `roro_asks_out`

- **Background:** `bg_feast.png` | **Tint:** `[50, 40, 42]` | **Music:** `feast_theme.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `roro` at `center` (`intrigued`)
- **Lines:**
  1. narration: Back at Dame Carcasse, the great hall is already filling with music, roast pheasant, and one very apologetic Emilien carrying a tray of mugs.
  2. narration: Roro plucks two foaming beers from Emilien's tray, presses one into Krikri's hand, and raises the other with a hopeful grin.
  3. `roro` (`intrigued`): Dame Krikri... I have faced a trollish shadow today and a very bad headache, and I find I am still nervous asking this.
  4. `roro` (`smitten`): Would you join me for a promenade on the battlements after the feast?
  5. `krikri` (`neutral`): You did just help rescue my best friend and lend me a sword. I should at least consider it.
  6. narration: Around them, Nicolas grins, Benoit pretends not to listen, and Guigui is already taking bets.
- **Choices:**
  1. "Yes—I'd like that." → `ending_yes`
  2. "No—but I'd be proud to call you a friend." → `ending_no`

### 66. `ending_yes` (ending)

- **Background:** `bg_feast.png` | **Tint:** `[56, 44, 44]` | **Music:** `feast_theme.ogg`
- **Staged:** `krikri` at `left` (`smile`), `roro` at `center` (`smitten`), `nicolas` at `right` (`free`)
- **Ending:** `ending: true`, `ending_title: "Ending: A Crown and a Red Plume"`
- **Lines:**
  1. narration: That evening, Dame Carcasse throws open its doors. Benoit sings badly, Guigui pockets the silverware, and Nicolas laughs at every joke.
  2. narration: Krikri eats and drinks with everyone at the long table, her red hair bright in the torchlight.
  3. `roro` (`smitten`): To the knight who broke a trollish shadow and stayed for the feast.
  4. narration: Krikri raises her cup and looks at Roro across the table—and for once, she does not look away.
  5. narration: Before the next full moon, Dame Carcasse crowns its first queen: Krikri, red hair bright beneath a slightly crooked crown, with a king beside her who still asks for more roast pheasant.

### 67. `ending_no` (ending)

- **Background:** `bg_feast.png` | **Tint:** `[46, 40, 44]` | **Music:** `feast_theme.ogg`
- **Staged:** `krikri` at `left` (`neutral`), `roro` at `center` (`neutral`), `nicolas` at `right` (`free`)
- **Ending:** `ending: true`, `ending_title: "Ending: Friends of the Realm"`
- **Lines:**
  1. narration: That evening, Dame Carcasse throws open its doors. Benoit sings badly, Guigui pockets the silverware, and Nicolas laughs at every joke.
  2. narration: Krikri eats and drinks with everyone at the long table, her red hair bright in the torchlight.
  3. `krikri` (`smile`): To friends, good food, and kings who learn to share the cheese.
  4. narration: Krikri raises her cup and looks at Roro—a friend, a king, and a truly terrible dancer—with a warm and steady smile.

## Asset handoff checklist

- [ ] 13 backgrounds in `assets/backgrounds/` (see table above)
- [ ] 31 character sprites in `assets/sprites/` (see expression table; `neutral` fallbacks recommended for `david`, `emilien`, `nicolas`)
- [ ] Optional 21 audio placeholders in `assets/audio/` (metadata only for now)
- [ ] Confirm supplied asset filenames match the tables; update both this document and the future
      `scripts/story.json` if names differ

## Next-session implementation steps

1. Replace `scripts/story.json` with the 67 scenes above, adding the French text from
   `docs/storyboard.fr.md` alongside the English text. Keep exact scene IDs, speaker IDs,
   character IDs, flag names, and `requires`/`set_flags` values so branches stay consistent.
2. Ensure `"title"` is `Krikri's Tales` / `Les Contes de Krikri`, `"subtitle"` uses the
   localized values above, and `"start_scene": "village_arrival"`.
3. Add the characters map with localized display names, RGB colors, and `sprites` filename maps.
4. Implement the bilingual text resolution and UI string catalog described in the Localization
   section, including `KKTALE_LOCALE` support and an English/French title-screen toggle.
5. Drop supplied backgrounds and sprites into `assets/backgrounds/` and `assets/sprites/`;
   missing files fall back to placeholders and the game remains playable.
6. Verify all routes:
   - bar outcomes: drink, slap Benoit/Guigui duel, Guigui fight/truce, fight both, leave alone
   - forest: David riddle answers/mock retries, skip to fork light/trolls, Loris win/lose, Louloute first meeting
   - castle: drinking drunk/sober/tonic, fight Emilien, both throne variants
   - prison: QTE, accept quest -> Louloute direct, decline quest -> David -> Louloute
   - Roro rescue: fight/yield/argue choices all reach `free_roro_awaken`
   - finale: cave fight choices/reaction scenes, Louloute freeing Nicolas, D. destroyed or redeemed with Louloute, both ending choices
7. Smoke test headlessly with `SDL_VIDEODRIVER=dummy uv run --locked kktale` in both
   `KKTALE_LOCALE=en` and `KKTALE_LOCALE=fr`, then run `uv run --locked pytest`,
   `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, and
   `uv run --locked ty check`.
8. Keep `dialogue.py`, `choices.py`, `save.py`, and `game.py` free of pygame imports unless custom
   combat/QTE/audio systems are intentionally added to the pure-logic side.
