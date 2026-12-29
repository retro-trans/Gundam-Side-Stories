# Mobile Suit Gundam: Side Stories — translation project

An English translation of **Mobile Suit Gundam: Side Stories** (PlayStation 3, Bandai Namco, 2014), and the tools it is built with.
It supports the Japanese disc release, **BLJS10270**, version 01.00.

## Contribute

All of the text is translated, but no human has proofread it yet, and only the opening missions have been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Gundam-Side-Stories/releases/tag/v0.8.0)**, the first public one.
Expect rough edges: only the opening missions have been played in English so far.

Version 0.8.0 covers:

- The story, briefings, radio lines, and captions of cutscenes and movies.
- Menus, gallery, tutorials, VR missions and staff roll.
- 22 install and save messages in the program.
- English letters in all fonts of the Japanese version, spaced by width.

Voices stay in Japanese. Trophy names do too, because Sony's signature protects the trophy file.

### Apply

Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, select your disc image, and
choose **Latest**. For manual installation, use the patch below.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PS3 | Japanese disc (BLJS10270, 01.00) | Decrypted ISO | [Gundam-Side-Stories-English-v0.8.0.xdelta](https://github.com/retro-trans/Gundam-Side-Stories/releases/download/v0.8.0/Gundam-Side-Stories-English-v0.8.0.xdelta) |

Your ISO must match these values:

| | |
| --- | --- |
| Size | 13,640,531,968 bytes |
| MD5 | `8a433429b66ba03e9a9f049dd2c997fd` |
| SHA-1 | `4251877401e98b15953e12f498030d4f7a3912ec` |

To patch by hand, use Delta Patcher, or xdelta3 on the command line:

```powershell
xdelta3 -d -s "original.iso" Gundam-Side-Stories-English-v0.8.0.xdelta "patched.iso"
```

The result has 13,825,998,848 bytes and the MD5 `9fc6bc4acc73e929b075ce24f3d9dc66`.

**Delete the game's installed data before you start the patched game.** The game copies its files to the hard disk once and then reads
only that copy, so an earlier Japanese install stays Japanese. Delete `dev_hdd0/game/BLJS10270` in RPCS3, or use *Game Data Utility* on
the console. Save data is separate and can stay. Saves from the Japanese version have not been tested with the patch.

### On a real console

The patch has been tested in RPCS3 only. `EBOOT.BIN` is changed for the 22 install and save messages and cannot carry Sony's
signature, so it needs custom firmware, HEN or a debug console that accepts such files. If the game does not start, put the original
`EBOOT.BIN` back. Only those messages return to Japanese.

## Check the translation

After the [setup](TRANSLATING.md#set-up-once) from your own disc, this writes the Japanese beside our English to a text file:

```powershell
py -3.11 tools/batch.py pair me 0 80 compare.txt
```

`me` is one of the 18 text tables, and `0 80` picks the first 80 entries. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[TRANSLATING.md](TRANSLATING.md)**. In short:

```powershell
py -3.11 tools/setup_source.py "ORIGINAL.iso"
py -3.11 tools/build_fonts.py work/source/game/font/jp work/build/font/jp
#   write changed lines to my-changes.txt
py -3.11 tools/batch.py load my-changes.txt
py -3.11 tools/build.py test
py -3.11 tools/verify_build.py work/output/test/BLJS10270
```

The program messages need one extra step, which the guide explains.

## What is here

| Path | Contents |
| --- | --- |
| [TRANSLATING.md](TRANSLATING.md) | **start here**: set up, edit a line, build and check |
| [docs/translation.md](docs/translation.md) | what is translated, what is kept in Japanese, and open questions |
| [docs/playtest.md](docs/playtest.md) | what was played, the defects found and their fixes |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, text limits, file formats, and seeing a late line early |
| [tools/](tools) | extraction, build, checking and patch tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names and terms with their sources |
| [work/ui/](work/ui) | coordinates and text areas of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Windows, Python 3.11, and about 35 GB of free space:

```powershell
py -3.11 -m pip install pillow
```

The font step uses Noto Sans JP and Noto Serif JP from `C:\Windows\Fonts` (`NotoSansJP-VF.ttf` and `NotoSerifJP-VF.ttf`). The tools read
your disc image and never change it. Builds go to `work/output`.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded consoles, no
paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Bandai Namco and its partners. This repository has no disc image and no Japanese
script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and testing were done with Claude (Anthropic), directed by pow. The translation is machine-produced and then
edited by machine passes.

Fonts: Noto Sans JP and Noto Serif JP, under the [SIL Open Font License 1.1](docs/noto-fonts-license.md).

Names and terms follow our [Battlefield Record U.C. 0081](https://github.com/retro-trans/Gundam-Battlefield-Record) translation where the
two games share them. Most other names were checked against Japanese and English Wikipedia, the Gundam Wiki and the Anime Characters Database.
The cover in the preview image comes from [GameTDB](https://www.gametdb.com/).

## Status

| | |
| --- | --- |
| Translation | 8,767 of 8,768 Japanese records. The last one is a developer's character list that the game never shows |
| Human proofreading | not started. The script has had three machine passes: accuracy, editing, proofreading. The staff roll missed the accuracy pass |
| Playtesting | early, in RPCS3 only |

**Played in English:** MISSING LINK Federation episodes 1 and 2 and Zeon episode 1, both tutorials, saving and loading, and every menu
open at that point. The three missions were played in test build 0.1.0. Release 0.8.0 is test build 0.1.1, which fixes the seven text defects found there.

**Not played yet:** all later missions, the other eight stories, most VR missions, the endings, the staff roll, the music player, and
anything on a real console.

**Not certain:** some names in the staff roll, and one picture (`ui_py_sk_sp.gtf`) that the tools cannot read and that may hold text.

[CHANGELOG.md](CHANGELOG.md) lists every version.
