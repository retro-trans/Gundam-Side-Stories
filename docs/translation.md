# Translation and test coverage, build 0.1.1

Build 0.1.1 is published as release 0.8.0.

Translation and playtesting are counted separately. "Translated" means the record was read back from the finished
build by `tools/verify_build.py` and matches the English text. "Seen" means it was looked at in the running game.

## Translation

| Source | Records with Japanese | Translated | Kept |
| --- | ---: | ---: | ---: |
| Language tables (`language/jp`, 18 files) | 8,746 | 8,745 | 1 |
| Program messages (`EBOOT.BIN`) | 22 | 22 | 0 |
| **Total** | **8,768** | **8,767** | **1** |
| Trophies (separate, RPCS3 only) | 45 trophies and the set title | all | 0 |

Another 2,122 table records hold no Japanese. The 64 movies carry 876 caption cues, and every cue is the name of a
translated record.

Kept in Japanese on purpose:

| What | Why |
| --- | --- |
| Table 00, row 7 | The list of characters a developer tool puts in the font. The game never shows it. |
| Developer and debug strings in `EBOOT.BIN` | Not reachable in normal play as far as the code shows. |
| `TROPHY.TRP` in the patch | Signed by Sony. The English file is optional and for RPCS3. |
| Small subtitle in the logo of one mission tile (`ui_msnsel_t07.gtf`) | Logo artwork. |
| Copyright line on `PIC1.PNG` | Legal notice on the system menu picture. |
| Taiwan and Hong Kong tables | The Japanese disc shows only the `jp` tables. |

Not checked: the picture `ui_py_sk_sp.gtf` uses a format the tools cannot decode, so text in it cannot be ruled out.
Movies were sampled every four seconds; no Japanese is burned into the picture in the samples.

## Playtest

RPCS3 without a window, fresh starts and ordinary saves.

| Area | State |
| --- | --- |
| First start: install, warning, movie, save creation | Played on an empty profile (0.1.0); install repeated with 0.1.1 |
| Main menu and all options, with Restore Defaults | Seen |
| Story: MISSING LINK Federation episodes 1 and 2 | Cleared, saved, and loaded after a cold start |
| Story: MISSING LINK Zeon episode 1 | Cleared |
| Story: MISSING LINK Federation episode 3 | Monologue, briefing and formation only |
| Tutorials 1 and 2 | Cleared (0.1.1), control type A |
| VR missions 1 and 6 | Seen in the list, briefing, customize screens; both fought but not cleared |
| Gallery | Units, Teams and Records with purchases; Characters and Music were still empty |
| Longest briefings, mission texts, captions and radio lines | Seen in early scenes through the debug build |
| All other missions and stories, endings, staff roll | **Not played** |
| Real console | **Not tested** |

The 0.1.0 playtest, its seven fixes and the replay with 0.1.1 are in
[playtest.md](playtest.md).

## Open points for a human reader

- Staff and voice actor names in the credits are romanized from memory where no source was found. The credits were not
  part of the accuracy review.
- Table 01, rows 2795 and 2803 name different pilots (Martin and Henry) in what looks like the same role. This follows the
  Japanese.
- Grave is called "he" on the strength of one radio line.
- "Captain" is the form of address for a team leader whatever the rank. "Commander" is used for another word.
- *Chlust Moses* follows the game's own artwork for the first name.

Name decisions are in `work/glossary/side-stories.json` and `work/glossary/spelling.json`.
