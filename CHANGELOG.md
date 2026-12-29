# Changelog

## 0.8.0 (first public release, 2026-12-29)

- Local build 0.1.1 under its release number. The patched image is the same, byte for byte.
- The patch is a full patch from the original BLJS10270 01.00 image.
- `verify_build.py` also checks a build made without the program step. Before, it stopped with an error.

## 0.1.1 (local test build, released as 0.8.0)

Fixes from the playtest of 0.1.0 (three story missions, the tutorials and every menu open at that point).

- B01: the upgrade screen drew the cost over the words "Points Used". The label is now "Cost".
- B02: help lines beside the menu title were squeezed. Audio, both camera settings and the pause menu's "Quit" line are
  shorter, and the build now checks these lines against the real width of 505 pixels.
- B03: the tutorial said "Special Function" where the controller screen and unit data say "Special Ability".
- B04: long lines of the monologues before a briefing were squeezed. Eleven lines are shorter. The build now checks
  monologues with their own font and width; before, it treated them as briefing text.
- B05: "Select a mission to play." has its full stop, like the other help lines.
- B06: "Purchased" crossed the column line in the Gallery. It now says "Owned".
- B07: "Development Points" ran past its line in the Gallery and was squeezed in Customize. It now says "Dev. Points",
  as on the Records page.
- `EBOOT.BIN` is the same file as in 0.1.0.

Repository, with no change to the build:

- `tools/setup_source.py` prepares a fresh copy of the repository from a disc image. The lookup tables the build needs moved from
  `work/source` to `tools/data`.
- Added `TRANSLATING.md`, `docs/playtest.md`, the licenses and the preview image. Rewrote the README.

## 0.1.0 (local test build, not released)

First complete English build for BLJS10270 01.00.

### Translation
- Translated all 8,767 records with Japanese text: story, briefings, radio lines, cutscene and movie captions, menus,
  gallery, tutorial, VR missions, staff roll, and 22 install and save messages in the program.
- Reviewed in three stages: accuracy against the Japanese, editing, and proofreading. The staff roll was not part of
  the accuracy review.
- Shortened 24 cutscene captions to the two lines the game shows at a time, and about 35 movie captions that passed
  too quickly to read.
- English trophy file for RPCS3, kept out of the patch.

### Display
- Proportional English letters in all fonts of the Japanese version. The Japanese characters are unchanged.
- Text is wrapped per screen area with measured limits.
- Radio lines are limited to 28 characters and tutorial lines to 40. The game cuts longer lines in mid-word, and
  repeated cuts damaged the first letters of a record.
- Movie captions are recognised from the subtitle tracks inside the movies and use the full caption width.
- A very short last word no longer stands alone on its line.

### Tools
- Extraction, build, record check, ISO patch, caption list, text inspector, UI reference, and a debug build that
  shows any record in an early scene (`build.py debug --show`).

### Real hardware
- `EBOOT.BIN` is now a debug-signed program and is untested on a console. The original file also works with this
  build; only the 22 program messages return to Japanese.
