# Revival System 2.0.1: full code review

- Version 2.0.1, commit `e84f91a`, no uncommitted changes. Date: 2026-12-29. Read-only: no mod code changed, nothing run in the game.
- MO2 profiles for the lookups: `Claude Test` and `G.A.M.M.A` (local 0.9.5); GAMMA 0.9.5.1 and `dev2` from the repository mirrors.
- Method: five readers line by line (core; fight and rescue; carry, road, places, editor, MCM; items, stash, dialogs; effects, HUD, limbs, zones), one reader over all scripts for events (save, load, death, offline, time limits, settings). Three further runs tried to disprove every suspicion.
- 83 suspicions after merging duplicates. Wrong: A20, A30, B25, B30, B35, C8, C13, C17. Intended: A12 (and the general parts of A29 and B19). Open: B8.
- How each finding was shown: **reproduced** = an offline probe with the mod's real scripts failed (fake game, AI and engine are stand-ins); **source** = a plain fact in the source; **read** = by reading only, so "likely".

**Verdict: fix, then check.** 3 High and 15 Medium findings.

**Status:** findings 1 to 18 fixed in 2.0.1-test1 (2026-12-30), tests in `tests/unit/review_201_full_test.lua`. Decisions 2 to 6 settled by Expand and built in 2.0.1 (tests in `tests/unit/review_201c_test.lua`). "Likely, needs a game test first" and Low: open.

## High

