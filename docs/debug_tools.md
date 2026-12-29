# Debug tools

For BLJS10270 version 01.00. Run the Python tools as `py -3.11 tools/NAME.py`; each file starts with its usage.

| Tool | Use |
| --- | --- |
| `setup_source.py ISO` | Prepares a fresh copy of the repository from a disc image |
| `inspect_text.py show me:27` | One record: name, users, screen area, Japanese, English, width of each line, problems |
| `inspect_text.py find "words on screen"` | From a displayed line to its record |
| `inspect_text.py diff OLD NEW` | Records that differ between two builds or against the original disc |
| `verify_build.py DISC` | Reads a finished build back: every record, control codes, missing letters, moved files, program messages |
| `build.py debug --show PLACE=RECORD` | Shows a late line in an early scene. `PLACE=text:...` shows any words |
| `movie_captions.py` | Caption cues and times inside the 64 movies |
| `ui_textures.py list` / `sheet` | Pictures in the archive as contact sheets |
| `ui_reference.py` | Labelled screenshots and coordinates in `work/ui` |
| `proof.py`, `fix_names.py`, `batch.py` | Spelling checks, glossary names, translation batches |
| `make_patch.py` | ISO patch. `verify_disc.py ISO FOLDER` compares an image with a disc folder |

## See any line in the game

1. `py -3.11 tools/build.py debug --show me:0=zf:206 --show me:27=lz:128`
2. Use an emulator profile whose installed `ps3_game.cpk` is a hard link to the debug build's file. The game reads the
   installed copy, not the disc. Close the emulator before building.
3. Start MISSING LINK: Federation, episode 1.

| Place | Record | When |
| --- | --- | --- |
| Mission description | `01:532` | Mission list |
| Briefing lines | `01:782` to `01:785` | Briefing |
| Cutscene captions | `me:0` to `me:26` | After sortie |
| Radio lines | `me:27`, `me:28` | Shortly after the first contact |

This takes the place of the live scene preview in `debug_tools_guide.md`. Injecting text into the running game, hot
reload and function tracing were not needed and are not built.

## Text areas

`tools/layout.py` holds the limits and `work/ui/surfaces.json` the exceptions by row. Measured behaviour:

- **Pilot window (radio):** two lines at a time, 28 characters per line. The count decides, not the width. A record that
  the game has to cut several times shows wrong letters at positions 4 and 8.
- **Tutorial window:** the same with 40 characters.
- **Cutscene captions:** two lines at a time; longer captions are paged while the voice plays.
- **Movie captions:** all lines at once, for the time given in the movie.
- **Menus, briefing, gallery:** a line that is too wide is squeezed, not cut.
- **Help line beside a menu title:** 505 pixels in `chikugo20`, then squeezed.
- **Monologue before a briefing:** one record is one line of 1,024 pixels in `newcine32`, then squeezed. These records
  sit in table 01 between the briefings; their ranges are in `work/ui/surfaces.json` as `prologue`.

## Formats

- `ps3_game.cpk`: CRI CPK, not compressed, files aligned to 2,048 bytes. Files that grow move to the end.
- `language/*/lang_XX.bin`: `CSVBv4.3`. Each row has a key, a string offset and an index. The key is the 32-bit FNV-1 hash
  of the record name.
- `*.pgf` + `*.gtf`: glyph table and 8-bit texture. The texture's line length is stored separately at 0x28 of the GTF.
- `*.usm`: CRI movie. The `@SBT` chunks hold a begin time, a length and a record name.
- Control codes: `@r(base,ruby)`, `@i(n)` button icon, `@c(...)` colour, `[$...]` and `%d` values, `|` in translation
  batches for a fixed line break.
- `EBOOT.BIN`: addresses in `work/translation/en/eboot.json` are file offsets in the decrypted ELF.

## Emulator

Use the headless RPCS3 build. Circle confirms and Cross goes back in the game; in system windows Cross confirms. Menus
ignore presses for about 200 frames after a change of screen. Test profiles are kept in `work/emulator/`, which is not in git: `profile-base`
(original), `profile-en` (0.1.0), `profile-play` (0.1.1, playtest save) and `profile-debug` (link the debug build's `ps3_game.cpk` into it first).

## Lookup tables

`tools/data/labels.json` gives the script name behind a record key, and `tools/data/refs.json` the game files that use the key.
The build needs both to pick the text area of a record. They were made once for BLJS10270 01.00 and hold no script text.
