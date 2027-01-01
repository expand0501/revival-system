# Revival System 2.0.1 with the unreleased fixes: full code review

- Version 2.0.1, commit `1508426`, plus the uncommitted edits of 2027-01-01 (fixes of the earlier review of that day, `neutral_chance` Hard 35). Read-only: no mod code changed, nothing run in the game.
- Lookups: GAMMA 0.9.5.1 (gamma-main), `dev2`, vanilla 1.5.3, baseline engine; single lookups in the MO2 profiles `Claude Test` and `G.A.M.M.A`.
- Method: five readers line by line (core, saving, finishing; fight, rescue, carry, run; stash, theft, buy-back, talk, beacon, medicine; road, HUD, effects, limbs, anomalies; sleep places, editor, MCM, paths, limb option), one reader over all scripts for events. Two further runs tried to disprove the 66 suspicions left after merging and removing known ones.
- **Reproduced** = an offline probe with the mod's real scripts failed (game and engine are stand-ins). **Source** = a plain fact in the source. **Read** = by reading only, so "likely".
- Unit tests: 8 files, 0 failed. Mod check: 0 errors, 9 warnings (ids put together in the script, and `rq_target`, which has a fallback).

**Verdict: fix, then check.** 3 High (2 need tight timing), 7 Medium (2 rare) and 1 more Medium that is a decision.

**Status:** findings 1 to 10 and decision 1 fixed after 2.0.1 (2.0.2), each with an offline test that fails on the old code; 1, 5 and 8 also played (8 needed a second fix: `IsAmmo`). Decision 2: psy damage with a separate MCM switch, on by default; decision 3: as recommended; both in the code. Decision 4 (Expand): a paid debt stays a completed task. Low: known limits.

## High

### 1. Death by radiation inside a radiation field is never rescued with the default settings (reproduced)
- Where: [aaa_revival_system.script:380](../../src/gamedata/scripts/aaa_revival_system.script#L380) (`detect_cause`), `actor_on_before_hit`. All targets.
- Trigger: the player dies of radiation while he still stands in the field. 4 s after leaving it he is rescued.
- Consequence: the cause is "anomaly" (rescue off by default) instead of "radiation" (on): real death, text about burns. With rescue from anomalies on: the wrong chance and medicine. Bleeding to death in a field is mistaken too (reproduced), hunger and thirst the same (read).
- Evidence: the field is the sender of a hit every 0.1 s (`RadioactiveZone.cpp:32-76`), its class is in `IsAnomaly` (vanilla `_g.script:2911-2912`, GAMMA the same), and the anomaly test comes before the radiation test.
- Fix: `actor_on_before_hit` ignores radiation hits; they never take health themselves (`EntityCondition.cpp:530-545`), and the code after the hit window finds the right cause. Only swapping the two tests would call a bleeding death "radiation".
- Rule: only a hit that can take health itself is a cause of death. This one place covers all callers.

### 2. Game crash in the talk with a thief (reproduced up to the engine's own check; tight timing)
- Where: [dialogs_revival_system.xml](../../src/gamedata/configs/gameplay/dialogs_revival_system.xml) (`revival_system_buyback`, phrase 2). All targets.
- Trigger: a threat to a neutral thief fails (50 % on Normal), the player closes the talk with Esc or the Use key, opens it again before the next check (5 s) and picks "That backpack is mine".
- Consequence: phrase 2 leads to 3, 4, 5 and 6, none of them available once he has turned hostile; the engine stops the game ("No available phrase to say", `PhraseDialog.cpp:141-144`, newest engine the same).
- Fix: `<next>11</next>` in phrase 2.
- Rule: every phrase with followers has an available one in every state. All phrases of the three dialogs checked; only this one breaks it.

### 3. Everything in a stolen backpack can be lost for good (script side reproduced, engine side read; tight timing)
- Where: `revival_system_stash.script:391-394` (`valid`), `403-420` (`prune`), `revival_system_theft.script:308-315` (`follow`). All targets.
- Trigger: at the hourly check the thief is near the player, has walked over 20 m since the last one and has just crossed a border of the game's map graph that the server doesn't know yet. How often this happens can't be measured offline.
- Consequence: the hidden box gets his new position with the old node. The engine corrects the box later, our record no longer fits. Nothing drops when he dies, no buy-back, and the next opened box deletes the record while the backpack stays hidden.
- Fix: `valid` compares the level, not the exact graph point. Safety net: `prune` makes a box that still exists visible before it drops the record.
- Rule: a record of a hidden box is never dropped while the box exists.

## Medium

### 4. The savior can walk off during the wake-up (decision reproduced, walking read)
- Where: `revival_system_help.script:187` (`set_target`), `330-332`.
- Trigger: danger from the fight is still active after a quick revival or a wake-up on the spot. The same while the talk waits to open.
- Consequence: the game's danger behavior takes him away instead of him standing in front of the player; he isn't placed again. A comment in the code reports the same from a game test for the kneeling, which is protected.
- Fix: `ignore_danger(m == "stay")`. Covers core 642, rescue 161 and dialog 499. Grenades stay excepted; the early run is exposed to danger by design.
- Rule: while the savior is held for the player, danger other than a grenade doesn't take him away.

### 5. Sound jumps after a knockdown by an explosion (reproduced with the engine's formula; one listen needed)
- Where: `revival_system_fx.script:127-136, 326`.
- Consequence: 3 to 6 s after the fall the engine raises the volume every frame, the mod sets its own every 33 or 500 ms: the world flickers between muffled and almost full.
- Fix: leave the volume to the engine until its effect is over, or set ours every frame for about 7 s.

### 6. GAMMA: two heartbeats on the carry map (reproduced)
- Where: `revival_system_road.script:395-398`, `revival_system_fx.script:202-209, 337-351`.
- Trigger: carry with the map (default), survival bar below 90 %.
- Consequence: the heartbeat of the knockdown goes on beside the map's own; the cue "slower = weaker" is lost.
- Fix: `fx.stop_sounds()` in `road_begin`. Rule: only one heartbeat plays at a time.

### 7. Theft and beacon clocks start again at every load and level change (theft reproduced, beacon read)
- Where: `revival_system_theft.script:396-398, 457-463`, `revival_system_beacon.script:216-224`.
- Consequence: a carry of 9 h counts 9 h on the same level and 0 h to another one. A player who loads or changes level more often than once a game hour (10 real minutes) never gets a theft, and a stolen beacon never runs down. In the player's favour, but the settings don't do what they say. Extends the known Low B21/B22.
- Fix: save the time of the last check with the stash data. Rule: every game hour counts once. Decay and debts already do.

### 8. Launcher mode at the fall: all rifle rounds go into the backpack (source)
- Where: `revival_system_items.script:75` (`gun_ammo`). In normal mode the launcher's grenades go.
- Consequence: nothing is lost, but the option promises to keep the ammo that fits the weapons in the slots.
- Fix: read the second ammo list too (`AmmoTypeForEach2`).

### 9. Rare: a rescuer who is only offline is forgotten or counted as dead (reproduced)
Rescuers stand at most 150 m away at the fall and go offline only past 450 m (GAMMA) or 750 m (vanilla): it needs a script that moves them, or a lowered switch distance. Three places:
- a) `keep_savior` (`rescue:142-149`): the fight is won while the savior is offline: no name, no talk, no payment. With the carry map he is found again.
- b) `check_disguise` (`rescue:126`): disguise blown after the fight while another rescuer is offline: real death.
- c) `update_fight` (`rescue:271, 275`): the only rescuer goes offline within 2 s of the fall, or in the 1.5 s before the calculation: real death.
- Fix: the offline path of `road_savior` for a), one shared test "nobody left" for b) and c).

