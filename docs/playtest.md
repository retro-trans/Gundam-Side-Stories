# Playtest: Mobile Suit Gundam: Side Stories, English

- Run: 2026-12-29, from 01:58. Folder `work/playtests/side-stories-20261229-0158`.
- **0.1.0**, build ID `0.1.0-9dbcf4a6`: the full playtest. **0.1.1**, build ID `0.1.1-c2810c23`: fixes and replays.
  The ID is the start of the SHA-256 of `ps3_game.cpk`. `EBOOT.BIN` is `33bf4ec8` in both.
- Disc folders `work/output/<version>/BLJS10270`. Test profile `work/emulator/profile-play`, empty at the start except
  for the shader cache. No other profile was touched.
- Emulator: headless RPCS3 fork with the `rpcs3-ai` controller, sound captured and not played.
  Launch: `play.py --out <new folder> --storage work/emulator/profile-play <disc folder>`.
- Controls: Circle OK, Cross back; Cross accepts in system windows. Battle: control type A.
- Numbers like #40 refer to screenshots in the local playtest archive, which is not in this repository.

## Stages

| Stage | Build | Result |
| --- | --- | --- |
| 1. MISSING LINK Federation Ep. 01 | 0.1.0 | Cleared, 01:27, 14,090 points (#81-#103) |
| 2. MISSING LINK Federation Ep. 02 | 0.1.0 | Cleared, 04:31, 14,545 points (#104-#115) |
| 3. MISSING LINK Zeon Ep. 01 | 0.1.0 | Cleared, 05:13, 14,938 points (#121-#132) |
| Tutorial 1 (Ground) | both | 0.1.0: watched up to the ability text (#143-#149). 0.1.1: failed once at the 15-minute limit, then cleared at 10:18 (#155-#163) |
| Tutorial 2 (Space) | 0.1.1 | Opened by Tutorial 1 and cleared (#177-#181) |
| VR Mission 01 | 0.1.1 | Fought twice with GM Lv25 and GM Cannon Lv1, lost both times (#170-#173) |
| VR Mission 06 | 0.1.0 | Entered, retried and left. One starting unit was not enough (#46-#53) |
| Federation Ep. 03 | 0.1.0 | Monologue, briefing and formation only (#116-#119) |

No crash, hang, missing letter or untranslated text was seen. The save was loaded again after a cold start in both
builds, with progress, clear times and points intact (#142).

## Defects

| ID | Where | Seen in 0.1.0 | Fix | Replay in 0.1.1 |
| --- | --- | --- | --- | --- |
| B01 | Customize > Upgrade | Cost drawn over "Points Used" (#40) | Label is "Cost" | Verified with 26,400 points, and the upgrade was bought (#165, #166) |
| B02 | Options and pause menu help line | Long lines squeezed (#60) | Four shorter lines; limit in the build check corrected to 505 px | Audio and both camera lines at normal width (#151, #152); pause menu line too (#172) |
| B03 | Tutorial 1 | "Special Function" where the controller screen says "Special Ability" (#149) | Two lines changed | Verified (#155, #156) |
| B04 | Monologue before a briefing | Long lines squeezed (#85, #106) | Eleven shorter lines in the whole script; own surface with font and width in the build check | Verified in all three places reached: Federation Ep. 01, 02 and 03 (#174-#176). The other eight lines are in later missions and were only measured |
| B05 | Mission Select help line | No full stop, unlike all others (#133) | Full stop added | Verified (#150) |
| B06 | Gallery lists | "Purchased" crossed the column line (#140) | "Owned" | Verified (#153) |
| B07 | Gallery and Customize | "Development Points" ran past its line (#141) | "Dev. Points", as on the Records page | Gallery verified (#154); Setup and Customize too (#164-#166) |

Changed files: `work/translation/en/00.json`, `01.json`, `tu.json`; `work/ui/surfaces.json`; `tools/layout.py`. A file by
file comparison shows that only `lang_00.bin`, `lang_01.bin` and `lang_tu.bin` differ between the two builds.
`verify_build.py` reports 8,767 translated records and no problems, and the build has no layout warnings.

Looked at and not defects:

- White captions are faint against a bright sky. The original does the same.
- "Force Change of MS", "DAMAGE CONTROL", "COMBAT IMPOSSIBLE" and similar words are the game's own English artwork.
- The desert in Tutorial 1 was dark in one start of 0.1.0 and very bright in all starts of 0.1.1. Two earlier starts of
  0.1.0 were just as bright, and no graphics file differs between the builds, so this comes from the game or the
  emulator. Not looked into further.

## Menu checklist

| Menu | State |
| --- | --- |
| Install, copyright notice, logos, opening movie, title, save prompt (accept and decline) | Visited (#1-#14) |
| Main menu, five entries | Visited (#15, #18, #19, #54, #57) |
| Story Mode: both open stories, episode lists, start and return dialogs | Visited (#16, #17, #81, #104, #105, #119, #120, #133) |
| Story Mode: the other eight stories | Locked. Empty tiles that cannot be selected after three clears. The game shows no condition |
| Formation, weapons page, briefing back and next | Visited (#87-#92, #107, #117, #118, #122, #123) |
| VR Missions 01 and 06: briefing, conditions, Setup | Visited (#20-#27, #44, #45, #164, #170, #171) |
| Other VR missions | Locked. None opened after three story clears and both tutorials. The clear screen of a VR mission was not seen |
| Customize: six tabs, weapons, buy, deploy, upgrade, cannot afford | Visited (#28-#43, #165-#168) |
| Setup dialogs: no captain's unit, unit cannot sortie | Visited (#26, #169) |
| Setup dialog: team cost over the limit | Not reached. It needs more or costlier units than the points allow |
| Pause menu, Retry, Quit | Visited (#49-#53, #111, #172) |
| Mission Failed and retry dialog | Visited (#159, #160, #173) |
| Options: HUD, controller types A to C, camera, vibration, audio, Restore Defaults | Visited (#58-#76, #151, #152) |
| Gallery: Units, Teams, Records, buying, Multi-Select, details | Visited (#55, #56, #77, #80, #135-#141, #153, #154, #183) |
| Gallery: Characters and Music, music player | Empty after three clears, so nothing to buy or play (#78, #79) |

## Limits

- RPCS3 only. Nothing was run on a real PlayStation 3.
- The three stage clears were on 0.1.0. On 0.1.1 the fixes, both tutorials, one VR battle and the briefings of Federation
  episodes 1 to 3 were played. The two builds differ only in three text tables.
- Every later mission, the other stories, endings and staff roll are unplayed.
- Control types B and C were viewed, but the tutorial was only read with type A.