### 1. Psy death on plain Anomaly: enemies ignore the player for good (reproduced)
- Where: [aaa_revival_system.script:549](../../src/gamedata/scripts/aaa_revival_system.script#L549) (`apply_wake_conditions`), start of the knockdown at line 1529.
- Trigger: psy health reaches 0 with the vanilla `arszi_psy.script` and the player is rescued. Being shot down during the 5 s psy death scene does the same.
- Consequence: psy health is only restored at the wake-up, so vanilla starts its death scene again right after the death we cancelled. Its flag `psy_death_scene` then stays set. Every NPC gets the answer "the player is not an enemy", and the flag is saved with the game. The screen is black for the whole knockdown. A second psy "death" in the same session never kills: black screen without input until a load.
- **GAMMA is not affected by the flag** (its psy script has the scene switched off), nor is Psy Stress Remake. A save that already has the flag keeps it when loaded in GAMMA.
- This fits the open player report "all enemies ignore the player after a revival", but doesn't prove it: we don't know whether that player runs vanilla `arszi_psy.script` or went down from psy damage.
- Same cause on GAMMA 0.9.5.1 and `dev2` (Medium; repeated deaths reproduced, about 100 in 20 s; the sound is read): psy health stays at 0 while down, so the game sends a new death event several times a second. Voiced Actor probably restarts its death scream each time, and every other mod's death handler runs again.
- Same area (Medium, reproduced): `level.disable_input()` is called once per knockdown. Any script that switches input back on while the player is down lets him walk and open windows. On plain Anomaly the psy scene does this; so does the old FDDA. GAMMA's own item animations don't by default.
- Smallest fix: at the knockdown raise psy health above the death limit, clear the flag through the table `arszi_psy.save_state(t)` hands out and reset the counter; repair affected saves once on load; switch input off on every tick until the wake-up ends. The input part has to come with it: with the psy part alone the probe left input on.
- Rule: nothing set up for a cancelled death is still active after it.

### 2. Real death on the way although other rescuers live (reproduced; rare)
- Where: [revival_system_road.script:569](../../src/gamedata/scripts/revival_system_road.script#L569) (`carriers`), `fight` at line 613.
- Trigger: the savior dies or goes offline while the carry map is shown (up to 120 s), and an ambush is settled after that.
- Consequence: the list of defenders is empty, the fight counts as lost without being calculated, and the player dies. At arrival (`road_savior`) the same people would have been accepted. The MCM text says "If all of them die, so do you".
- Smallest fix: without a living savior, start from another living rescuer or companion.
- Rule: a rescue is lost only when no rescuer or carrier lives any more.

### 3. A shared sleep place list can end the game or lose its names (reproduced with a copy of the engine's reader, plus source)
- Where: [revival_system_places.script:55](../../src/gamedata/scripts/revival_system_places.script#L55) (`clean_text`), `list_text` at line 402.
- a) **High, rare:** a name with a single `"` (`Bunker 5"`): the reader swallows the lines after it. Without a second quote the game ends with "Odd number of quotes" for everybody who installs the list. `//` in a name cuts the line, a trailing `off` included.
- b) **Medium, every shared list:** spaces vanish, "Old mill near the road" becomes "Oldmillneartheroad". The author never sees it, his own list is read differently.
- Smallest fix: `clean_text` replaces `"` and `//`, at the export too; names are written in quotes and the quotes removed on reading.
- Rule: every text written into a file the engine reads comes back unchanged.

## Medium

### 4. A psi storm death is rescued (reproduced)
- [aaa_revival_system.script:365](../../src/gamedata/scripts/aaa_revival_system.script#L365): the test for a kill long after the last hit looks only at the emission, not at the psi storm. The vanilla psy scene and Psy Stress Remake kill about 5 s after the hit; so "knocked down (psy)" instead of a real death. Plain Anomaly and `Claude Test`; base GAMMA kills at once and is right.
- Fix: `(surge or psi)`. Rule: a death caused by an emission or psi storm is never rescued (approved design).

### 5. The emission wave can be survived after a shot (reproduced; tight timing)
- Same function, order of the tests (lines 343-367): a hit by a stalker, mutant or anomaly within the 2 s before the wave decides the cause. Fix: test the wave first. Rule as in 4.

### 6. In cover during an emission other deaths are not rescued (reproduced)
- `actor_on_before_hit` (lines 1750-1753): the emission sends psy hits of power 0 even in cover. They count as "last hit", so a death by bleeding, hunger or radiation becomes an emission death. The design says "rescued as usual".
- Plain Anomaly and the local `G.A.M.M.A` profile (0.9.5: "11- Preblowout Murder" wins there). 0.9.5.1, `dev2` and `Claude Test` use "265- NPCs Die in Emissions", which sends no hit in cover.
- Fix: ignore hits with power 0. Rule: only a hit that can hurt is a cause.

### 7. Thirst knocks the player down again after the revival (reproduced with the vanilla script; GAMMA calculated)
- `apply_wake_conditions` (lines 538-553): health, bleeding, radiation and psy are reset, thirst and hunger aren't.
- Plain Anomaly without a drink: down again after about 110 s, again and again, each time with the price or an Ironman life. With the cheapest drink: after about 250 to 270 s.
- GAMMA (its own thirst script drains health only above 6000): without a drink about 1 minute by calculation; one drink normally stops it.
- Hunger is mild (hours of game time), but the food is used up without filling the player ([revival_system_meds.script:146](../../src/gamedata/scripts/revival_system_meds.script#L146)).
- Also, plain Anomaly only: thirst already kills at level 2, but line 378 calls it thirst from level 3 on. The cause becomes "other" and a drink doesn't count as medicine. Fix there: ask from which level this script drains health, not a fixed 3.
- Fix: a revival lowers thirst and raises satiety until neither drains health. How far is a decision (below).
- Rule: the cause that put the player down no longer drains his health when he wakes.

### 8. Quest packages go into the stash and can be stolen (reproduced)
- [revival_system_items.script:100](../../src/gamedata/scripts/revival_system_items.script#L100) tests only `quest_item`. The game also treats `kind = i_quest` as a quest item: `quest_package_1` to `8` (all delivery tasks), `drx_sl_quest_item_1` to `3`, `mlr_*`, `pri_a15_*`, and 17 sections of GAMMA's "197- New Storylines".
- The task goes back a step and can't be handed in until the item is back. MCM and design say quest items are always kept.
- Fix: also skip `IsItem("quest", sec)`; the same helper in `group_of`, [revival_system_stash.script:311](../../src/gamedata/scripts/revival_system_stash.script#L311).
- Rule: no item the game treats as a quest item leaves the player.

### 9. The calculated fight kills invulnerable rescuers (reproduced)
- [revival_system_fight.script:835](../../src/gamedata/scripts/revival_system_fight.script#L835): `o:kill()` ignores the invulnerability the game gives some NPCs, for example the visitors in the Bar. Enemies are checked, rescuers aren't. Ordinary companions are not affected.
- Fix: in `resolve`, treat them as undefeatable, as the road fight does. Rule: the mod never kills an NPC the game made invulnerable.

### 10. A savior who is wounded or attacked at the player still "rescues" (reproduced for wounded; "attacked" is read)
- [revival_system_rescue.script:400](../../src/gamedata/scripts/revival_system_rescue.script#L400) (`kneel_over`): after his arrival only "alive" is tested. A wounded man gave the quick revival although another rescuer was free.
- Two rare cases of the same rule (Low, reproduced): the arrival test runs before the enemy test (lines 675-716), and `kneels()` stays true when combat pulls him out of the kneeling (`revival_system_help.script:597`).
- Fix: one shared test "savior is free" for the arrival and `kneel_over`; otherwise back to the existing takeover.
- Rule: the rescue goes on only while the savior next to the player is neither wounded nor fighting.

### 11. The player pays for kills of strangers (reproduced)
- [revival_system_rescue.script:171](../../src/gamedata/scripts/revival_system_rescue.script#L171) (`make_bill`): an enemy killed by another faction, a mutant or the player's own grenade is billed and named in the story. The killer is stored and never read.
- Fix: skip those kills in `make_bill` only. Rule: the savior tells and charges only what the rescuers killed.

### 12. GAMMA: rescuers don't get "half damage" on a deadly hit (reproduced with a stand-in for GAMMA's damage script)
- [revival_system_fight.script:567](../../src/gamedata/scripts/revival_system_fight.script#L567): GAMMA sets the health itself, and the correction is skipped at zero health. A rescuer at 0.70 dies from a hit of 0.80; he should keep 0.30.
- Fix: correct at zero health too (exact halving isn't possible afterwards).

### 13. Calculated fight lost: nobody finishes the player (reproduced; only with changed MCM settings)
- [revival_system_fight.script:664](../../src/gamedata/scripts/revival_system_fight.script#L664) (`rescuers_alive`): rescuers killed by the calculation count as alive for one more tick, and that is the only tick that asks. It happens in fight mode "Calculated", and in a real fight with "Black screen while calculated" at 0. With the default settings the finisher comes.
- Fix: skip the ids in `F.lost`.

### 14. "Quiet anomalies" stay off for good after a carry to another level (reproduced; option off by default)
- [revival_system_zones.script:59](../../src/gamedata/scripts/revival_system_zones.script#L59) (`restore`): switching on takes effect a frame later, the level change saves at once, and the list is already empty. The reset button finds nothing. A script error at the start of a knockdown does the same (Low).
- Fix: a zone leaves the list only once the engine reports it on.

### 15. Sleep places of different players get the same id (reproduced)
- [revival_system_places.script:495](../../src/gamedata/scripts/revival_system_places.script#L495): numbering starts at 1 for everybody. Of two places with the same id only one exists, and "Back to default" replaces the player's own place with the stranger's.
- Fix: a random part in new ids. Rule: a place id means the same place for every player.

### 16. A hand-edited place list can be thrown away (reproduced)
- [revival_system_places.script:113](../../src/gamedata/scripts/revival_system_places.script#L113): an extra line break or a place after the footer makes the file "incomplete". The older backup is loaded, the menu says "read again", and the next save overwrites the edit.
- Fix: accept the footer anywhere in the file and read lines after it.

### 17. A stolen backpack whose thief died: no message at the empty spot (reproduced)
- [revival_system_theft.script:277](../../src/gamedata/scripts/revival_system_theft.script#L277) (`drop`): without a beacon the record counts as "not stolen" again, at a new place, without a mark. The comment at lines 11-12 promises a PDA line when the player comes back.
- Fix: keep the old spot until the player was told. Rule: a player who returns to the spot of a stolen backpack always learns that it is gone.

### 18. Other mods stay switched off after a rescue (source / read; the pattern is reproduced)
- Mods that shut something down in their own death handler don't learn that we cancelled the death.
- D.O.G.M.A compass (`Claude Test`): gone until a load or level change, although the readme promises it comes back ([revival_system_hud.script:155](../../src/gamedata/scripts/revival_system_hud.script#L155)).
- Low: crouch, stand-up and lean sounds of "Oleh's Extended MovementSFX" (base GAMMA and `dev2`); breath bar of Weapon Sway (`Claude Test`); Body Health System limbs all full when an emission wave hits during the wake-up (reproduced).
- Fix: one small step after the wake-up that brings these back, only if they were on before.

## Likely, needs a game test first
- **Arena at the Bar:** the player's items are in the arena box while he fights. A companion within 150 m can rescue and carry him off without them (source; serious if it happens). Test: lose the first arena fight with a companion at the Bar, look at the inventory after waking. Fix: no rescue in the arena.
- **Removing the mod while a backpack is stolen (source, Medium):** the box stays switched off for good and its items are lost. Neither uninstall text mentions it. Fix: "Cancel all debts" (or a second switch) drops stolen backpacks first; name it in the texts.
- **B8, open:** `Claude Test` has a map mod that replaces the Meadow. Exact sleep points aren't checked against the ground. Test: MCM > Sleep places > Meadow > "Go to"; standing normally = no problem.

## Decisions for Expand
1. **Thirst and hunger after a revival (7):** recommended: thirst and hunger go just below the level that costs health, with or without a drink or food.
2. **HUD switched off (`hud_draw 0`):** the talk with the savior never opens, and after 15 s it is always a debt at the higher sum (16,500 instead of 12,000 in the probe). An open window, a scope or a savior in combat for 15 s does the same once. Recommended: ignore `hud_draw`, and stop the clock while a window or scope is open. `revival_system_dialog.script:525`.
3. **Refusing to pay (read):** the goodwill loss (200, on Hard 300) can make the savior's faction hostile at once while the player has 10 to 35 % health. Recommended: stop one point above hostile.
4. **Quick revival, or no carry, during an emission (read):** the player wakes outdoors with little health and the wave still comes; that death is final. Recommended: no quick revival during an emission or psi storm, and end the event when he wakes on the spot.
5. **Scripted deaths** (X-16 and X-10 kill scripts and similar) are rescued as cause "other". Recommended: leave it.
6. **A creditor who becomes an enemy (read):** the debt can't be paid and runs out. Recommended: treat it as void.

## Low
Recommended as "known limit" unless a fix is a by-product. R = reproduced, S = source, L = read.

| # | Finding | How |
|---|---|---|
| A7, A8 | Calculated mode: kills, losses and hits in the 2 s before the calculation aren't counted; a far enemy in a firefight is left out | R |
| A2 +2 | Fixed in 2.0.1-test2. The savior may kneel up to 4 m away, but counts as arrived only within 3 m: no quick revival | R (partly) |
| A9 | "Not hostile" is cached for the fight; it repairs itself after 2 s | L |
| A11 | Id of a removed rescuer reused by an offline stalker keeps a lost rescue open | L |
| A17 | A scripted kill during an emission counts as the wave | L |
| A19 | Item move cut off: the message about the backpack is missing (no item lost) | R |
| A21, A22 | Ironman count wrong when another mod cancels our kill, or with `-keep_lua` | L / R |
| A23 | Full volume for one tick after a carry to another level | L |
| A24 | A scripted kill at the moment of the level change starts a second knockdown | R |
| A25 | The level change doesn't send `on_before_level_changing` (clean-ups of vanilla and mods) | S |
| A26, B11, C8 | Wrong comments: killer credit, MCM Default, length of the deafening | S |
| A27 | A save made by another mod while the player is down loads him healthy | L |
| A28 | No protection against a script error when the carry resumes on a new level | L |
| B6 | Carry to another level: an emission that was due can already be running at the wake-up, about 100 s before its end | R |
| B7 | Savior offline: a base hostile to him can be chosen | L |
| B9, B10 | Editor: emptying a name with Enter restores it; confirmed text stays as a pending change | L |
| B12 | Plain Anomaly: no heartbeat on the carry map | L |
| B13 | A place switched off and on again hides later corrections of the list | R |
| B14 | Ambushes whose attackers are gone still count against "at most" | S |
| B16, B17, B18 | Beacon charge: loss with decay off; charged twice after a second theft; one of two losses forgotten | R |
| B20 | Five open debts: "pay later" still offered in the text; free if the talk never opens | R |
| B21, B22 | Theft: up to one game hour of the counter lost at each load; first roll slightly too high | L |
| B23 | Thief killed by an anomaly: backpack appears only at the next hourly check | S |
| B24 | Two dropped stashes at one spot: cover of one is never measured | L |
| B26 | Item move cut off: the record may name a beacon the player still has | L |
| B27 | A creditor or thief who joins the player gets our opening line again and again | L |
| B28 | Talking to the thief within 5 s after buying back: "We have no deal" | L |
| C3 | Body Health System: a redirected deadly hit gives the limb back up to 7 points too many | R |
| C6, C7 | Explosion shortly before death or late in the wake-up: wrong volume | L |
| C9 | Plain Anomaly, levels with psy antennas: no muffled sound while down | L |
| C10, C11 | "Black screen on death" off: wrong reason text; news window on the death screen | S / L |
| C12, C15 | Debug and error log lines | L / S |
| C14 | "Give up" on the same key as quick save or quick load does that instead | S |
| C18 | MCM text of the time on the ground: the savior's run can take longer | S |

## Checks run
- Unit tests: 5 files, 0 failed. None covers a finding above.
- `mod-check`: 0 errors, 10 warnings: 7 are text ids put together at runtime, 2 lint (`rq_target`), 1 number format in a log line (`revival_system_zones.script:194`).
- Configs, installer, recipe, tasks and dialog file: read by the main session; the sections they name exist in vanilla or GAMMA.
- The probes for findings 1, 2, 4 and 7 were run a second time by the main session with the same result.

## Not covered
- Nothing was run in the game; 1.10.0, 2.0.0 and 2.0.1 are still untested there. AI behaviour (10) and all sounds need it.
- Russian texts, contents of the `.ppe` and `.anm` files, how the windows look.
- `dev2` was compared only for the files named above. Other mods' death handlers: from the index, only the ones named in 18 were followed.

## Recommended order
1. 1 to 6 (the cause and end of a knockdown), with unit tests made from the probes.
2. 7 to 13 and 18.
3. 14 to 17.
4. One game run: psy death, a lost ambush, a savior attacked while kneeling, compass after a rescue.