### 10. Rare: a threat can turn the savior and his faction hostile (reproduced)
- Where: `revival_system_buyback.script:259`.
- Trigger: attitude within 100 points of hostile (150 on Hard). The likely case: refusing to pay stops one point above hostile, the same savior steals the backpack, the player threatens him. Friendly thieves are not affected.
- Consequence: everyone in the faction at that attitude is hostile, even when the threat works; "pay" is still offered and does nothing. The option's hint says the savior never turns.
- Fix: the limit that refusing already has, inside `lose_goodwill`.

Also Medium: an unpaid debt without such a limit, see decision 1.

## Decisions for Expand
1. **Unpaid debt (source):** it costs 400 goodwill (600 on Hard) without a limit, so at an attitude of -600 or lower the faction turns hostile (`dialog:388, 417`). The approved design says "No hostility". Recommended: the same limit as for refusing.
2. **Psychic fields (read):** a psy death in one counts as "anomaly" (rescue off), not "psy" (on). Recommended: "psy", because the player sees a psy death.
3. **Only wounded enemies left (reproduced, Low):** the fight goes on for up to 8 s more. Recommended: a wounded enemy doesn't count any more, as already for enemies of the rescuers.
4. **A paid debt counts as a completed task** and towards GAMMA's and vanilla's toolkit reward (source, Low). Recommended: leave it.

## Low
Recommended as "known limit" unless a fix is a by-product. R = reproduced, S = source, L = read. File prefix `revival_system_`, core = `aaa_revival_system.script`.

