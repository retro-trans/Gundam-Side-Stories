# Editing the translation

Use this to fix an English line or to take the game into another language. You need your own disc image, because this
repository holds no Japanese script and no game data. The commands are for Windows with Python 3.11.

## Set up once

```powershell
py -3.11 -m pip install pillow
```

```powershell
py -3.11 tools/setup_source.py "ORIGINAL.iso"
```

This checks the image, unpacks it to `work/source`, exports the Japanese text there and creates the working files
`work/translation/en/*.json`. It needs about 21 GB. The accepted image is described in the [README](README.md#apply).

Then draw the English letters. This needs `NotoSansJP-VF.ttf` and `NotoSerifJP-VF.ttf` in `C:\Windows\Fonts`:

```powershell
py -3.11 tools/build_fonts.py work/source/game/font/jp work/build/font/jp
```

The install and save messages are inside the program file. To include them, decrypt a copy of
`work/source/disc/BLJS10270/PS3_GAME/USRDIR/EBOOT.BIN` with RPCS3 (*Utilities > Decrypt PS3 Binaries*), save the result as
`work/source/eboot/EBOOT.elf`, and run:

```powershell
py -3.11 tools/eboot.py
```

Without this step the build still works. Those 22 messages stay in Japanese, and `verify_build.py` reports the missing program.

## Find a line

```powershell
py -3.11 tools/inspect_text.py find "words on screen"
```

```powershell
py -3.11 tools/inspect_text.py show me:27
```

`find` searches the newest build in `work/output`. `show` prints the record's name, Japanese, English and the width of each line.
A record ID is `table:row`.

## Change a line

Write a text file with the table name and one line per record, then check and load it:

```text
#table me
27 The new English line.
```

```powershell
py -3.11 tools/batch.py check my-changes.txt
```

```powershell
py -3.11 tools/batch.py load my-changes.txt
```

- Keep every control code, such as `@i(3)`, `[$...]` and `%d`. The import refuses a line that loses one.
- Lines are wrapped when the game is built. Use `|` only where a line break must stay.
- Radio lines hold 28 characters, tutorial lines 40. The build lists anything too wide in `work/build/layout_report.txt`.
- Take names from [work/glossary](work/glossary). The steps for review are in [BASE_RULES.md](BASE_RULES.md).

## Build and check

```powershell
py -3.11 tools/build.py test
```

```powershell
py -3.11 tools/verify_build.py work/output/test/BLJS10270
```

`verify_build.py` reads every record back from the finished build. Start the folder `work/output/test/BLJS10270` in RPCS3. Delete the
game's installed data first, or the old text stays. [docs/debug_tools.md](docs/debug_tools.md) shows how to see a late line in an early
scene.

To make a patch:

```powershell
py -3.11 tools/make_patch.py "ORIGINAL.iso" work/output/test/BLJS10270 test.xdelta --write
```

## Share your changes

Only the English-only `*.en.json` files belong in git. Write them before you commit:

```powershell
py -3.11 tools/strip_jp.py
```

This also stops if a file meant for git contains long Japanese text. For a new language, the game draws only the characters listed in
`tools/build_fonts.py`, so add the letters you need there first.