| # | Finding | How |
|---|---|---|
| 11 | Electric anomaly during an emission or storm counts as the event; a lost rescue only with rescue from anomalies on (core 375) | R |
| 12 | A finisher who gave up is named in the death text; "Give up" is ignored for a few seconds (finish 292-301) | R |
| 13 | Explosion about 4 to 6.5 s into the wake-up: world at 45 to 75 % volume until a load (known C7; a load repairs it) | R |
| 14 | Plain Anomaly: knocked down at a psy antenna and carried to another level: muffled until a load | L |
| 15 | After a carry to another level enemies can target the player under the black screen and red hit marks show; no damage | L |
| 16 | Another mod's forced kill while down: HUD and input are back on the death screen (core 1505) | L |
| 17 | "Not hostile" is cached for the whole fight; only scripts change it (fight 300; known A9) | R |
| 18 | One look of an enemy restarts the kneeling, about 5 s later (rescue 417-431) | R |
| 19 | An escort companion who must not be teleported is moved after a carry on the same level (carry 727) | L |
| 20 | Savior or finisher can act through a thin wall or floor | L |
| 21 | A mod that removes one of several transitions: wrong exit and distance (carry 276-288) | L |
| 22 | The savior changes on the road: the place isn't checked again for his faction | L |
| 23 | Player lies off the AI map and the savior is busy for a moment: no quick revival | L |
| 24 | Ambush against an invulnerable novice: "won" with attackers standing; a fully invulnerable squad: "won" without a fight (road 663-719) | R / L |
| 25 | Old message of the mod stays over a second knockdown within 10 s (hud 528) | S |
| 26 | MCM button for anomalies shows 0 while it switches some on (zones 194) | R |
| 27 | Log only: false "heartbeat stopped"; debug test starts the real quick revival cooldown | S |
| 28 | Switched-off random anomalies speed up the decay, up to x2 (stash 216-237) | L |
| 29 | Debt runs out while its talk is open: "We are even", nothing paid (dialog 726-737) | R |
| 30 | Disguise: limit of a refusal and the end of an enemy's debt use the worn faction (dialog 197, 379-396) | L / R |
| 31 | A cancelled debt task sets no grudge, the readme says it does; no way to cancel found in vanilla | R |
| 32 | Companion from a special squad: medicine by chance instead of his inventory (meds 115) | L |
| 33 | Battery warnings come again after the beacon was put away (beacon 97) | R |
| 34 | Squads crossing the level are never thieves (theft 94) | L |
| 35 | The grace period ends inside a long sleep or carry: the whole block counts (theft 191-213; Easy) | S |
| 36 | A creditor can be a stranger thief: his offer comes only after the debt is paid (theft 104) | L |
| 37 | Savior removed while the talk waits, id reused: talk with the wrong object (dialog 537) | L |
| 38 | Two exported place lists with the default name, or Russian names of equal length, have the same file name: one hides the other (places 575). Worth fixing if lists are shared | R |
| 39 | An exported list put in place of `places.ltx` isn't read, and the next save replaces the good backup (places 140). The hint invites it | R |
| 40 | A map name from a shared list can't be reset to the game's own (places 295) | R |
| 41 | "Go there" skips the question about unapplied MCM changes; to another level they are lost (editor 322) | L |
| 42 | A built-in place moved far on its own map: the savior's squad is put at the old spot (places 373-387) | L |
| 43 | "Custom balance" shows old saved values until a preset is picked again; the hint says otherwise (mcm 86-98) | L |
| 44 | The limb option does nothing with the original Body Health System; a readme line is enough | L |

Another Ironman mod that replaces the game's own could count further deaths while down (known A21/A22; no such mod known). Scripted kills during an emission on plain Anomaly: known A17.

## Open
- Does a savior's squad that is offline at a carry to another level come online within about 6 s? If not, the talk and the debt are missing. Test: one game run with his squad on another level. Decided by the log lines "teleported to you, waiting until he is online" and "stands / moved in front of you".

## Checked and not a bug
- A psy death scene can't outlast an emission; `ChangeLevel` can't leave the player stuck; turned rescuers aren't counted twice; perk artefacts don't run when NPCs shoot a rescuer; another talk can't count as the savior's; the talk window does close at a second knockdown; "Go there" from a vehicle is safe.
- Intended: nobody runs early while the nearest companion fights; the creditor greets with the debt; hours of a carry count for theft and beacon; a hand-edited list without its footer is replaced by the backup.
- Configs, installer, recipe, presets against the limits of their sliders: nothing found.
- GAMMA's `grok_bo` changes an NPC's health only when the player shoots. The case behind finding 12 of 2026-12-29 and finding 2 of 2027-01-01 (GAMMA cutting a rescuer's health in a fight between NPCs) doesn't come from that script. The code is harmless; two unit tests model a case it doesn't cause.

## Not covered
- Nothing was run in the game. By reading only: the L rows; the walking in 4 and the loudness in 5.
- Wording of the texts, Russian texts, contents of the `.ppe` and `.anm` files, positions of the built-in sleep places, `revival_system_grid.script` (data, checked by script only).
- `dev2` was compared only for the files named in the findings; the newest engine only for 2.
- What other mods leave switched off after a cancelled death (DOGMA, Arena Reforged, Soulslike, several weapon and scope mods of `Claude Test`); AlifeTactics; stash mods such as Autolooter.
- Knockdown in a vehicle, on a ladder, in deep water or in a level-change zone.
- Open points of the earlier reviews ("Likely, needs a game test first", Low) weren't judged again unless named here.

## Recommended order
1. 1, 2, 3 and 10 with decision 1: small fixes, each with its probe as a red test.
2. 4, 6, 7, 8, 9, then 5.
3. 11, 12, 38 and 39 as by-products; the other Low ones stay known limits.
4. One game run: radiation field, savior during the wake-up after a fight, explosion (listen), carry with the map (one heartbeat).
