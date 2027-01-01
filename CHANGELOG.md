# Changelog - Revival System by Expand

- 2.1.0: findings 1 to 10 and decisions 1 to 3 of the full review (`docs/reviews/2027-01-01-full-review.md`), and the findings of `docs/reviews/2027-01-01-review-2.0.1-changes.md` fixed since 2.0.1.
  - Own faction (Expand): neutrals of the player's faction (the one he wears) use `revival_system_balance.own_chance` per preset, never below `neutral_chance`; unlisted factions always help. No MCM option.
  - Refusal (Expand): new `revival_system_refuse.script`; `pick_sides` returns `refused`, `wait_scan` lets the nearest free one speak once per knockdown, 1.5 s after the fall or later. Recordings per voice checked by length, text by `revival_system_hud.show_line`. The death screen names him (`death_refused`) when nobody came.
  - Causes: new MCM switch `cause_psy_field` (on): a psy death in a psychic field counts as psy damage, this switch alone decides if it is rescued. Radiation hits are never the cause of a death in a field: radiation is rescued as set.
  - Fight: wounded enemies are out of it (no 8 s wait, rescuers and the calculation leave them alone). A rescuer who is only offline doesn't lose the rescue before the time on the ground is up.
  - Carry: an ambush is lost only when no rescuer lives any more. An offline savior's faction counts for the choice of the base.
  - Goodwill: threats and unpaid debts stop one point above hostile, as refusing does. A level change during the savior's talk makes it a debt.
  - Theft: no crash in the talk after a failed threat, a hidden backpack is never dropped from the records. Theft and beacon clocks are saved.
  - Wake-up: danger other than a grenade doesn't take the savior away. Sound: the explosion deafening stays the engine's, one heartbeat only.
  - Items: both ammo lists of a gun with a launcher stay. Balance: `neutral_chance` Hard 35 (was 25).
- 2.0.1: findings 1 to 3 of the code review of 2.0.0 (`docs/reviews/2026-12-25-review-2.0.0.md`) and all three of the review of 2.0.1 itself (`docs/reviews/2026-12-25-review-2.0.1.md`).
  - Carry: an emission or psi storm running at the carry ends with it (Expand). `end_events` after the time skip: `started` = false, then the manager's own `end_surge(true)` / `finish(true)` clears waves, sounds and weather. Nobody is killed, it is not counted (statistics, stash decay), and the "end" event is sent. Before, a carry shorter than the rest of the emission only moved it closer to its deadly wave. Waking up on the spot leaves it running.
  - Disguise: when the last online rescuer turns hostile during the real fight, one who is only offline still counts. The fight stays open until its timers, then it is lost. After the fight: "exposed" as before.
  - Log: three lines in every xray log with the version (knocked down, rescue over, rescue failed), also without "Debug". With "Debug" on, the enemy check goes on for 60 s after the rescue (`watch_awake`): first YES and NO of every hostile NPC and mutant, whether a mod's `on_enemy_eval` decided it, and totals.
  - Reason for the last one: a player on 1.8.0 was ignored by all enemies after a revival; cause unknown, not fixed by this version.
  - Carry: an error in the emission / psi storm manager or in another mod's "end" handler is logged and the carry goes on (`end_event`, one `pcall` each); it would have ended the rescue in a real death.
  - Limbs: the right-hand finger bones 37 to 45 count as the right arm, in "Full limb fix" and for the knockdown (`limb_bone`). Before, Body Health System chose a limb at random.
  - Wake-up: a death cancelled during the wake-up animation (emission wave) sets the MCM wake-up health again, not full health.
  - Second review (`docs/reviews/2026-12-25-review-2.0.1-second.md`), both findings and the older open ones:
    - Debts, buy-back: our start dialog is set again on every check while the rescuer / thief is online, not talking and not wounded. Before, it was set once and the game's meet manager could overwrite it (after a load or when he came online): no way to pay until he went offline.
    - Buy-back: a thief whose failed threat turned him hostile does so on the next check (5 s) when the talk is closed before his last answer. `st.turned` = "done" afterwards, so only once.
    - A script error after a successful rescue (blackout, carry, wake-up) no longer kills: the player wakes up at once where he is (`wake_after_error`). On the ground, or with the rescue lost, still the real death.
    - MCM: Reset on tab Main also takes back the sliders the picked preset filled on the other tabs; no more "not valid" lines in the log when a preset is picked.
  - Tests: new `tests/unit/review_201b_test.lua` (11), three more in the workspace's `mcm_balance_test.lua`.
  - Tests: new `tests/unit/carry_log_test.lua` (7) and `limbs_wake_test.lua` (3), two more in `rescue_test.lua`. Reproduce in game: start an emission, get knocked down by something else, be carried under 1 km: `surge_manager.is_started()` is false after waking.
  - Full review of 29 December (`docs/reviews/2026-12-29-full-review-2.0.1.md`), findings 1 to 18 fixed, each with an offline test that fails on the old code (`tests/unit/review_201_full_test.lua`):
    - Psy (1): vanilla `arszi_psy` no longer starts or keeps its death scene for a death we cancelled; a flag left in a save is cleared at load. Input stays off when another script switches it on while down (not on Quark, which lacks `level.is_input_captured`).
    - Carry (2): `carriers` falls back to the other rescuers and companions, offline and wounded ones last.
    - Cause (4, 5, 6): the wave and the storm's own kill come before the last hit; hits without power are no cause.
    - Thirst, hunger (7): at the wake-up eased just below the level that costs health, with or without a drink or food (thirst: one game hour below).
    - Items (8): quest packages (`IsItem("quest")`) stay on the player.
    - Fight (9, 11, 12, 13): invulnerable rescuers survive the calculated fight; kills by strangers aren't billed; rescuers' half damage also counts for a deadly hit on GAMMA; just-killed rescuers no longer count as alive.
    - Savior (10): wounded, fighting or gone while kneeling = another one takes over.
    - Savior's run (review A2 and run 20261230-131054): he counts as arrived when he kneels, up to 4.2 m away (before 3 m, so no quick revival). Past his time limit, and for "stuck", moving 1 m counts as coming, not only getting 1 m closer in a straight line; still 30 s more at most.
    - Sitting savior (run 20261230-205626: up to 17 s to get up, another one came): `stop_animation` also ends the animstate (sitting, animpoints) when his run starts; he gets up at once (Expand).
    - Talk after the wake-up (review, decision 2): `main_hud_shown` replaced by `no_time` (window, scope, binoculars, savior fights): `OPEN_MAX` stands still meanwhile, `WAIT_MAX` 120 s in all. A hidden HUD doesn't matter.
    - Refusing to pay (decision 3): `refuse_loss` stops one point above hostile, for him and for his faction (without personal goodwill and the rank bonus).
    - Emission or psi storm (decision 4): no quick revival (`decide`). Waking up on the spot anyway (no carry): it goes on (Expand, option B).
    - Creditor hostile (decision 6): debt void, no goodwill loss; not while the player is disguised.
    - Arena at the Bar: no rescue during a fight (`in_arena`: infos `bar_arena_fight_1` to `_8`, old arena by zone). His items lie in the arena box.
    - Uninstall texts name a stolen backpack.
    - Quiet anomalies (14): leave the list only once the engine reports them on.
    - Sleep places (3, 15, 16): names quoted and cleaned in lists, ids from level, time and position, footer accepted anywhere. Places added before keep their old ids.
    - Theft (17): thief died with the bag = message at the old spot, once.
    - Other mods (18): compass, weapon sway and movement sounds that shut down at the cancelled death run again after the wake-up.

- 2.0.0: the balance release (Expand): 1.10.0 was never public, so this is the first public version with the balance presets; plus findings 1 and 2 of the code review of 2026-12-24 (`docs/reviews/2026-12-24-review-1.10.0.md`).
  - Fight: with only an offline rescuer left and enemies still here, the real fight no longer ends as won at once. `fight.status()` also returns the living online enemies; `update_fight` uses that number when no rescuer is online, so the 1.9.2 rule works now: open until the timers, then lost. No enemy left = won, a rescuer who comes back fights on.
  - Finishing: enemies who join during the fight (walked in, or by a hit) are added to `seq.enemies`, so they can finish the player and count as the killer. Those who joined since the last scan are added when the fight ends.
  - Tests: new `tests/unit/rescue_test.lua` (7 tests; 5 of them fail on 1.10.0).

- 1.10.0: one balance preset (Expand's balance review; numbers approved 2026-12-24, `docs/notes.md` "Balance presets").
  - Changed sliders stop counting until "Custom balance" is on; "Mild" / "Harsh" payment starts on Normal.
  - New `revival_system_balance.script`: values per preset (`presets`, Normal = defaults) and `fixed` values. MCM `main/balance`, `main/custom_balance`; with the checkbox off `load_settings` takes the preset, never the saved sliders. Search and payment presets removed.
  - Normal changed: `falloff_half` 120 -> 60 min (half of the carries on one map take 15 min or less), `em_device` 25 -> 10 % (a beacon in a stash was nearly empty after 2 days), rescuer distance with "Only if seen or heard" off 60 -> 80 m.
  - Two distances instead of one: `rescue_radius` (new, friendly and neutral rescuers with "Only if seen or heard" off) and `radius` (now enemies only). Companions always up to 150 m, also with that option off (was `radius`).
  - An enemy from outside `radius` joins the real fight when he hits a rescuer; before, the fight could be won while he was still shooting. Like the others he then forgets the player.
  - Fixed, no slider: 10 fall speeds, "No hits time", the threat's base goodwill loss, 16 decay factors (item, place, ground, anomaly).
  - Tests: unit tests for the distances and the joining enemy; workspace `mcm_balance_test.lua` (now also mods with several pages).

- 1.9.7: MCM "Quiet anomalies while down" is off by default and marked experimental (Expand).
  - `DEFAULTS.quiet_zones` false (MCM `def` reads it). The option's description says: experimental, enable only with the rescue from anomalies allowed (Causes, Anomalies, "Can be rescued"). A player's saved value is not changed.

- 1.9.6: D.O.G.M.A's compass stays hidden while the player is down.
  - HUD: `zzzz_dogma_gui_compass_05_hud` (the compass's HUD dialog) joins `HUD_WINDOWS`: hidden by name every tick while down, shown again at the wake-up, only when that mod is loaded. It follows only its own key / MCM state, never `main_hud_shown()`, so nothing hid it (Expand's screenshot). Autotest: `hud_windows` checks it too.

- 1.9.5: nits 3-5 of the third code review of 2026-12-18 (`docs/reviews/2026-12-18-review-1.9.3.md`) and the way-on-foot timing.
  - Dialog: the tick of a payment dialog whose player is dead or missing ends it through `finish()` (cleanup only: no debt, no goodwill loss) instead of only clearing `cur`.
  - Comments only: the zones header says "since 1.9.0"; the `tick` comment names the modded exes' queue (accepts either return value; `return false` kept).
  - Way on foot: measured offline with the engine's LuaJIT, farthest pair of ground cells per map: zaton 11 104 cells / 12-13 ms, k01_darkscape 9 482 / 8 ms, jupiter 9 046 / 7 ms, marsh 5 731 / 4 ms, escape 5 150 / 4 ms; worst case (no path) about 20 ms. The 20 000-cell cap never triggers on vanilla maps; item closed, no code change.

- 1.9.4: third code review of 2026-12-18 (`docs/reviews/2026-12-18-review-1.9.3.md`, findings 1-2) and the open items Expand decided the same day.
  - Rescue: new MCM "Fight on the savior's way" (`rescue/reopen_time`, 0-60 s, default 20; finding 7 of the first review). A fight opened again because the savior met an enemy or another rescuer on his run may go on that long past the time on the ground before the rest is calculated (`seq.t_reopen_end`); before, it was calculated on the next tick. 0 = the old behavior.
  - Stash: value and beacon are read again when a stash box is closed (`ActorMenu_on_mode_changed` with `last_mode` 4; no decay then), so a thief asks for what was in it when the player left and marks only a beacon that is still in it.
  - Stash: a record dropped because its stolen box is gone also removes the beacon's map spot on the thief.
  - Stash decay: a box a thief dropped elsewhere records its new place (level type, ground, cover rays, anomalies) at its first opening (`rec.resite`, `record_place` split out of `begin`; Expand's choice "recompute everything", one cover scan per drop). The decay at that opening still uses the old place.
  - Debts: a debt that grew keeps every stash with its part of the sum (`r.boxes`); an unpaid debt sets the grudge on each of them. Debts saved before 1.9.4 (`r.box`) are read as one stash for the whole sum.
  - HUD: without Body Health System its ~100 picture statics are no longer looked up every tick while down (checked once per session).
  - Way on foot: the search stops after 20 000 expanded cells (fixed; the biggest vanilla grid has 17 565) and the straight line is used; with MCM "Debug" each search logs its cells and time (2026-12-08 finding 6, to be measured).
  - Damage balancer wrapper: comment only (nit 9 left as it is).

- 1.9.3: nit 3 of the second code review of 2026-12-18 (`docs/reviews/2026-12-18-review-1.9.1.md`).
  - Core: a Lua error in a stage of the knockdown tick no longer repeats every 500 ms with the player down and input off: the rescue ends as a failed one (real death; a debug test only ends). If that death fails too, `watch_death` gives screen, sound and input back (`tick_failed`, `pcall` around the stage).

- 1.9.2: fixes from the second code review of 2026-12-18 (`docs/reviews/2026-12-18-review-1.9.1.md`, findings 1-2).
  - Real fight: when only offline rescuers are left and enemies are still near, the fight is lost once the ground-time or no-hits timer runs out (Expand: "count it as lost"). 1.9.1 sent it to the calculation, which sees online fighters only and called it a rescue without a fight (`revival_system_rescue.update_fight`). A rescuer who comes back online before the timer still counts.
  - Stash value (finding 2): recorded after every batch of the item move, from the items really moved (`revival_system_items.step`). A move that ends early (box gone, item move timeout, level change) left the box without a value, and a thief offered it back for 0 RU; the value no longer counts items that had left the player before the move.

- 1.9.1: fixes from the code review of 2026-12-18 (`docs/reviews/2026-12-18-full-review.md`, findings 1-6).
  - Real fight: a rescuer who only went offline no longer counts as dead; with no online rescuer left but one alive offline, the fight stays open until the ground-time / no-hits timers calculate it (`revival_system_rescue.update_fight`, `offline_alive` moved above it). Before: outcome "lost" at once, the enemies came to finish the player.
  - Items: when the stash box goes away after items were moved into it, the box, its spot and record are kept and the rest stays on the player; only a box that never held anything is released (the 1.7.6 path).
  - Quiet anomalies: a listed anomaly that is offline when they are switched on again stays listed (saved, switched on by the next `stop()` or the MCM button) instead of being forgotten while still off. Header notes that an anomaly another mod switches off while the player is down is switched on with ours. MCM message text: "Still waiting (other levels, or too far away)".
  - Carry: the way on foot (carry minutes, map line) ends at the point the player is put at (wake-up point, the base's smart terrain), not at the sleep zone (`way_to` ran before `resolve`).
  - Road: an ambush at the very end of the way no longer divides by zero in the survival rate.
  - Core: an error while the knockdown starts (input, HUD and damage already off, no tick yet) is caught: everything is undone (`cleanup`) and the death goes ahead (`try_revive` returns `error`).

- 1.9.0: MCM "Quiet anomalies while down" (`screen/quiet_zones`, default on; Expand 2026-12-18). New `revival_system_zones.script`.
  - At the knockdown one `level.iterate_nearest` scan (30 m, fixed) switches off every enabled anomaly with `disable_anomaly()` (campfires and radiation / psy fields skipped); the core's `stop_parts`, the same-level carry and `actor_on_first_update` switch them on again (`enable_anomaly()`).
  - A disabled zone stops its idle particles, sound and light (engine slow mode); the zone section's `idle_particles` are replayed with our own `particles_object` at the zone position. Idle sound and light stay off.
  - Meanwhile the quiet zones don't react to NPCs and mutants either. The MCM switch takes effect at the next knockdown.
  - Safety net (Expand): the engine saves a zone's off state (`CCustomZone::save`). The ids the mod switched off (with section and level) are saved in `m_data.revival_system_zones` (v 1; normally never written, saving is blocked while down) and switched on again at the first update after a load; entries of another level wait for that level.
  - MCM button "Switch anomalies back on" (`screen/zones_reset`): the same for the current level, with a message box; refused in the main menu and while down. Only the mod's own ids: Dynamic Anomalies, dynamic anomaly fields and quest effects switch anomalies off on purpose, so no blanket re-enable.

- 1.8.0: MCM "Black screen on death" (`screen/death_black`, default on; a player's request, Expand 2026-12-16).
  - Off: no black screen and no silence for a death without a rescue, a destroyed head (Body Health System), giving up and being finished off (stalker or mutant). The HUD stays hidden and the death reason is shown on its own static instead of the black layer (`clear_death`, `hud.reason_later(key, true)`).
  - Unchanged: a death while the screen is black already (blackout, carry, calculated fight) stays black; successful rescues keep their blackout.
  - The modded exes' first-person death (`first_person_death on`) has its own slow fade to black; the mod does not touch it.

- 1.7.9: fixed a crash when the player pays the rescuer or pays back a debt (player report, 2026-12-16).
  - `LUA error: ! No such operator [__eq] defined in class [game_object]`, `dialogs.script(1377) : relocate_money`. Base GAMMA's `dialogs.script` (Darkasleif's Stop Selling Documents, 0.9.5.1 and `dev2`) compares `victim == db.actor` there; the engine defines no `==` for game objects.
  - `revival_system_dialog.pay_to` transfers the money itself (`actor:transfer_money`) and shows the news line with `news_manager.relocate_money`, as the stash buy-back does.
  - Reproduce: GAMMA's `dialogs.script` must win (not UDE or Companions Don't Die Reworked); get rescued by a neutral, choose to pay. Before: crash. Now: the money goes to the rescuer. The same with a debt paid later.

- 1.7.8: the finisher (Expand's video, 2026-12-09: a merc walked away calmly for ~4 s after the knockdown, then ran up and aimed over the camera).
  - He sets off at once: `fin.start` no longer waits for `see_at` (the end of the first blink, 3.5 s + fall lag); the "alone" scan picks him on its first pass. `see_at` now only holds his aim and shot (`revival_system_help` hold: he stands over the player in `threat`) and a mutant's last attack; time limit and stuck check count from the end of the hold. `seq.fin_wait` is gone.
  - Aim: `state_mgr_direction.turn` takes the direction from his feet to `look_position`, so the camera point 0.45 m up came out level with his eyes (debug log: `at you 0`). The look point is moved down by his eye height (`EYE_Y` = 1.6 m, fixed), so he aims from his eyes at the camera.
  - Reproduce: MCM "Always go down" + debug log, bleed down 5-20 m from one hostile stalker with nobody to help. Before: he walks away for ~4 s, then comes; the shot line says `at you 0`. Now: he comes at once, waits until the eyes open, the gun points down at the camera, `at you 1`.

- 1.7.7: no rescue for a death while a sleep is running (Expand, 2026-12-08: review findings 2-3, option "no rescue" instead of a patch of SleepAnimationImSleep).
  - `try_revive` refuses when the player has the info `actor_is_sleeping` (vanilla and SleepAnimationImSleep set it from the start of the sleep to its end); outcome `sleep`, death screen line "You died in your sleep." (`st_revival_system_death_sleep`). The test key ignores it.
  - Why: SleepAnimationImSleep has no way to stop a sleep from outside, so a knockdown during its ~20 s animation let it finish in the middle of the knockdown (camera driven every frame, console music and effects volume at 0, input given back, a `save ... - sleep` while down).

- 1.7.6: fixes from the code review of 2026-12-08 (`reports/revival-system-review-2026-12-08.md`, workspace).
  - Items: when the stash box does not come online within 5 s, the items stay on the player as before, and now the empty box is released, its map spot removed and its stash record dropped (`revival_system_stash.forget`), so theft and buy-back can't act on an empty bag (finding 1).
  - News window: moved off screen by an offset of 5000 instead of to x = 5000, so the way back needs no saved position. A load during "Hide news after waking" brings it back: `actor_on_net_destroy` shows it and drops the timer, and `actor_on_first_update` moves a window still off screen back (a same-map load keeps the HUD) (finding 4).
  - Theft: a stolen stash dropped by its thief takes the level of the drop point (`rec.lvl`), so a later theft's "stash gone" line uses the right level (finding 5).
  - Nits: the comment above `die()` describes the 1.6.0 Ironman count; the debug `is_enemy` wrapper notes why it stays; script headers of theft, buy-back, beacon, meds and stash carry the version (added to `versionFiles`); `CLAUDE.md` lists every script.
  - Not in this version: the SleepAnimationImSleep compatibility patch (findings 2-3, waits for Expand's OK on its design) and a cap on the way-on-foot search (finding 6, needs a timing first).

- 1.7.5: no gameplay change. The source comments of the beacon, buy-back and theft scripts point to the design notes in their new place (`docs/notes.md`, moved out of `CLAUDE.md`).

- 1.7.4:
  - Severe thirst takes priority when both hunger and thirst are critical. A rescue drink lowers thirst by its normal amount.
  - A recovered stash applies the spent charge to the beacon that transmitted, then checks the remaining beacons.
  - The Sleep Place Editor keeps the previous complete list and reports write or close failures.
  - The Fall speed hint explains the normal-speed fallback on executables without camera speed support.

- 1.7.3: Energy Drink, UCC Cold Brew Coffee and Tea "The Beak" now count as aid for thirst knockdowns alongside Beard's Tea and water.
- 1.7.2: Seraphim's protection applies only to the hit that triggers it through Actor Damage Balancer. Later deaths use the normal revival and Ironman rules.
  - The carry checks for a living carrier before arriving, including offline rescuers and ambush replacements. An effective 0% survival chance now always fails on the road.
  - A buy-back offer stays tied to one backpack. The thief charges only after the backpack reaches the drop point. Failed handovers show a failure line.
  - LuaJIT 2.0 compiled all 28 shipped scripts and passed 21 focused checks with mocked engine objects. `mod-check`: 0 errors, seven existing dynamic-string warnings. In-game tests on 2026-12-05 passed all 14 distinct scenarios in `Test Profile` using the 1.7.2 live link, Quark 1.5.2 on modded exes 2026.11.21, and an isolated copy of `claude_test`. Reports `20261205-004321`, `20261205-004917`, and `20261205-005640`. The initial carrier-removal setup left the NPC alive. Its corrected offline-death case passed on rerun. No Revival System Lua failures or fatal crashes. Base profile `G.A.M.M.A` had the mod disabled and was not tested.
- 1.7.1: the three base GAMMA HUD windows hidden by name again while down (Expand, 2026-12-03, after watching the 1.7.0 test run: Identification UI was on screen).
  - `HUD_WINDOWS` back in `revival_system_hud.script` (the 1.4.0 code): `actor_status` (status icons, shown while down with G_FLAT's Status Icons Always Shown), `ui_sidhud_mcm` (G.A.M.M.A. Minimalist HUD's radiation bar; Expand: hide it always, it may only have been empty in the test) and `factionID_hud_mcm` (Identification UI). Each module looked up with `rawget` (absent = skipped), its `HUD` window hidden every tick while down and shown again by `show_extras` (only the ones the mod hid); a load forgets them. Debug line "HUD window hidden: <module>" once per window and knockdown. The 1.5.0 callbacks `revival_system_on_down` / `_on_up` stay for other mods. On a real death the windows stay hidden (black death screen).
  - Death reason on the black death screen (Expand): appears 0.8 s after the black screen starts (was 0.2 s) and fades in over 0.2 s (its text color's alpha 0 -> 255, a time event each update; color as in `revival_system_black.xml`). `BLINK.reason_delay` 0.8 s and `BLINK.reason_fade` 200 ms in `revival_system_fx` (fixed). The black layer itself still goes up at `BLINK.death_text` 0.2 s (the end of the fade to black: no tracers over it). The fallback without the black layer (custom static / message line) shows at 0.8 s without a fade. Autotest runner: waits 2 s after a death for the reason line (was 1 s).
  - Run automatically 2026-12-03 (run 20261203-223532, profile `Claude Test`, save `claude_test`, live link = 1.7.1 code, Quark on Modded Exes 2026.11.21, 8 min): 8 of 8 PASS, 0 Lua errors, 0 FATAL. New `hud_windows`: all three windows loaded, shown before the knockdown, hidden 3 s into it, all shown again after the wake-up; "HUD window hidden" for all three in every knockdown of the run. `hud_events`, `down_state`, `rescue`, `saveload`, `load_down` PASS. Death reason: `finish_real` 0.81 s and `luck_real` 0.81 s after the death in the mod's log (402.16 -> 402.97, 435.31 -> 436.12). The fade-in is not measured (for Expand, by eye).
  - Checked in the logs of the 1.7.0 run, no change needed: on the last Ironman life with the cost on, the death goes straight to the black death screen with no knockdown (run 20261203-220555, `im_last`: "last Ironman life: no rescue", then "death without a rescue (life): black screen" 0.5 s later, no "knockdown:" line).
- 1.7.0: code review (Expand, 2026-12-03): one bug fixed, duplicated code merged, no other gameplay change.
  - Fix: "Destroyed head = death" (MCM) worked only for the debug test since 1.3.0. Body Health System's own `actor_on_before_death` sets every limb back to full (**verified**, `zzz_player_injuries.script`), and since 1.3.0 the mod's death decision runs after it, so a head at 0 was never seen and the limbs woke up at the values after BHS's reset. Now `revival_system_limbs.snapshot` copies BHS's limbs (and temporary health) in a death handler registered at the core's `on_game_start` (`RegisterScriptCallbackPre` where the engine has it, 2026.10.11+; else the `aaa_` file name puts it before BHS's `zzz_` one); `head_gone` and the limbs at the knockdown read that copy when it is at most 100 ms old (fixed). The "every limb full but one hurt" guess is gone.
  - Beacon: the `trade_manager.update` wrapper returns every result of the original (was cut to three) and reads the profile before the call.
  - Rescue price and buy-back price: one price factor (`revival_system_dialog.price_factor`, 1 - goodwill / 6000 within 0.75 .. 1.25), one `goodwill_share`, `community_of`, `pay_to`, `lose_goodwill` shared by the dialog and the buy-back (were copies). Same values.
  - Core: one list of everything a knockdown stops (`stop_parts`, used by the cleanup and by the carry's level change), one "UI back" helper, and `die()` uses `black_death()` (black screen, silence, death reason) instead of its own copy.
  - Settings: `load_settings` converts every MCM value once to the type of its default (a wrong type gives the default); everything reads `cfg.<key>` without its own fallback (18 `tonumber(cfg.x) or DEFAULTS.x` and the `num("x", default)` copies of the stash, beacon, theft and buy-back gone). The MCM menu takes every `def` from `DEFAULTS` (`aaa_revival_system.defaults()`) and the causes from `causes()`: `DEFAULTS` is the only list of defaults now. All 147 defaults checked equal before the change.
  - Fight: one calculated fight `revival_system_fight.simulate` for the rescue (`resolve`) and the ambushes on the way (the road had its own copy); one power function for game and server objects (`power_se` kept as a public name). Same rules; the random draws differ (the end-of-round check no longer draws random numbers, the rivals are shuffled only in rounds with rivals), so a fixed seed gives other results than 1.6.0.
  - Rescue: one story-NPC check, one "rescuer alive offline" loop, the "savior is gone" case goes through `takeover`; savior choice by one rule (`savior_value`) in `pick_sides` and `pick_savior`.
  - Ironman, last life (Expand, 2026-12-03): with MCM "Revival costs a life" on, no rescue on the last life (a real death, as before). With it off the revival is free and now works on the last life too (until 1.6.0 the last life always blocked it). Exception: when the mod could not take over Ironman's death count (another Ironman mod), vanilla's handler has already deleted the saves, so the last life still blocks. MCM hint and readmes updated. New scenarios `im_last` (4 of 5 deaths, cost on: no rescue, outcome `life`, counted once, the scenario's save deleted; a real death, run last) and `im_last_free` (4 of 5, cost off: rescued, nothing counted, file and memory stay 4).
  - Review items 6-15 (Expand: "do everything", 2026-12-03):
    - Finisher's shot (7): taken from the engine's `bullet_on_init` only (**verified**: in the modded exes since 2023.06.17, before the 2026.5.5 baseline). The 100 ms magazine read (older than the bullet hook, 0.6.35) is gone; no recorded case where only it saw a shot (**inference** from CHANGELOG / CLAUDE.md). No bullet within 3 s of the shot order: the weapon's shot sound and the death, as before.
    - Survival bar on the map (8): a straight fall to its target, worked out again each step: the death point (bar empty there) when the roll means death on this way, else the end of the way at start x (0.2 + 0.6 x chance) (the minimum loss of 0.9.7, now exact). A delay bends the line. The roll and the odds are unchanged; the bar looks different.
    - Carry destination (9): `best_place` sorts the list again when a place turns out farther on foot (was a hand-made insertion with nested loops); the way on foot of the chosen place is kept from that check (was computed twice); the lab check is a lookup set.
    - `tick()` (10): one function per stage (`stage_knock`, `stage_black`, `stage_road`, `stage_carried`, `stage_wake`), the same code.
    - Old Sleep Place Editor addon (11): its compatibility code is gone: the note on the "New place" page and its string, the startup warning, `API = 1` in `revival_system_places`, reading its saved "Go to" key. Players who still have the old addon installed get no hint to remove it any more.
    - MCM "Hurt limb = the bone hit" (12, Expand: keep both): its hint says it has no effect with the installer option "Full limb fix".
    - Shared helpers (6) in `revival_system_log`: `log` (debug flag set by the core's `push_settings`; replaces the copies in 12 parts and the dialog's own flag), `errf`, `ctime` (CTime from a saved table, 5 copies), `NO_NODE`, `ENEMIES`, `CAUSES` (core, meds). The items, road and carry parts keep their own `log` (their flag is the job's / a parameter). `LIMB_OF` stays twice: the FOMOD "Full limb fix" file has its own.
    - HUD while down (14): Body Health System adds the suffix of its display ratio to its picture statics (**verified**, `zzz_player_injuries.script`), so `hide_extras` looks up every group only until one of its statics exists, then only that group: 33 lookups per tick instead of 97. A new knockdown or a load starts over.
    - Finisher check (15): who may finish the player off is decided in one place (`finishers`) for `start` and `pick`.
  - Checks: mod-check 0 errors, the same 7 warnings; ALAO GREEN 19 / YELLOW 104 / RED 3 (1.6.0: 22 / 107 / 3; the 3 RED are the same old ones).
  - Autotest runner: new scenario `refactor_1_7` (no knockdown): MCM defs = `DEFAULTS`, price factor vs the runner's formula, `simulate` vs the runner's copy with a fixed seed (3 cases incl. rivals), the beacon wrapper's results. Regression scenarios for the changes: `head`, `head_off`, `torso_zero`, `limb_*` (head death, limbs), `finish_real`, `lost_real`, `luck_real` (die / death screen), `saveload`, `load_down`, `carry_here`, `road_level` (cleanup, level change), `fight_calc`, `rivals_calc`, `road_win`, `road_lost` (fight), `takeover`, `run_late`, `rival_wounded`, `wounded_last` (rescue), `pay_now`, `mcm_page` (price, MCM); for 6-15: `finish_real`, `finish_lost_real`, `finish_stalker` (shot), `road_die`, `road_map` (bar), `carry_here`, `carry_here_far`, `lab_carry` (destination), `down_state`, `load_down` (HUD statics), `places` suite (editor without the old-addon note).
  - Run automatically 2026-12-03 (profile `Claude Test`, save `claude_test`, live link = 1.7.0 code, Quark on Modded Exes 2026.11.21): runs 20261203-214130 (14 scenarios), -215303 (12), -220555 (7, real deaths), -221110 (places suite, 9), places `-Isolated` (`ed_basics`, `ed_go_level`), `lab_carry` from `claude_lab_agr` (`-Isolated`), `luck_real` rerun. Every scenario PASS in the end, 0 Lua errors, 0 FATAL. First-run FAILs, all **verified** runner bugs, fixed in the runner and rerun: `refactor_1_7` (Xlib's `xevent` hooks `trade_manager.update` after the beacon: the wrapper is now looked up down the upvalue chain), `limb_reset` (the runner still faked the 1.6.0 assumption, limbs reset after each hit; now reset in a death handler like BHS), `road_die` / `luck_real` (verdict taken in the 0.2 s between the death and its reason line; the runner waits 1 s after a death), `ed_basics` (runner expected the editor header 1.2.0). Ironman: `im_last_free` (cost off, last life: rescued, calls 0, file 4, memory 4) and `im_last` (cost on: no rescue, death counted once, the scenario's save deleted) PASS. Not tested by Expand yet; not run in base GAMMA profile `G.A.M.M.A`.

  - Medicine lists (Expand, 2026-12-03): Fentanyl (`tetanus`) added to stalker, and mutant, explosion, anomaly, fall and other take the same list as stalker (anomaly gets morphine too); morphine removed from bleeding. Hunger also takes Russian chocolate (whole and half), Chocolate protein bar, Hercules, Raisins and Strong energy drink. New list `revival_system_meds_thirst` (Purified water, Mineral water, Sparkling water, Beard's tea): a hunger knockdown whose reason is thirst uses it (`revival_system_meds.list_of`); until now it took the hunger list, whose glucose shots raise thirst (`eat_thirstiness` 0.1). MCM switches stay the hunger cause's.
- 1.6.0: Ironman without rewriting save files (B6, a modder's review; Expand chose it 2026-12-03: keep MCM "Revival costs a life", take vanilla's count over).
  - Vanilla `gamemode_ironman` (and Sleeping Ironman, same handler) counts every death by rewriting `death_count` in all save files of the playthrough, even a cancelled one. Until 1.5.0 the mod let it and wrote the files back (-1) when a revival was free or a rescue failed. Now the mod takes that handler over at the late start: it is a local function, found as the upvalue `actor_on_before_death` of `gamemode_ironman.on_game_start`, unregistered with the public `UnregisterScriptCallback` (**verified**: `callback_unset` removes it the same way in vanilla, GAMMA 0.9.5 and `dev2`) and called by the mod only for a death that counts. The mod no longer writes save files itself.
  - Counted (as vanilla would): every real death the mod doesn't turn into a knockdown (last life, cause off, nobody, head destroyed, a later mod's handler that may still save the player), and a failed rescue (once, before the mod's own kill). A revival that costs a life (MCM on) is counted in the files at the knockdown, so loading a save while down doesn't dodge it (same result as before), and in memory at the wake-up. A free revival (MCM off) counts nothing. The choice is made at the knockdown (changing MCM while down no longer matters). Not counted (Expand): a death Seraphim revives (through Actor Damage Balancer, or a death another mod has already cancelled, which is how Seraphim arrives without ADB); until 1.5.0 vanilla counted these. A second death while down (emission wave, bleeding) is no longer counted in the files either.
  - Fallback: handler not found (another Ironman mod, `debug` library missing): one error line "gamemode_ironman's death handler not found", then the 1.5.0 way (the files corrected afterwards).
  - Debug lines: "ironman: death count taken over from gamemode_ironman", "this revival costs a life, counted in the save files", "real death counted in the save files", "revival cost a life (n / limit)", "revival was free, nothing counted".

- 1.5.0: HUD hiding without a list of other mods (B5, a modder's review, remark 3; Expand chose it 2026-12-03).
  - `HUD_WINDOWS` is gone: the windows of `actor_status` (status icons, shown while down with G_FLAT's Status Icons Always Shown), `ui_sidhud_mcm` (G.A.M.M.A. Minimalist HUD's radiation bar) and `factionID_hud_mcm` (Identification UI) are no longer hidden by name. **verified** (`F:\GAMMA\profiles\G.A.M.M.A\modlist.txt`): all three mods are enabled in base GAMMA, so they now stay on screen while down until those mods use the callbacks below. The vanilla HUD, Body Health System's statics (incl. the disguise meter) and the news window are still hidden (fixed).
  - New public script callbacks, registered at script load of `aaa_revival_system.script`: `revival_system_on_down` (once per knockdown, from the first `hide_extras`) and `revival_system_on_up` (from `show_extras`, and on the first update after a load while `on_down` was the last one sent). No arguments; sent through `pcall`, a failing handler logs one error line. `on_up` follows every `on_down` except a real death. Debug lines "HUD hidden: revival_system_on_down sent" / "HUD shown: revival_system_on_up sent". Documented in both readmes ("For modders").
  - A carry to another level sends `on_up` then `on_down` in the same first update, behind the black screen.
  - Autotest runner: new scenario `hud_events`. Run automatically 2026-12-03 (run 20261203-180211, profile `Claude Test`, save `claude_test`, live link = 1.5.0 code, Quark on modded exes 2026.11.21, 8 min): 9 of 9 PASS (`hud_events`: on_down while down with `is_active()` true and no arguments, on_up 58.0 s later at the wake-up, both debug lines; Minimalist HUD's window stayed shown while down, as intended now; `rescue`, `saveload`, `load_down`, `talk_load`, `wake_end`, `giveup_test`, `revived_event`, `giveup_press`), 0 Lua errors, 0 FATAL; only mod error line the expected "sequence interrupted by level change / exit" of `load_down`. `is_active()` is still true when on_up arrives (the wake-up is not over yet). Not tested: a carry to another level (on_up + on_down after the load), base GAMMA, that no on_up comes on a real death (`giveup_press` registers no handler), the look of the screen.

- 1.4.0: code only, no gameplay change: the core `aaa_revival_system.script` is split into modules (a modder's review, remark 4).
  - Six new files with the code moved unchanged: `revival_system_fx` (screen/sound effects), `revival_system_hud` (HUD hiding, debug menu, "Give up" key, messages, PDA mute), `revival_system_limbs` (Body Health System limbs), `revival_system_saves` (Ironman, save block, autosave hold), `revival_system_finish` (blinding, finishing), `revival_system_rescue` (rescue on the spot). The module tables `aft`, `GU` and `fin` (workarounds for the 200-locals limit) are gone; their functions are plain functions in those files.
  - The core keeps the knockdown sequence, the carry start, the wake-up, the callbacks, save/load and every public name (`is_active`, `revivals`, `late_start`, `test_head`, `on_wake_anim_end`, `pda_muted`, callback `revival_system_on_revived`). It hands each new knockdown state to the parts (`set_seq`) and binds them in its `on_game_start` (`bind(core)`); no part calls another at load time. Registration order of every callback is unchanged (`aaa_` hit handlers early, death handler from `zzz_revival_system.script` and again one update after the first update, Seraphim wrapper).
  - Core main chunk: 114 of 200 locals (was 167), peak upvalues 31. Checks: mod-check 0 errors (the same 7 warnings as 1.3.1); ALAO 22 GREEN / 107 YELLOW / 3 RED, the same as 1.3.1 (only the function names lost their `aft.` / `fin.` prefix), 187 DEBUG (log calls, 1.3.1: 182; the new files have their own log helper); a free-name check found no new global read or write.
  - Run automatically 2026-12-03 (run 20261203-173444, profile `Claude Test`, save `claude_test`, live link = 1.4.0 code, Quark on modded exes 2026.11.21, 15 min): 13 of 13 PASS (`rescue`, `saveload`, `load_down`, `talk_load`, `wake_end`, `limb_arm`, `limb_reset`, `pay_saveload`, `autosave_hold` (busy 101.6 s with no firing, fired 48.2 s after the dialog closed), `revive_artefact`, `revive_artefact_fire`, `revive_artefact_kill`, `revive_artefact_starve`), 0 Lua errors, 0 FATAL. The mod's own error lines are the same as in the 1.3.1 runs (20261203-155213, -150619), **verified**: "sequence interrupted by level change / exit" (expected in `load_down`) and "can't change the speed of the fall camera" (modded exes 2026.11.21 has no speed overload; normal speed is the fallback). Not run: base GAMMA profile `G.A.M.M.A`; sounds and visuals by eye/ear.

- 1.3.1: fix of 1.3.0 (never released): with Perk-Based Artefacts' Seraphim on the belt the mod knocked the player down although the artefact revives him itself.
  - Cause **verified** (autotest run 20261203-153314, runner diagnostics listed every `actor_on_before_death` handler): in GAMMA, PBA's death handler never runs. G.A.M.M.A. Actor Damage Balancer replaces `perk_based_artefacts.actor_on_before_death` with an empty function and runs the artefacts' death functions from its own `actor_on_before_hit` when a hit is lethal (`PBA_a_obd`, `grok_actor_damage_balancer.script`, same in GAMMA 0.9.5 and `dev2`). So the 1.3.0 "death already cancelled" check never sees Seraphim. The earlier theory (PBA registers its handler too late, run 20261203-150619) was wrong.
  - Fix: the mod wraps each function of `perk_based_artefacts.artefact_on_before_death_functions` once at the first update (only Seraphim's exists) and remembers when one leaves the death cancelled. A death within 12 s (fixed) after that is cancelled without a rescue (health set to 0.5 if lower, as Seraphim does), debug line "revive artefact is reviving you". Works with and without Actor Damage Balancer and in any handler order.
  - A death Seraphim doesn't handle (in GAMMA: any death that isn't a lethal hit through Actor Damage Balancer, e.g. bleeding, hunger, `actor:kill`) gets a normal rescue. 1.2.0's belt check stepped aside there and the player died.
  - The death handler is still registered again one update after the first update (`aft.reorder_death`), behind handlers other mods register in `actor_on_first_update`; debug line "death handler registered again".
  - Autotest runner: `revive_artefact` now makes a real lethal hit (health 0.02 + strike); new `revive_artefact_kill` (`actor:kill`, expects a normal rescue). Run 20261203-154012 (profile `Claude Test`, save `claude_test`, live link, Quark on modded exes 2026.11.21, 3 min): `revive_artefact_kill` PASS, `rescue` PASS; `revive_artefact` UNCLEAR = runner bug (Seraphim uses itself up, the runner then found no artefact on the belt), but its logs show the fix working: Seraphim's death function ran on the hit, the engine's death followed 10 ms later and the mod cancelled it ("revive artefact is reviving you (10 ms ago)"), no knockdown. **inference**: without this, GAMMA's ADB path ends in that engine death with nobody cancelling it. Runner fixed; the wrap now happens after `load_settings` so its debug line shows. Rerun 20261203-154436 (same setup, 2 min): `revive_artefact` PASS ("death function wrapped", Seraphim fired, the following engine death cancelled by the mod, no knockdown). Earlier the same day, 1.3.1 code: run 20261203-152421 `rescue`, `saveload`, `load_down` PASS. Run 20261203-155213 (12 min, after the build; zip = `src` byte for byte): 9 PASS (`revive_artefact`, `revive_artefact_kill`, `revive_artefact_starve` (real hunger death, Seraphim on the belt: rescue, cause hunger), `autosave_hold` (busy 101.9 s with no firing, fired 47.9 s after the dialog closed), `saveload`, `load_down`, `talk_load`, `pay_saveload`, `rescue`), `revive_artefact_fire` UNCLEAR = runner bug (its fire_wound hit had no `weapon_id`, which Actor Damage Balancer skips); 0 Lua errors. Rerun 20261203-160651: `revive_artefact_fire` PASS (lethal fire_wound hit with E1's weapon: Seraphim fired, no death followed). Base GAMMA (profile `G.A.M.M.A`, the **installed zip** `Revival_System_by_Expand_1.3.1`, Quark on modded exes 2026.11.21, `-Isolated`, Expand's save "claude test base gamma" copied as `claude_base_gamma`; the runner's `open_here` removed the 23 squads of Cordon and saved `claude_open` on open ground): runs 20261203-164218, -165656, -170222: 10 of 10 PASS (`revive_artefact`, `revive_artefact_fire`, `revive_artefact_kill`, `revive_artefact_starve`, `rescue`, `saveload`, `load_down`, `talk_load`, `autosave_hold` (busy 103.2 s, fired 46.6 s after), `pay_saveload`); the earlier UNCLEARs were runner setup (the character wore no suit, so no belt slots: the runner now puts on `stalker_outfit`; the hunger mode moved the artefact too late). 0 Revival System errors; Lua errors of other base GAMMA mods only (`a_faction_prices`, `mags_patches`, `zz_ui_inventory_better_stats_bars`, `zzz_mspizza_godis_zoomcalc`). `AnomalyDX11.exe` (modded exes 2026.11.27 on this PC) crashed at game start in Milspec PDA's DXML map-spot patch before the save loaded (not our mod). Not tested: sounds and visuals.

- 1.3.0: load order and autosave, from a modder's review (2026-12-03). Target engine: modded exes MT-TEST_2026.5.5 (GAMMA 0.9.5), which has no callback tiers.
  - New `zzz_revival_system.script` (late file name) calls `aaa_revival_system.late_start()`: the death decision (`actor_on_before_death`) and the wrappers of other scripts' functions (`true_first_person_death.setSound`, PDA sound mute) are registered after every other mod's. **verified** (installed mods, `F:\GAMMA\mods`): every other handler that cancels the death sorts before it (`perk_based_artefacts` Seraphim, `soulslike`, `roguelite_manager`, `xcvb_arena_fight`); Body Health System's `zzz_player_injuries` death handler (resets limbs, restores `snd_volume_eff`) now runs before ours too, which `aft.limbs_now` already handles (values of the last hit).
  - A death another mod has cancelled (`flags.ret_value == false`) is left alone, with the debug line "death already cancelled by another mod, not interfering". The belt check for Perk-Based Artefacts' revive artefacts (`wears_revive_artefact`, reason `artefact`) is removed: it only guessed what that handler would decide.
  - On engines with callback tiers (modded exes 2026.10.11+, GAMMA 0.9.6 `dev2`) the death handler goes in the POST tier (`RegisterScriptCallbackPost`, detected at runtime).
  - Early registration stays in `aaa_revival_system.script` only where order matters: `actor_on_before_hit` (before G.A.M.M.A. Actor Damage Balancer) and the rescuers' boost `npc_hit_pre` / `monster_on_before_hit` (before `grok_bo`).
  - Without `zzz_revival_system.script` (incomplete install) the first update registers the death handler itself and logs one error line.
  - Timed autosave: the wrapper of `game_autosave_new.autosave` is removed. While the player is down the 500 ms knockdown tick pushes vanilla's time event (`"actor", "autosave_new"`) 60 s ahead with `ResetTimeEvent`; while the savior's dialog is open our own event does it every 30 s (fixed). An overdue save happens at most 60 s after the end, as before.
  - Autotest runner: `revive_artefact` accepts the new debug line; new scenario `autosave_hold`. Run 20261203-150619 (profile `Claude Test`, save `claude_test`, live link, Quark on modded exes 2026.11.21, 14 min): 12 PASS (`autosave_hold`: busy 97.9 s with no firing, fired 52.0 s after the dialog closed; `rescue`, `talk_load`, `wake_end`, `limb_arm`, `limb_multi`, `limb_real`, `torso_zero`, `limb_reset`, `saveload`, `load_down`, `pay_saveload`), 1 FAIL `revive_artefact` = mod bug, fixed in 1.3.1.

- 1.2.0: the Sleep Place Editor (separate addon "Revival System - Sleep Place Editor" 1.0.0) is merged into the mod (Expand, 2026-12-03).
  - MCM tab "Sleep places" (`revival_system/places`) with its own row of tabs (MCM tree level 3): "Add and share" and one tab per map with sleep places. Switching maps is MCM's own tab click (a map dropdown was rejected: rebuilding the page from the dropdown's own selection is the crash pattern of the addon's 0.1.1). No player setting is added: the editor's inputs have a `curr` functor and no `functor`, so nothing is written to `axr_options`; the existing option paths are unchanged.
  - `revival_system_editor.script` = the addon's 1.0.0 code (tested 0.1.4 crash fixes kept: page rebuilt only from our message box OK, map tabs never vanish while the scripts live), with the tab row it refreshes moved from tree level 2 to `ui.tree[3]["revival_system/places"]`. Strings renamed `*_revival_system_editor_*` -> `*_revival_system_places_*` (in `tools/strings.py`, MCM xml), so they never clash with the old addon's file.
  - "Go to" over a level change is saved as `m_data.revival_system_places_go`; the old addon's key `revival_system_editor_go` is read when the addon is gone.
  - Old addon still installed: one log line `[RevivalSystem editor] ! the old addon ... is still installed` and a note on the "Add and share" tab. `revival_system_places.API` stays 1, so the old addon keeps working until it is removed.
  - Run automatically 2026-12-03 (profile `Claude Test`, save `claude_test`, live link, Quark on Modded Exes 2026.11.21; suite `places`, the list redirected to a test folder): 10 of 10 scenarios PASS (runs 20261203-125619, -134655), 0 Lua errors. Not automated: the real MCM window (tab clicks, page rebuild after OK, main menu after leaving a game).

- 1.1.0: the rescue backpack (the stash left where the player fell) becomes part of the game (Expand's design and values, 2026-12-02/03; MCM tab Stash).
  - Decay (`revival_system_stash.script`, `configs/misc/revival_system_stash.ltx`): items with a condition lose MCM `decay_rate` 2 % per game day after `decay_grace` 12 game h, never below `decay_floor` 15 %; factors per item group, level type (wet / normal / underground), ground under the box (one ray down, material groups), cover (about 100 rays once per stash, under the black screen) and the strongest online anomaly near it (by its `hit_type`; radiation decays devices only). Emissions / psi storms: -3 % each, devices -25 % charge more; none underground. Applied from the game time passed when the stash is opened.
  - Theft (`revival_system_theft.script`): once per game hour while the box is offline, MCM `theft_chance` 10 % per game day after `theft_grace` 0 h. Thief = an offline living stalker of a squad on a smart of that level within 200 m (no story NPCs, companions, zombied, monolith). The box is hidden and moves with him. No beacon: no trace, one line at the empty spot. He dies: the box lies at his body.
  - Stash beacon (`revival_system_beacon.script`, item `revival_system_beacon`): device, charge = condition, battery recharge as vanilla; drains while carried (MCM `beacon_carry_hours` 168, messages at 50 % / 20 %); waits in the stash; stolen = sends, map spot on the thief, MCM `beacon_hours` 48 per full charge. Sold by technicians and general traders (MCM `beacon_trade_chance` 35 % per restock, at most 1), crafted with basic tools (walkie, dead battery, 2 transistors, 2 copper). Own icon; FOMOD option `02 HD Icons Framework` for HD Inventory Icons Framework.
  - Buy-back (`revival_system_buyback.script`, dialog `revival_system_buyback`): a friendly / neutral thief near the player offers the backpack (MCM `buy_nobeacon` on = also without a sending beacon). Price = value at the theft (`item:cost()`, worn items x condition, decay estimated) x MCM `buy_greed` 50 % x 0.75-1.25 goodwill factor. Bargain and threat once each, fixed chances from goodwill with his faction (own faction = top) and rank: bargain 15 % + 45 % g + 5 % per rank step, threat 15 % + 45 % (1 - g) + 5 % per rank step, 5-90 %. Success: -25 % / -50 % (MCM); failure: +10 % / +25 %; a threat costs goodwill (MCM `buy_threat_gw`), a failed one turns a neutral hostile with MCM `buy_threat_hostile` 50 %.
  - The savior as thief: a refused payment or a debt run out leaves a grudge; he steals the stash with MCM `theft_savior` 50 % per game day (any level, any distance) and asks the unpaid sum + MCM `buy_savior_extra` 25 %; never turns hostile.
  - A stash made before 1.1.0 has no recorded value: at the theft it is counted from its items at full cost (`alife():get_children`), so the thief never asks 0 (found by the autotest, run 20261203-063359).
  - A failed threat now really makes the thief an enemy: `force_set_goodwill(-5000)` as vanilla dialogs; `set_relation(enemy)` left him neutral with a friendly faction (personal goodwill -1000 + faction goodwill; found by the autotest, run 20261203-091841).
  - Sound fix: after a knockdown by an explosion the world sound stayed at 10 %: the engine's deafening effect (`SndShockEffector`) had already dimmed it when the knockdown saved the volume. The volume from before the hit is kept, and a deafening started while down is undone after it ends.
  - Event for other mods: script callback `revival_system_on_revived` (kind base / safe / spot, cause, savior, savior_name, level, place, count) once per revival that ends with the player up; `aaa_revival_system.revivals()` returns the saved totals { total, base, safe, spot } (used by SoC style PDA statistic window).
  - Tests run automatically 2026-12-03 (profile `Claude Test` = Expand's build, save `claude_test` at Truck Cemetery, live link, Quark Engine on modded exes 2026.11.21; thief squads spawned by the runner, the level has none): all 6 theft, 8 buy-back, 3 savior scenarios PASS (last runs 20261203-085334, -091841, -092805, -093231), `sound_shock` volume verified (run 20261203-093846), `revived_event` / `revived_test` / `revived_giveup` PASS (runs 20261203-093846, -095031), the beacon scenarios (drain, messages, recharge, workshop, trader, icon) and the 14 decay scenarios PASS after their reruns (2026-12-02), HD icon option with and without the framework PASS (config read back). Not tested: base GAMMA profile `G.A.M.M.A`; a thief's money after the payment reads lower in `Claude Test` (cause unknown, outside the mod).

- 1.0.3:
  - The 1.0.2 fix checked only `actor:is_talking()`. In the crash log the talk window is unregistered (player no longer talking) before the savior's `net_destroy` crashes, so the savior can still be talking while the player is not: 1.0.2 then did nothing. Now each side is checked and stopped on its own; the debug line names both states. Test of 1.0.2 (run 20261202-101643, profile `G.A.M.M.A`, save `claude_wormhole_test`, Quark Engine v1.5.2): quit with the dialog open had no error (1.0.1 run 20261202-100045: `z_npc_footsteps.script:160` at the quit), but the 1.0.2 debug line was missing; `talk_load` / `wake_end` failed in setup (enemy spawn 25 m away, the Bar sleep room is too narrow), `bar_wake` PASS. Test runner: `talk_load` spawns one friend only; the runner logs the savior's talking state at a load. Run automatically 2026-12-02 10:21 (run 20261202-102108, profile `G.A.M.M.A` with Wormhole, save `claude_wormhole_test` (-Isolated), live link = 1.0.3 code, Quark Engine v1.5.2 on modded exes 2026.11.21): 2 PASS, 0 FAIL, 0 UNCLEAR, no FATAL, no Revival / Wormhole Lua error. `talk_load`: load with the dialog open came up; debug line "player talking false, savior 2802 talking true, ended" = the case 1.0.2 missed, now handled. `bar_wake`: quit with the dialog open, clean. Not tested: GAMMA's default exes.
- 1.0.2:
  - Crash fix (found by the autotest on 2026-12-02 while checking a report about "[Vasgen's Cozy Spots] Bar (Rostok) Expansion"): loading a save or quitting while the savior's dialog after the wake-up is open was fatal. The level destroys the actor first; the savior's motivator `net_destroy` (vanilla `xr_motivator.script`, in GAMMA the copy in Oleh's Extended MovementSFX `z_npc_footsteps.script`) then calls `db.actor:stop_talk()` for an NPC still talking: `attempt to index field 'actor' (a nil value)`. Our dialog can't be broken off (`allow_break_talk_dialog(false)`), so a player stuck in it could only load or quit. Now `revival_system_dialog`'s `actor_on_net_destroy` (sent before `db.del_actor`) ends the talk on both sides first (`stop_talk()` only clears the talking flags, engine `CInventoryOwner::StopTalk`). Debug line "payment: dialog ended by level change / load / exit". Test runner: scenario `talk_load` (loads with the dialog open; the runner no longer closes dialogs before a load). Not yet run in game.
- 1.0.1:
  - Crash fix (reported on the ZoneBench engine, applies to every engine): the end of the wake-up camera animation no longer runs `finish()` inside the engine's camera-effector loop. The engine calls our callback from `CAnimatorCamEffectorScriptCB::Valid()` while `CCameraManager::UpdateCamEffectors()` walks its effector list; `finish()` -> `cleanup()` removed effectors (the wake one itself, fall, breath) = use after free. Now `finish()` runs on the next update (time event `revival_system_wake_end`). Patch idea from a user.
  - "Give up" (Expand): while lying knocked down, hold an MCM key (Main tab, default G, 2 s, 0 = one press; unbind = off) to die at once. New outcome `gave_up` (a failed rescue: Ironman like any failed rescue), death screen "You gave up." Only in the knockdown stage (not from the blackout on); a debug test wakes up with the failed-test message instead. Works with input disabled through `on_before_key_press` / `_hold` / `_release` (sent by level_input), registered only while down; the death runs on the next update, not in the input callback. Hint "Hold G to give up" (Expand; MCM "Show the give-up hint", on): one line at the bottom, its own HUD dialog (`RevivalSystemHint`, node `hint` in `revival_system_black.xml`), shown 2 s after the fall, gone at the blackout; key name from `dik_to_keyname` (modded exes), else it names the MCM key. Run automatically 2026-12-02 02:40 (run 20261202-023952, profile `Claude Test`, save `claude_test`, live link = 1.0.1 code, Modded Exes 2026.11.21): 7 PASS, 0 FAIL, 0 UNCLEAR, 0 Lua errors. `wake_end` (rescue ends through the camera callback, no fallback), `giveup_hold` (hint "G", still down 1 s into the hold, give-up 2.06 s after the press, reason gave_up), `giveup_press`, `giveup_short` (let go after 1 s: nothing, then "alone"), `giveup_off` (unbound: no hint, key does nothing), `giveup_nohint`, `giveup_test` (test knockdown wakes up). Screenshot: hint at the bottom centre at 1920x1080. Not tested: the ZoneBench engine itself, 4:3, a press during the blackout.
- 1.0.0: First public release (GitHub, Expand). No change in the game: the "TEST BUILD" line is gone from the readmes, "What 0.9.16 does" is now "What it does", history line added. Debug log checkbox already off by default.
- 0.9.16: Requirement in the readmes is now "Anomaly 1.5.3 + modded exes (G.A.M.M.A. works too)" (Expand): checked by reading the code, not in game. Every GAMMA-only part is optional and checked at runtime (MCM, Body Health System, Mags Redux, Faction ID HUD, modded-exe-only engine functions); the stock 1.5.3 exes are not supported (DLTX for the dialog file, DXML and `CScriptXmlInit:NodeExist` for the messages). Medicine list (`miscevival_system_meds.ltx`, Expand): `survival_kit` added to stalker, mutant, explosion, anomaly, fall, other, radiation and bleeding; `morphine` to stalker, mutant, explosion, fall, other and bleeding; `drug_coagulant` to bleeding. All of them exist in vanilla 1.5.3 and GAMMA; one list for both, missing sections are skipped (`ini_sys:section_exist`), so no FOMOD choice is needed. Not run in game.
- 0.9.15: Camera turns to the savior's face during his talk after the wake-up (Expand), for players without Dynamic Dialog UI (Demonized, base GAMMA), which does it itself: then nothing happens (its `dialog_fov.settings` enabled and `track_npc`). `actor_look_at_point` on the head bone, re-aimed on the dialog's 0.25 s tick, the engine turns smoothly (`CCameraFirstEye::UpdateLookat`); stopped when the talk ends. No per-frame script. New MCM check "Look at the rescuer" (`talk_look`, Payment tab, on). Test runner: new scenario `pay_look`. Not run in game.
- 0.9.14: The savior's dialog always opens (Expand). MCM "Dialog and payment" renamed "Ask for payment" (same id `pay_dialog`, saved values kept): off, or "Cancel all debts" on, = he tells the story and the player thanks him (`d.nopay` -> `d.free`), nothing asked, no debt. Before, both closed the dialog entirely. Test runner: `pay_off` expects that free talk, new scenario `pay_nopay`. Not run in game.
- 0.9.13: Dark Valley wagon (`val_vagon_sleep_id`) off by default (Expand): in the big test of 0.9.10 the savior stood 3 m away at 65 deg and the wake-up turn did not show (cause unknown, left as is). Test runner: `road_die` at 0 % without medicine bonus (was 1 % + 15 % = 14 % to survive, FAIL 1 run in 7). Not run in game.
- 0.9.12: Payment presets also fill "Debt surcharge" (`pay_interest`): Mild 25 %, Normal 50 %, Harsh 100 % (Expand); preset hint updated. Not run in game.
- 0.9.11: Quick revival dialog and debt surcharge (Expand).
  - Quick revival: the savior stays where he knelt (in front of the player, help mode "stay", as before) and now opens the dialog too:
    the story (the cause, whom they killed, "we got you back on your feet right here" with the medicine used) and the thanks answer.
    Free, no payment, no debt (`d.quick` -> `d.free`). Not when he is a story NPC (no "stay", as before).
  - Debt surcharge: debt = price x (1 + MCM `pay_interest` (50 %) x (G_max - g) / (G_max - G_min)), rounded to 100 RU. g = his faction's
    goodwill to the player, G_max = the highest community goodwill (`[action_points] community_goodwill_limits`, 3000 in GAMMA),
    G_min = the goodwill at which his attitude (`general_goodwill`: faction goodwill + faction relation + personal + rank / reputation)
    would be one point above hostile (-1000) with everything else unchanged. Also for a debt taken by not answering and for a second
    rescue by the same savior. The price line names the debt sum and the surcharge (or that a debt costs the same); the debt answer
    shows its sum; the deadline line repeats it. New MCM slider "Debt surcharge" (Payment tab, 0-100 %, default 50; presets unchanged).
  - Test runner: debt checks use the debt sum; new scenario `pay_quick`. Not run in game.

- 0.9.10: Expand's decisions after the big test of 0.9.9 (2026-11-26: 104 of 108 PASS, no Lua errors).
  - Waiting penalty: the cause's survival chance x (1 - MCM `wait_loss` (30 %) x time to the savior's arrival / time on the ground), then the
    medicine bonus. Taken once per knockdown, for the roll on the way and the single roll. The red bar starts at that chance; a survivor loses at
    least 20 % + 60 % x (1 - chance) of the start value. Odds unchanged (lupa: 0.9 -> 10 % dead, 0.6 -> 40 %, 0.3 -> 70 %).
  - Wake-up: the player is turned toward the savior under the black screen when he stands more than 40 deg to the side (`face_savior`).
  - Places: Dark Valley wagon point onto the AI ground (133.0, 0.26, -194.6, heading 1.0472; was 1.67 m from ground, savior at 72 deg);
    Radar shelter moved onto the ground (303.1, -39.47, -19.6, heading 1.5708) and off by default.
  - Limbs: BHS sends 8 % of arm hits and 25 % of leg hits elsewhere at random (verified, `actor_on_hit_callback`). MCM `limb_bone` (on): the bone really hit
    decides the hurt limb of a knockdown, the limb BHS damaged instead gets the points back. Optional FOMOD part "Full limb fix"
    (`revival_system_limb_fix.script`): every hit on a known bone hurts that limb in the whole game (BHS's local set with the debug library; off by
    itself with DOGMA's limb fix). First FOMOD installer (Expand's OK); main files stay in `src/gamedata`.
  - Test runner: savior must be in view (2.5 m, 40 deg) in every carry verdict, game log kept per launch, `down_state` / `limb_soft` fixed;
    Brain Scorcher maps left out of the big test for now (Expand). Not run in game.
- 0.9.9: MCM `road_max` default 60 -> 120 s (Expand). Not run in game.
- 0.9.8: MCM `road_rate` default 30 -> 60 s per game hour, slider up to 120; red bar named "Condition" (Expand). Not run in game.
- 0.9.7: Carry map bars and fades (Expand).
  - The red bar always falls and is empty exactly at the death on the way (it showed the chance itself before: full at 100 %, and the hidden
    number decided where the death came). Odds unchanged. Speed: 1 / where the death would be; a survivor loses at least 20 % + 60 % x (1 - chance).
  - Icons, names and percentages for both bars. The map fades to black in 1 s on arrival and for a death on the way.
  - Debug log: no "survived" after a lost ambush. Not run in game.
- 0.9.6: The survival roll on the way (Expand, variant B).
  - The chance to be alive falls as F ^ part of the way, dead when it drops below one number drawn at the start (= the odds of the old single roll at F).
    Condition bar, journal lines, slowing heartbeat. MCM `road_roll` (off = single roll before the map); without the map the single roll stays.
  - A won fight adds MCM `road_delay` (10) game minutes: to the skipped time, the price and, over the rest of the way, the survival chance.
  - Automatic tests 2026-11-26 (0.9.6): `road_map`, `road_win` (10 min added), `road_lost`, `road_die` (chance 14 %, dead at 42 % of the way) PASS,
    0 Lua errors; scrolling camera and condition bar seen on screenshots. Not shown: the lower chance after a won fight (it was 100 %).
  - Known: after a lost ambush the debug log still says "survival roll: on the way ... survived" (log only).
- 0.9.5: Carry map: the camera follows the pawn, fixed zoom (Expand); it stops at the edges of the map. Run in game with 0.9.6.
  - Automatic tests 2026-11-26 (0.9.4): `road_map`, `road_sneak`, `road_win` PASS; `road_lost`: the lost ambush worked (log), the death was not reached
    because the scenario used the test key (a test never kills), scenario fixed. 0 Lua errors.
- 0.9.4: Carry map: no black strip at the left / right edge of the Zone (seen in the test run, Truck Cemetery).
  - Automatic tests 2026-11-26 (0.9.3): `places`, `carry_here`, `road_map`, `road_level`, `lab_carry` PASS, 0 Lua errors.
- 0.9.3: MCM `road_rate` default 20 -> 30 s per game hour (Expand).
- 0.9.2: The way on foot (Expand).
  - New `revival_system_grid.script` (generated by `tools/build_revival_paths.py` from the vanilla level.ai files: 8 m cells, 24 surface levels) and
    `revival_system_paths.script` (A*). The Long Road Ahead's road points inside the maps are snapped to the ground and joined on it; the pawn
    still goes straight between two maps. Maps without a grid: straight lines.
  - Distance = way on foot (was straight) for the choice of the base, the game time, the survival chance and the price; computed only for the places that can still be the
    nearest (`best_place`). The transitions used are still chosen by straight lines. Not run in game.
- 0.9.1: Carry map (Expand): The Long Road Ahead's roads (their table, onto / off them anywhere, off road x 1.6), sounds (steps, alarm, shots, mutants,
  MCM `road_volume`), time shown = game time of the carry x `road_rate` (20 s per hour, 4 s to `road_max` 60 s; replaces `road_time`), out of a lab the map
  starts at the lab's exit (ambushes too), author named in the MCM section. 0.9.0's "many road points lie outside the levels" was wrong: 9 of about 160;
  more are off the walkable ground (4 levels checked against level.ai: 14 of 78), accepted. Not run in game.
- 0.9.0: The carry is a journey on the Zone map with calculated ambushes, adapted from The Long Road Ahead by Damage_Zedd (Expand; the author allowed it, MIT).
  - New `revival_system_road.script`, `revival_system_road.xml`, `revival_system_road.dds` (pawn and bootprints of TLRA), license text in the zip.
    TLRA itself is not needed; fast travel is not touched. New stage "road" between the survival roll and `travel()`.
  - Way = the transitions route already used for the distance (`way_to`, carry script); TLRA's road points are not used (many lie outside the levels).
  - Ambush: SIMBOARD squads read once per carry; hostile to the savior's faction (companion: also to the player), within 75 m of the way,
    not within 100 m of its ends, no story squads. Unseen chance 40 % + rank, night, weather, at most 85 %. At most 2 fights. Same numbers as the calculated fight.
  - Every rescuer dead = new outcome / death reason "road". Kills on the way count for the bill. Levels not on the global map: black screen only.
  - MCM tab Rescue: `road`, `road_time`, `road_ambush`, `road_range`, `road_fights`, `road_sneak`, `road_sneak_max`. Not run in game.
- 0.8.5: Wake-up story (Expand): the shot / knife / grenade / beaten / stalker lines with the killer's name are gone, the general line of the
  cause is used. Mutant line: "A %s tore you up, there wasn't much left to save." Russian: name first with a capital letter, own line for
  feminine names (`mutant_f`: "подрала"). Not run in game.
- 0.8.4: Health loss stored while down no longer hits at the end of the wake-up.
  - The engine stores health losses in runtime god mode and applies them when input comes back (second knockdown 0.01 s after "done" with
    heavy bleeding). `aft.drop_stored_loss` (finish): `change_health(100)` before the god mode ends, then the wake-up health is set again.
  - `aft.limb_same` 30 -> 50 ms (Actor Damage Balancer drops hits for 33 ms).
  - Automatic tests 2026-11-25 (23:47-23:52): `limb_arm` and `limb_multi` (bleeding 7.9 / 10, the failing case), `limb_real`, `rescue`, `pay_level` PASS.
- 0.8.3: Distance out of labs, MCM "Cancel all debts", exact record of the hurt limb (Expand).
  - Out of a lab (txr_routes' underground levels) only the way from its exit on the map outside to the place counts, plus 50 m (`LAB_WAY`).
    Several exits: the one nearest to the place. Before: global map points (1288 m from Agroprom Underground to the army base).
  - MCM Payment "Cancel all debts" (`pay_cancel`, off): the task check closes every debt as failed without goodwill loss; no payment while it is on.
  - Limbs: wrapper around BHS's `recieved_damage` instead of the 100 ms snapshot; if BHS reset the limbs before our death handler, the
    values of the last hit are used (only for a fresh hit).
  - Automatic tests of 0.8.2 (20:46-20:58): `no_route` worked, `lab_carry` Agroprom Underground PASS x2, X-18 UNCLEAR. 0.8.3 (21:51-22:26): debts, labs, lines, limbs worked; found: health loss stored while down kills at the end of the wake-up (heavy bleeding; fixed in 0.8.4).
- 0.8.2: Limbs after waking (Expand): no temporary health, rounded up, slider for the limbs the knockdown did not hurt.
  - "Health of other limbs" (`limb_other`, 5-100 %, default 100): share of the health at the knockdown, without BHS's temporary health.
    A limb at 0 stays at 0; head and torso keep at least 1 point. Temporary health is removed from every limb.
  - Rounding up: 50 % = 3 of 5, 6 of 11.
  - Not run in game.
- 0.8.1: Health after waking in MCM, limbs the knockdown did not hurt keep their health, MCM tab "Screen" (Expand).
  - "Health after waking" (`wake_health`, 5-100 %, default 20), "Health of hurt limbs" (`limb_health`, 5-100 %, default 50; at least 1 point).
  - Hurt limb = lost health in the last burst (100 ms) of hits before the knockdown, or head / torso at 0. All others (and their timed
    healing) are put back as they were at the knockdown; before, every limb was set to half. No fresh hit (hunger, bleeding): all kept.
    Kept through a carry to another level. Debug log: "limbs after waking: ...".
  - "Screen and messages" (8 options) moved from `rescue/` to `screen/`: saved values of these go back to their defaults once.
  - Not run in game.
- 0.8.0: Three fixed values are MCM sliders now (Expand), two hints corrected.
  - "Base preference" (`base_more`, 0-100 %, default 30), "Kneeling distance" (`kneel_dist`, 1.0-1.8 m, default 1.12), "Waiting distance
    after waking" (`wake_dist`, 1.2-2.5 m, default 1.8); Rescue tab. Read through `set_options` in the carry and help scripts, applied live.
    The search for a spot follows the sliders; at the defaults everything is as in 0.7.3.
  - Hints: "Carry to a sleep place" (way through the transitions, bases preferred), "Always go down" (search radius, 150 m with "Only if seen or heard").
  - Not run in game.
- 0.7.3: A base less than 30 % farther than the nearest safe spot wins (was 15 %, Expand; `BASE_MORE` 1.3).
  - Not run in game (Expand's request); the `places` scenario expects the new limit.
- 0.7.2: The really nearest sleep place (Expand): the way to another level is measured through the level transitions; bases preferred at similar distance.
  - Before: straight line between game graph points, the player's level always first, any base before any safe spot. Now: straight line on the
    player's level; to other levels the shortest way through the transition zones (`txr_routes.routes`, read once per rescue, no A-Life scan),
    legs on a level = straight lines. All usable places in one list, nearest first; no route known = after all others, straight line as before.
  - A base less than 15 % farther than the nearest safe spot wins (`BASE_MORE`, `best_place`). Base = somebody lives there right now (as before).
  - Levels behind the Brain Scorcher are no way through while it is on. Carry time, survival chance and price use the new distance.
  - Debug log: "carry: nearest of ..." with the 8 nearest places.
  - Expand's case (Truck Cemetery): Bar 440 m, Freedom 449 m, Wild Territory wagon 846 m; 0.7.1 took the wagon ("890 m") because Expand's own
    `places.ltx` has the Bar `off` and the straight line was wrong. **verified**
  - Automatic tests (profile `Claude Test`, `-Isolated`): 19:51 places (15 % rule on made-up places), pay_level, carry_here PASS; 20:00 places on a copy
    of a normal save in the Bar: Bar / Freedom are bases, killer places skipped. In `claude_test` all bases are empty (safe spots).
    Not tested: a carry from a lab, a place without a route, a rescue on a normal save.
- 0.7.1: The savior names what really knocked you down; he stands 1.8 m away and kneels 0.05 m closer (Expand).
  - Dialog: the reason is taken at the knockdown (`aft.why`, kept through a carry to another level): stalker by kind of hit and name
    (shot, knife, grenade, beaten), mutant by kind (20 own names), anomaly by kind of hit (fire, electric, acid, gravity, psy), thirst apart
    from hunger. Anything else: the general line of the cause as before. The test key has no cause, so it still says "No idea".
  - Wake-up: he stands exactly 1.8 m away (before: the middle of an AI node, 2.0 to 2.2 m). Not for a quick revival (he stays where he knelt).
    Without free ground in front (map edge) he stands at the side as before.
  - Kneeling: `SPOT` 1.12 (was 1.2): measured 1.19 m to the camera instead of 1.24. 1.15 only gave 1.21.
  - Automatic tests (profile `Claude Test`, `-Isolated`, no Lua errors): final files 19:37: why_shot, why_mutant, why_burn (text checked), pay_companion,
    pay_level PASS, savior 1.80 m away when the dialog opens; before the bump, same code: rescue x3, carry_here, pay_now PASS. carry_here_far: 5 PASS,
    4 FAIL (savior 1.8 m away but 65-110 deg to the side). **verified** in one of them: map edge, no free node in front; the others not looked at (**inference** same).
    Also seen: UNCLEAR (the test found no far place, or the roll was lost). Not tested: the other reasons (knife, grenade, beaten, electric, acid, gravity,
    psy, thirst, other mutants), Russian texts in game.
- 0.7.0: Step 6 (dialog, price, debt): after the wake-up the savior talks to you, tells what happened and asks for money (Expand's values).
  - New `revival_system_dialog.script`, `configs\gameplay\dialogs_revival_system.xml` (registered with `configs\mod_system_revival_system.ltx`,
    DLTX) and `configs\misc\task\tm_revival_system.ltx`. The savior is held in front of you until the talk is over; saving is blocked until then.
  - Price: friend 3 000, neutral 6 000 RU; +500 to 3 000 per enemy killed (rank / mutant class); +1 000 per 10 min carried; x0.75 to 1.25 by
    goodwill with his faction; at most 30 000 (all x MCM "Price"). Companions: a short talk, free. Quick revival: free, no talk.
  - Pay / owe it / refuse (goodwill -200). Debt: PDA task with a marker on him, 3 days; he greets you with it. Unpaid or task cancelled: goodwill -400;
    he dies: nothing owed. At most 5 debts; a second rescue by the same savior grows his debt and starts its time anew.
  - Talk not opened within 15 s, or broken off three times: the sum becomes a debt. The savior could not be placed: nothing owed, no talk.
  - MCM tab "Payment": on/off, preset (mild x0.5, 7 days / normal / harsh x2, 1 day), price, goodwill loss, debt time.
  - Automatic tests (MO2 profile `Claude Test`, no Lua errors; new scenarios `pay_*`): 02:50 pay_refuse, pay_companion, pay_silent PASS (pay_now: a free quick
    revival; pay_late, pay_expired, pay_dead, pay_cancel, pay_saveload: an error in the test itself); 02:58 12 PASS of 12: pay_now 2 700, pay_neutral 4 500,
    pay_carry 6 000 RU (MCM price 200 %), pay_late, pay_expired, pay_dead, pay_cancel, pay_saveload, quick, rescue, rivals, saveload.
    03:10 8 PASS of 8: pay_twice (second rescue by the same savior, a knockdown before the talk), pay_refuse, pay_companion, pay_silent,
    pay_late, pay_dead, carry_here, takeover.
    18:46-18:57 (same zip, own save folder `-Isolated`): pay_level (carried to Rostok, talk and payment there), click x3 (pay, owe, refuse chosen with
    the number keys, Russian texts), click_later (owed, paid in a second talk, normal topics follow), click_companion, mcm_page (Payment tab in Russian;
    preset, Reset, Apply, Default) all PASS. Not tested: answers with the mouse.

- 0.6.60: Step 5 (wake-up at base): the savior waits about 2 m in front of you, in view, looking at you (Expand). No sleeping bag (Expand).
  - Under the black screen he is moved into view unless he is already 1.6-2.8 m away, within 40 deg of where you look and 1 m in
    height (`in_front`); next best side if the front is blocked; no free node: he stays if he is within 4 m, as before. Before:
    anywhere within 4 m, also behind you, or 1.4 m away where he knelt. Carried or not; not for a quick revival (no black screen).
  - Debug log: "wake-up: savior N 2.0 m away, 4 deg from your view, ... held true".
  - Automatic tests (MO2 profile `Claude Test`, no Lua errors, new scenarios `carry_here` / `carry_here_far`, a made-up sleep place
    on the same level): 02:20 10 PASS, 2 UNCLEAR (test setup); 02:30 3 PASS (carried 239 and 252 m), 2 UNCLEAR (no far place found; unlucky roll).
    2.0-2.2 m in front, 4-10 deg, in all 12 passed wake-ups with a black screen. Not tested: a carry to another level.

- 0.6.59: A savior who is still coming closer finishes his run past the time limit, kneels exactly 1.2 m from the camera (Expand), AlifeTactics maneuvers no longer fight with his run.
  - Past the limit (10 s + distance / 3 m/s, at most 60 s) the run goes on while he got 1 m closer within the last 5 s, at most
    30 s more; fighting does not count as progress. Stuck for 8 s, wounds, enemies, takeover: as before.
  - Found: run 2026-11-25 00:59, `rivals`: 66 m with a detour, given up 5 m away after 32 s.
  - Kneeling spot 1.2 m from the camera, its height above his ground included (`find_spot`, `SPOT`), as an exact position inside the
    AI node (`set_desired_position`, cleared on every other target). Before: always the middle of a 0.7 m node (1.2 or 1.8 m). He
    kneels within 0.04 m of it, 0.3 m when his path is over, else after 2.5 s. No free node there: the player's node as before.
  - AlifeTactics (optional, public functions, nil-guarded): an open combat maneuver of the savior or finisher is ended when his run
    starts and on every tick of the savior's run, only while he has no enemy or a wounded one (`end_maneuver`). Its timer sets
    "raid" every 0.2 s under any other action, against our "run" (`rivals` 2026-11-25 01:10:00-01:10:08, Expand saw the weapon go in
    and out). Cause verified in AlifeTactics' code; that this event was it is an inference. Never triggered since the fix.
  - Debug log: kneel line with camera distance to 0.01 m and how far he was from his spot.
  - Automatic tests (MO2 profile `Claude Test`, no Lua errors): 01:06 8/8; 01:14 10/10; 01:24 10/13 and 01:51 12/14 (all 5 FAIL =
    every rescuer wounded, the designed loss); 01:40 11/11. Camera distance in the last run: 1.23-1.25 m in 11 of 11 rescues.

- 0.6.58 (0.6.57 was built with an incomplete Russian readme, not delivered): Black screen for every death, savior kneels closer, wounded last rescuer = rescue lost, danger ignored while kneeling (Expand).
  - Every death without a rescue gets the mod's full black screen, whatever the MCM settings ("Enable rescues" off included):
    0.2 s fade, black layer, silence, reason line (`aft.black_death`, shared with the destroyed head). Only once the player
    is really dead (checked up to 1 s), so another mod that cancels the death is not disturbed. Volumes and HUD come back as
    after a failed rescue. The MCM hint of "Enable rescues" says so.
  - With rescues off or the revive artefact on the belt the reason names the real cause ("You were killed by a stalker.", emission,
    hunger ...); "You died." only for an unknown cause. Before: always "You died.".
  - The savior goes on from 2.5 m to a node 1.4 m in front of the player and looks at the camera (`find_spot`,
    `close_enough` in the help script); he has "arrived" (kneel time, line) when he kneels, 3 s after 2.5 m at the latest.
    Nothing free in front: the player's node as before, kneeling within 1.1 m of the camera or after 2.5 s.
  - Every rescuer left lies wounded for 2 s after the fight, nobody else can come: the rescue is lost, reason "Your rescuers were too
    badly wounded to help." (`aft.rescuers_wounded`).
  - A savior who arrived ignores danger until the blackout / quick revival (grenades, enemies, wounds still win).
  - Saviors stuck in "run" at 2.5-3.0 m: he kneels when the core says he is here (`revival_system_help.arrived`).
  - Debug log: the kneel line also has camera distance, enemy, danger type, action, wounded; "not placed" names wounded or fighting.
  - Runs 2026-11-25 (`Claude Test`, save `claude_test`, no Lua errors, MCM file and SoC PDA counter unchanged):
    - 00:22: `phantom_fight` (2 phantoms, ignored), `phantom_hit` (not the cause), `starve` (real hunger death = hunger),
      `takeover`, `wounded_last` PASS; then the known crash at a load after a real death (the runner's load, see `reference\notes.md`).
    - 00:28, runner fixed: 8 of 8 PASS, 6 real deaths and loads in one launch.
    - 00:33, regression before the black screen / kneeling changes: all 11 fight scenarios + `rivals_calc` x5: 15 PASS, `third` UNCLEAR;
      all 12 saviors who arrived knelt (1.9-2.2 m), two of them with a danger present.
    - 00:47, black screen + kneeling: 17 scenarios, 16 PASS; `rivals` FAIL = test setup (a spawned NPC never came online, before the
      knockdown). 8 kinds of death on the black layer; 9 of 9 saviors knelt 1.1-1.3 m away (before 1.9-2.4 m).
    - 00:59, 0.6.58: `disabled`, `disabled_cause` (stalker), `disabled_event` (emission), `cause_off`, `death_menu`, `revive_artefact`,
      `hello` PASS; `rivals` FAIL: the savior had 66 m to run (with a detour), was 5 m away and still coming when the 32 s run
      limit ended (the limit is older than this version, not the kneeling spot: he was not near it yet). Open, not changed.
  - Not tested: a blocked spot in front (wall), slopes, "Show why you died" off, the main menu's sound after such a death,
    kneeling by eye.
  - Test: die with "Enable rescues" off and of a switched-off cause: black, silent, reason; load from the main menu: picture, sound and
    HUD normal. Normal rescue: he kneels close in front of you; also next to a wall and on a slope.

- 0.6.56: Phantoms of low psy health are ignored ("56- Phantoms at low psy health - xcvb", also spawned by Psy Stress
  Remake; both optional). Run 2026-11-24 (`Claude Test`, save `claude_test`): psy `revival_phantoms` PASS (21:43, phantoms
  ignored 1 and 2, both rescues succeeded), psy `revival` PASS (22:11), 13 fight scenarios PASS (22:13: all 11 + `cause_mutant`,
  `cause_psy`; real `boar_normal` still counts as an enemy, finisher and killer). Phantoms appearing during a running real
  fight and a phantom's hit right before the fall were not run.
  - **verified** (log 2026-11-24 21:09:50, 21:14:46, `Claude Test`): they are ordinary mutants, hostile to the player, so they
    "joined the fight"; with no hits it was calculated and lost, the rescuer was killed, the player really died.
  - `revival_system_fight.is_phantom`: the squad's section ends in `_phantom_x`; asked only for hostile mutants (and mutant
    hits on the player). Used in `pick_sides` (enemies, killer, so also finishers), `enemies_near`, `add_enemy`, `enemy_of`.
  - A phantom's hit on the player (no damage) is no longer the cause "mutant" with the phantom as the killer.
  - Classic ghosts (`phantom_manager`, `clsid.phantom`): **verified** never in these lists (not in `IsMonster`), their contact
    hit is telepatic = cause "psy". Nothing changed.
  - Psy dogs' own copies (`psy_dog_phantom`) are still enemies: they belong to a real psy dog.
  - Test: autotest `-Suite psy`, `revival_phantoms`, `revival`; fights and finishing by real mutants as before.

- 0.6.55: Hunger is detected as the cause of death (Expand's OK). Run 2026-11-24 (`Claude Test`):
  `cause_hunger`, `cause_bleeding`, `cause_other`, `cause_stalker` PASS. Not run: the death reason of a real hunger death.
  - `satiety_of`: reads `actor:cast_Actor():conditions():GetSatiety()` (as GAMMA's own scripts). **verified** (engine source
    + log of 0.6.54): `actor.satiety` always reads 1.0, so the cause was "other" instead of "hunger".
  - Side effect: a hunger death now uses the hunger settings (cause on/off, survival, quick revival, fall speed, reason).
  - Test: `cause_hunger` in the autotest; in game: die of hunger, then check the death reason and MCM "hunger" off.

- 0.6.54: The standing savior: when his run after the fight starts, the script animation he is in is ended first (Expand's
  OK). Run 2026-11-24 14:57 (`Claude Test`, `rivals_calc` x30): 30 PASS, no standstill; 2 saviors were in an animation
  (`bloodsucker_search`, `pickup_crouch`), both ran at once and arrived. Run 15:28, all 11 scenarios: 10 PASS, `third` UNCLEAR.
  Run 15:57, `third` x5: 3 PASS, 2 UNCLEAR. Feature tests 16:12-17:05 (39 new scenarios, one per feature): 37 PASS, 1 FAIL
  (`cause_hunger`: real bug, hunger is never detected, see `CLAUDE.md`), 1 UNCLEAR (`carry_same`); not fixed yet.
  - `stop_animation`: vanilla's own sequence (`act_state_mgr_to_idle`: `clear_animations`, state idle with fast_set,
    `animation:set_state(nil, true)`, `set_control`), once when our planner action starts, not during the run or for our
    kneeling, not for finishers. **verified** (log of 0.6.53): `search_corpse` / `bloodsucker_search` held him.
  - Side effect: a savior who was looting stops (**inference**: the corpse stays unlooted).
  - Not covered: an animstate, an animation somebody sets while our action already runs.
  - Test: `rivals_calc` many times: after "was in an animation (...): ended" he runs at once; normal rescues, kneeling
    and companions as before; "Debug" log without errors.

- 0.6.53: Diagnosis of the standing savior (Expand's OK); behavior as in 0.6.52 without its flag clear.
  Run 2026-11-24 13:28 (`Claude Test`, `rivals_calc` x15): 15 PASS, no standstill. Run 14:07, x30: 28 PASS, 2 FAIL, both
  standstills, now named: `search_corpse` (looting) and `bloodsucker_search` (state "threat_danger"). Not a fix.
  - Removed: `unlock` (0.6.52), it never cleared anything in the failing runs.
  - "Debug" logs before the run, every 2 s of it and while he stands: animation and animstate (current -> target, marker
    1 in / 2 out / 3 idle), the number of played animations, the logic section; before the run also his script state.
  - The readme line of 0.6.52 corrected (it did not help).
  - Test: `rivals_calc` many times: the lines "stands for" of a failing run name the animation.

- 0.6.52: The standing savior, next try (Expand's OK). Run 2026-11-24 12:49 (`Claude Test`, `rivals_calc` x15): 11 PASS,
  3 FAIL, 1 UNCLEAR (the rivals never fought). The flags are **not** the cause (details in `CLAUDE.md`); the readme line of
  this version ("can start his run again") was wrong, corrected in 0.6.53.
  - Removed: the resend (0.6.50) and the "rush" state (0.6.51), neither helped; the weapon log (ruled out).
  - A savior with movement type "stand" after 2 s without progress: his state manager's `combat` / `alife` flags are
    cleared, only while our own action runs for him (as vanilla's idle evaluators do), checked every 2 s.
    **verified** (code): these flags and `is_body_turning()` lock vanilla's `state_mgr`. **inference**: one stays set.
    "Debug" logs the flags, the step and turning before the clear, and every 2 s of the run.
  - Test: `rivals_calc` many times: after "stands for 2 s (...) flags cleared true" he moves; if it says false, the flags
    are not the cause.

- 0.6.51: A savior who still stands (movement type "stand") after 2 s without progress runs on in the vanilla state
  "rush", weapon drawn (Expand's OK). Automatic run 2026-11-24 12:24,
  `rivals_calc` x 12: 10 passed; both standing saviors kept standing, the weapon is not the cause.
  - **verified** (run 11:55, 12:06:01): script state "run", target movement type "stand" for 8 s, resend useless.
    **inference**: the state manager waits for his weapon ("run" straps it). "Debug" logs his weapon state.
  - Test: `rivals_calc` many times: after "weapon drawn from now on" he moves; kneeling and normal rescues as before.

- 0.6.50: A savior who gets no closer to you for 2 s is sent again, every 2 s (Expand's OK). Automatic run
  2026-11-24 11:55: 14 of 16 passed; the resend did not help the standstill (movement type stays "stand").
  - Cause of the standstill (0.6.49 run, 11:49:50, 1 of 5) **unknown**; the destination was sent once per action run
    (**verified**, `move_to`). Precaution, not a proven fix: it does not help if he is physically blocked.
  - "Debug" logs per run line: node, destination node, whether his path is complete, movement and path type.
  - Test: `rivals_calc` and a normal rescue several times: "sent again" should be rare; after it he moves.

- 0.6.49: A rescuer who survives the calculated fight keeps at least 35 % health, or what he had if that was less
  (Expand's OK; `MIN_HEALTH_R`); enemies keep the 10 % floor. Automatic run
  2026-11-24 11:46, `rivals_calc` x 5: 4 passed; the failure is another one (savior stood still, cause unknown).
  - **verified** (automatic run 11:21, `rivals_calc` 2 of 3): the only survivor had 15 % and lay wounded (below 30 % in
    Modular Tweaks, 20 % vanilla), the run was given up after 8 s, "not placed (wounded or fighting)" at the wake-up.
  - Not covered: zombied stalkers (wounded below 40 %), bleeding after the calculation.
  - Test: `rivals_calc` several times: the survivor runs to you; a lost fight and a normal rescue as before.

- 0.6.48: `revival_system_help.script` has CRLF line endings again (0.6.47 was built with LF); no other change.
  Automatic run 2026-11-24 11:09: 10 of 11 passed, 1 unclear. Test list: 0.6.47.

- 0.6.47: Two bugs found by the automatic test run of 2026-11-24 10:48 (0.6.46: 8 of 11 passed). Not run in game yet.
  - Danger (Expand's OK): the savior ignores danger, except grenades, while he runs to you after the fight. **verified**
    (log): danger true, planner action 188113, no enemy, no wound, "made no progress for 8 s" (`rivals`, `saveload`; also
    0.6.45 at 01:17 and 01:19). `npc_on_eval_danger` (public, called by vanilla, Stealth Overhaul, G.A.M.M.A. AI Rework
    0.9.5 + dev2 and AlifeTactics), registered only during that run, off on arrival (kneeling) and in the early run.
    **unknown**: what raised the danger; "Debug" now logs its type and object.
  - Dead savior: a rescuer the calculation has just killed is no longer picked (`F.lost` in `pick_savior` / `free_obj`);
    a savior dead when his run starts is replaced (`start_help`). **inference**: alive() is still true until the engine
    processes the kill.
  - Test: 1) fight near you, savior wins: he comes although shots were just fired. 2) two hostile rescuers, calculated
    fight, one killed: the other comes. 3) a grenade during the run: he still avoids it. 4) normal rescue, takeover,
    finishing, save and load: as before.

- 0.6.46: Three bugs found by the automatic test runs of 2026-11-24 (Expand: fix all three). Not run in game yet.
  - Wounded rival: a rescuer ignores a hostile rescuer who is wounded (`ignore_wounded` in `on_enemy_eval`) and forgets
    the one he already had as his enemy (`drop_wounded`, every tick while you are down). A savior who is gone is
    replaced by someone free, else by someone not wounded.
  - Savior who meets an enemy on his run: after 2 s of fighting a free rescuer takes over, else the fight is open again
    (once, shared with the rivals' reopening). An enemy of the savior only, not hostile to you, never joins the fight.
  - Mutant finishers. **verified** (configs + engine mirror): boar, dog, cat, snork, bloodsucker have `aom_enabled`: they
    strike while they run past and circle 8-15 m away for 4-5 s, the mod waited for 1 s within 3 m and gave up after 8 s.
    Now the first tick within reach counts for them, others still need 1 s or are within reach and leave; 16 s instead of
    8 s without progress and 15 s more time. **verified** (engine mirror): the "touch" for a mutant that isn't after you
    had no bone, so `CBaseMonster::HitSignal` dropped it (snorks 39-112 m): it has one now, depends on `get_enemy` (what
    it really attacks) and repeats every 8 s. **inference**: that this was all that kept them away; "Debug" logs every
    second what the mutant sees and attacks.
  - Test: 1) two hostile rescuers, one wounded by the other: the other comes. 2) a savior meets an enemy on his run: log
    "fights enemy ... the fight is open again", then the rescue. 3) lost fight with boars, dogs, bloodsuckers: they charge,
    attack sound + black. 4) a normal rescue, stalker finishing, save and load: as before.

- 0.6.45: Rescuers hostile to each other fight it out, the winner rescues you (Expand, 23:22 test: the savior 50199 was
  30 m away at the start and at the end of his 20 s).
  - **verified**: Duty / Clear Sky are -2000 in the winning game_relations.ltx; rescuer 17269 (Duty) had the savior (Clear
    Sky) as his enemy; the mod never compared rescuers with each other. **inference**: that kept the savior busy.
  - Once the real enemies are gone, rescuers fighting each other keep the fight open until "Time on the ground" / the
    no-hits time (their hits count now); then the calculation settles them too (one hits after another: never both dead).
    Only pairs really in a fight (hits, enemy, noticed within 60 m), no wounded. Another rescuer who is free: no waiting.
    Friendlies stay rescuers, never on the enemy list. Such a fight starting during the run opens the fight again, once.
  - A savior who is wounded, stuck, too late or in such a fight is replaced once by a free living rescuer. The savior
    choice prefers rescuers not wounded and in no such fight (then the companion / rank rule as before).
  - Every rescuer dead under the black screen of the blackout = lost; a dead savior is replaced.
  - Finisher: must be hostile to you when picked and until his shot order.
  - "Debug": every 2 s of the run: distance, enemy, wounded, danger, action, state.
  - Test: 1) one Duty + one Clear Sky rescuer, 2 bandits: one is left, he comes or carries you; log "rescuers A-B ...
    fight each other". 2) the same plus a third friendly of no hostile faction: no waiting. 3) two rescuers, the savior
    gets wounded on the run: the other comes. 4) normal rescue, lost fight with finishing (stalker, mutant), alone
    finishing, disguise exposed: as before. 5) save and load after it.

- 0.6.44: The savior's "heal wounded" line is no longer cut off after 3 s (Expand).
  - **verified** (code): same cause as 0.6.43; `aft.kneel_over` now asks `active_sound_count` (limits unchanged: 3-8 s).
  - Test: rescue with a blackout and a quick revival: the line ends first, at most 8 s of kneeling; silent saviors 3 s.
    Save and load after it.

- 0.6.43: The finisher shoots only after his line has ended (Expand: the shot cut into the line).
  - **verified** (code): the wait asked the sound object of `xr_sound.set_sound_play`, which is always nil for NPC themes,
    so he shot after the minimum 1 s. Now the engine's `active_sound_count`, as its own kill-wounded does.
  - Cap 4 -> 12 s (13 of the 295 kill_wounded files in the installed mods are longer than 4 s, the longest 9.7 s);
    `FINISH.aim_max` 6 -> 14 s. Log: "fires (aimed N s)".
  - Test: get finished off by a stalker several times (bandit, merc, military): line ends, then the shot. Help coming
    during the line still calls him off. Save and load after it.

- 0.6.42: No carry when every rescuer died after the fight (Expand: log 23:14:48, his only rescuer was killed by boars on
  the way to him, he was carried to a base all the same).
  - **verified** (code): only the end of the fight checked for living rescuers; a savior dying on the run just ended it.
    Now checked until the blackout: all dead = lost (enemies left finish you off per MCM, else plain death). A rescuer
    who is only offline counts as alive; a living one takes over as before.
  - Shots at the body (0.6.40 log, 23:18): not targeted. See CLAUDE.md. Nothing changed.
  - Test: companion told to wait far away, get downed by mutants, companion dies running to you: real death. With two
    rescuers and one killed: the rescue goes on. Log: "every rescuer died after the fight".

- 0.6.41: The message after a rescue names the rescuer; he is next to you when you get up (Expand).
  - **verified** (log 23:18, code): the last savior (59649) was a single NPC from the debug spawner, without a squad.
    The carry only moved squads, so he stayed on the old level. Now moved alone too.
  - Also (code): on another level a squad was put at the game vertex, not at the player's wake-up point, and a waiting
    companion was not brought. Under the black screen the savior is now placed 1-4 m from you and stands there until
    you are up (not story NPCs, not while wounded or fighting). Up to 3 s more black while he comes online.
  - Savior dead at the blackout: another living rescuer takes his place (name too), if there is one.
  - Test: rescue by a squadless spawned NPC, a normal squad, a companion (following / told to wait); carried on the same
    level, to another level, and not carried; quick revival. Name in the message each time, rescuer near you, walks off
    normally afterwards. Log: "wake-up: savior ...". Save and load after it.

- 0.6.40: Shot log, diagnostics only (Expand: enemies shot at the place where he fell once they saw his companion).
  - New `revival_system_shots.script`, active only with MCM "Debug" on and only while the player is down: enemy shots
    (shooter, blinded, his enemy, angle and distance to the player / savior, what he is doing), target changes, the
    final answers of `xr_combat_ignore.is_enemy` about the player, totals at the end. No behavior changed.
  - Test: MCM "Debug" on, companion told to wait about 75 m away, get downed by 4-6 bandits; after waking (or the
    death) `flush`, send `revival_system.log`. AlifeTactics' debug log on helps.
    Also: second knockdown after a save load: one `shot log on` line per fall, no Lua errors.

- 0.6.39: No bullets over the blackout of a rescue and the calculation black screen either (Expand).
  - The black layer comes up once they are fully black (4.5 s / 1.5 s); bullets can show while they still fade.
  - **verified** (engine code): the calculation fade was exponential, only ~63 % black after 1.5 s although the
    calculated deaths happen then. Now a linear 1.5 s fade (`revival_system_calc.ppe`), fully black in time.
  - Test: rescue with other fighters near (blackout, wake-up); real fight until the time runs out (calculation), won
    and lost: no tracers while black, the view comes back smoothly (about 1 s) after it.

- 0.6.38 (0.6.37 was built with wrong line endings, not delivered): No bullets seen over the black death screen (Expand).
  - **verified** (engine code): tracers are drawn after the post-process black and before the HUD, so they stayed visible.
  - The full-screen black layer of the carry is now also up on the mod's black death screens (failed rescue, finished
    off, head destroyed); after a 0.2 s fade it comes when the fade is over. The death reason is part of the layer.
    HUD prompts over the black (name, "Talk") are covered too where they are part of the HUD (**inference**).
  - Not changed: the blackout of a rescue and the calculation black screen (the same tracers can be seen there).
  - Test: in a firefight, die by a destroyed head (console test_head) and get finished off (stalker, mutant): no
    tracers, the reason is readable; load a save after it on the same map and another one: screen normal, HUD back.
    MCM "Show why you died" off: plain black.

- 0.6.36: Finished off by a mutant: its attack is heard (Expand).
  - **inference** why it was silent: the death came in the middle of the attack and muted every sound at once (and the
    world is dimmed while down). **verified** GAMMA's bloodsucker attack sound is partly empty in the configs.
  - When it attacks (1 s on the player within reach), a random sound of its section's `sound_attack_hit` (else
    `sound_aggressive`) plays at the mutant, as loud as in normal play; the 0.2 s fade to black starts with it, the
    death follows after the sound's length (0.5-1.5 s). No sound found: death at once, one log line.
  - Test: get finished off by a mutant (dog, boar, bloodsucker, snork), after a lost fight and with nobody to help;
    a debug test: wake-up as before. Log: "attack sound, black screen", "attacked by mutant ... (sound ...)".

- 0.6.35: Finished off: the black screen comes with the shot sound (Expand: too long between the shot and the blackout).
  - **verified** (code): the death waited 500 ms after the seen shot and only then the 0.2 s fade began; the shot was
    seen by a 100 ms magazine check that started up to 500 ms after the shot order, so a quick first shot was missed.
  - The shot is now taken from the engine's `bullet_on_init` (sent in the call that plays the shot sound), registered
    only from the finisher's aim to his shot; the magazine check stays as fallback. The 0.2 s fade starts at the shot,
    the death and silence still 500 ms later, under black, so the shot is heard.
  - Test: get finished off by a stalker (nobody to help; lost fight; gun with a silencer; shotgun). Log: "shot, black
    screen", then "shot by ... (bullet)". Also a debug test: stays black until the wake-up.

- 0.6.34: The savior no longer stands on his point until the fight timer runs out (Expand: companion told to wait).
  - **verified** in `revival_system.log` (0.6.33): the savior was sent only after the fight ended. Enemies near but far
    from him kept a "real fight" open: 10 s no-hits time (54 m test), in the other test plus the 5 s calculation black
    screen because of a helper's fight (sent 18 s after the fall, 78 m). The run itself took 21 s / 29 s.
  - While the real fight is open, a savior with no enemy and no contact (30 m, hits, noticed within 60 m) runs at once,
    after the first dark moment. When he arrives and no rescuer is in contact, the fight ends without the calculation.
    He is called off if an enemy comes into contact. Debug log: "early run" lines (sent, started moving, called off).
  - Test: companion "wait" 50+ m away, enemies far off, go down: he runs within ~4 s. Again with an enemy near him:
    he fights first. Also with another NPC fighting near you.

- 0.6.33: Debug log covers every companion, not only rescuers (Expand: a companion died while another NPC came).
  - At the fall: one "companion at the fall" line each (health, wounded, state, enemy, distance; offline and dead too).
  - While down: "companion ... DIED" / "is offline" for all of them, with the last hit. No gameplay change, nothing
    of it runs with MCM "Debug" off. Ends at the wake-up or at a carry to another level.

- 0.6.32: Rescuers no longer killed by enemies they never met; debug log of rescuer deaths (Expand).
  - **verified** in `revival_system.log` (0.6.28): with "Real fight" on, "Settle a fight with no hits" turned quiet
    knockdowns into a calculation against mutants 78-115 m away and killed the rescuer (no distance check). **unknown**
    whether deaths without any calculation exist; the new line shows it.
  - Only pairs in contact fight in the calculation: within 30 m, hits exchanged in this fight, or one noticed the other
    since it began (within 60 m). No pair in contact = no fight, no black screen, the savior comes.
  - Debug log: "fighters:" (pairs and distances) before a calculation, "rescuer ... DIED" for every rescuer lost while
    the player is down (polled in the 500 ms tick; `npc_on_death_callback` misses killers that aren't stalkers/mutants).
  - Test: companion out of sight, a mutant 60+ m away, knock yourself down (test key), wait 30 s: he must live.

- 0.6.31: 0.6.30 with its syntax error in `modxml_revival_system.script` fixed (0.6.30 was never installed: don't use).

- 0.6.30: Red death reason after loading a save of the same map (fixes the bug 0.6.29 only tried to diagnose).
  - Cause, **verified** in logs: a load without "Destroying level" loads all scripts again but the HUD keeps its
    parsed `ui_custom_msgs.xml`, so the DXML callback never ran for the new scripts and `ready()` stayed false
    (2026-11-22 13:38:44, death right after such a load: no "death reason shown"). `show_msg` (message after waking)
    had the same bug.
  - `modxml_revival_system.ready()`: if the callback did not run, reads the file once through `CScriptXmlInit` (same
    loader, DXML included) and checks both nodes with `NodeExist`; once per script load, when a message is due.
  - 0.6.29's retry removed (it could not help). The fallback line without DXML is always logged and is red too.
  - `aaa_revival_system.script` has CRLF line endings again (0.6.29 was built with LF).

- 0.6.29: Death reason line, diagnostics (Expand saw the game's bottom message line instead of the red static).
  - `aft.reason`: if the red static is not available (HUD, DXML node `added`, static or text control missing) it
    logs which part was missing (always, not only in debug), retries once after 0.5 s, and only then uses
    `actor_menu.set_msg`; that fallback is logged too.
  - **unknown** why the static was unavailable: no log of that death exists. Send `revival_system.log` and
    `xray_*.log` after the next occurrence.

- 0.6.28: Finisher and savior no longer stuck in the post-combat wait (Expand's 0.6.27 test: three finishers in a
  row "made no progress for 8 s", plain death instead of the execution).
  - **verified** cause: vanilla `post_combat_idle.script` (installed on every stalker by `xr_motivator.script`)
    replaces the planner's `property_enemy` evaluator; after the NPC loses his enemy it stays true for 20-25 s
    (`db.storage[id].post_combat_wait.timer`) while he hides / idles in the combat planner (the log's action 89 =
    `eWorldOperatorCombatPlanner`). The enemies forget the player when he goes down, so the finisher sat in that
    wait and our action (precondition `property_enemy` false) never ran.
  - `revival_system_help.end_post_combat(id)` sets that timer to 0 (as the vanilla script does itself for its
    sudden_attack fix); a new enemy resets it to nil there, so real combat is untouched. Called at `set_target` and
    every 500 ms tick of the finisher (all phases) and the savior's run. Log line when it ended a wait.
  - **inference** the savior after a real fight had the same 20-25 s wait (not seen in a log yet).

- 0.6.27: Blinks 2x slower and 2x rarer (Expand, on 0.6.26): close 1.0 s, shut 0.6 s, open 1.6 s (3.2 s), every
  6-10 s start to start (was 0.5 / 0.3 / 0.8 s every 3-5 s). The first blink starts 0.25 s after the knockdown
  screen (was 0.75 s) so the eyes are still shut at the impact; `aft.see_after` 3500 ms (after that blink).
  `revival_system_blink.ppe` rebuilt. With the default 30 s on the ground that is about 3-4 blinks, so each
  darker / paler / quieter step is bigger (the end values are unchanged).

- 0.6.26: Knockdown fades as slow blinks; finished-off death screen (Expand).
  - The 12 s darkness loop (`revival_system_knockdown_dark.ppe`, `KNOCK_LID`) is replaced by slow blinks every
    3-5 s (random, start to start): `revival_system_blink.ppe` (close 0.5 s, shut 0.3 s, open 0.8 s, smoothstep,
    a little extra blur) played once per blink at MCM "Knockdown darkness"; the first blink shuts the eyes at the
    impact (0.75 s after the knockdown screen starts). `aft.see_after` 3200 -> 2400 ms (after that first blink).
  - While the eyes are shut the run-out dimming (`black_infinite.ppe`, from `BLINK.dim0` 0.1 to `end_dim` 0.4, x
    MCM "dark") and the pale screen (from 50 % of MCM "pale" to 100 %) step up by the share of the time on the ground
    gone; the pp factors glide there while the eyes stay shut. No dimming before the first blink.
  - World sound: muffled open level that steps down after each blink (x (1 - `end_vol` x share), blended over the
    shut phase) and dips to 30 % of it with the eyelid. Updated every 33 ms only while a blink runs (one time event,
    `aft.fx`), otherwise by the 500 ms tick (the 0.6.25 tick set the volume in 500 ms steps).
  - Heartbeat: **verified** cause of it getting quieter with the eyes shut: its compensation for the world volume was
    capped at 3 (`HEART_MAX`), the world factor went down to 0.08. The engine clamps the final gain to 1
    (`SoundRender_TargetA.cpp`), so the cap is now 20. ADB's one-beat `grok_adb\heartbeat` is now played beat by
    beat with the gap growing smoothly from 620 to 950 ms over the time on the ground (was a looped file with its
    frequency changed every 500 ms); the looped fallback files get their speed every 200 ms. The thump keeps its
    old cap (3).
  - Finished off by an enemy (stalker or mutant, `die()` while the world is still visible): `revival_system_death.ppe`
    fades to black in 0.2 s (was black at once). Already black (blackout, calculation black screen): unchanged.
  - The death reason on the black death screen (failed rescue, finished off, destroyed head) appears 0.2 s after
    the black screen starts (`aft.reason_later`), only if the player is dead by then.
  - MCM texts of "Knockdown darkness" and "Time on the ground" describe the blinks.

- 0.6.25: "GAME OVER" and "Press Space to continue" were still shown (Expand, screenshot on 0.6.24).
  - **verified** (dxml_core.script `getText`): DXML stores a text node as `"#" .. text`. `modxml_revival_system`
    compared the raw node with `st_game_over` / `st_game_over_press_jump`, so it never matched and nothing was
    removed in 0.6.16-0.6.24. It now reads the text with `xml_obj:getText`. Still applies after a game restart.

- 0.6.24: Expand's 0.6.17 test: finishing bugs, darker screen.
  - A merc finisher stopped about 3 m away, holstered and stood (log: "made no progress for 8 s (3 m away)").
    **inference**: vanilla "meet" (`xr_meet`, action `stohe_meet_base + 1`) took him over. Its evaluator is true
    near the player once he has no enemy, which blinding causes. Vanilla `xrs_kill_wounded` blocks meet the
    same way. `revival_system_help.configure_actions` now adds our precondition to meet and abuse, only when
    `schemes.meet` / `schemes.abuse` are loaded: the engine's `action(id)` uses lower_bound without an equality
    check, so a missing id would hit another action (**verified**, problem_solver_inline.h). The stuck / late log
    line now names his planner action and state.
  - A bandit's shot order gave no shot (log: "fired no seen shot in 3 s: dead anyway"), so the death was silent.
    Cause **unknown**: the engine fires only when nothing non-hostile is in the line of fire (`can_kill_member`,
    object_actions.cpp) and the state manager's direction check passes. Now the weapon's own shot sound plays at
    him (`snd_shoot` / `snd_silncer_shot`, first layer of a layered section), and the log line names weapon, ammo
    and state.
  - `die()` mutes every sound at once, so the death now waits `FINISH.after_shot` (500 ms) after a seen or played
    shot.
  - MCM "Knockdown darkness" default 80 -> 50 (Expand: too black). It now also scales the run-out dimming
    (`aft.end_dim`); 100 % = the old strength. A saved value of 80 stays until changed in MCM.

- 0.6.23: Head death by a bullet (Expand): `aft.head_death` shows `head_shot` "You got shot in the head." when the
  last hit (within `HIT_WINDOW`, 2 s) was `hit.fire_wound`; any other source keeps `head` "You took a fatal wound to
  the head." BHS takes the head to 0 on its own update right after the hit (**inference**: within the window).

- 0.6.22: Hunger and thirst split in the death reason (Expand); still one MCM cause.
  - `detect_cause` returns a third value "thirst" when the water deprivation check decided (satiety is checked
    first, so both low = hunger); `try_revive` hands it on, key `cause_thirst` "You died of thirst.",
    `cause_hunger` "You starved to death."

- 0.6.21: `cause_anomaly` reason "You died of burns." (Expand; the cause also covers fire, electricity, chemical burns).

- 0.6.20: Death reason per disabled cause (Expand).
  - `try_revive` returns the cause as a third value with "cause"; the reason key becomes `cause_<cause>`
    (`st_revival_system_death_cause_stalker` ... `_other`, all 10 causes). `st_revival_system_death_cause` stays as
    the fallback. Texts: "You were killed by a stalker." / "...by a mutant.", "You died in an explosion.",
    "You died in an anomaly.", "You died from a fall.", "You died of radiation sickness.", "Your mind gave out.",
    "You bled to death.", "You died of hunger or thirst.", "You died, and nobody could rescue you."
  - `head`: "You took a fatal wound to the head." (true for every source of the wound).

- 0.6.19: Death reason texts by Expand (eng corrected, rus added).
  - `luck` "You died while being carried to a safe place.", `nobody` "Nobody came to rescue you.", `cause`
    "Your injuries were too severe to be rescued.", `event` "You died in an emission.", `life` "Your luck ran out.",
    `head` "You got shot in the head." `alone` keeps "Nobody found you in time." (Expand: a different text from
    `nobody`).
  - New key `event_psi` "You died in a psi storm.": chosen in `actor_on_before_death` when a psi storm runs and no
    emission (`event_running()`); both running = emission.

- 0.6.18: Death screen = the death reason only (Expand).
  - MCM "Hide 'GAME OVER'" (`hide_game_over`, Rescue tab, on): DXML removes the `st_game_over` static of the
    vanilla `game_over` tutorial (`ui\game_tutorials.xml`, shipped by no MO2 mod in `v31.1 - radiation rework`),
    like `hide_continue` does for `st_game_over_press_jump` (both in one pass; text matched trimmed). Restart needed.
  - Deaths the mod didn't try to rescue (rescues off in MCM, revive artefact on the belt) now get a reason too:
    "You died." (`st_revival_system_death_other`), so no death screen is left empty.

- 0.6.17: Test for "Destroyed head = death" (Expand asked for a console command).
  - Scripts can't add console commands; `run_string` (registered only with `-dbg`, console_commands.cpp) runs
    `aaa_revival_system.test_head()`: sets `zzz_player_injuries.health.head = 0`, BHS's `PartialDamage` (every
    `actor_on_update`) then kills the player the real way.

- 0.6.16: Expand's test of 0.6.15.
  - Enemies still shot for 2-3 s after the fall. The modded exes cache an NPC's enemy check for 200 +-97 ms
    (`CEnemyManager::useful`, `g_enemy_manager_useful_cache_time`): one who sees the player again right after
    `memory_remove_links` picks him again with the cached "yes" and then keeps him while he is in sight
    (`need_update`), **verified** in enemy_manager.cpp. Every tick while down (500 ms), blinded enemies whose
    `best_enemy()` is the player get `memory_remove_links` again (`aft.reblind`); by then the cache has run out
    and `on_enemy_eval` answers "no". The post-combat wait that follows (3 s, `POST_COMBAT_WAIT_INTERVAL`) only aims.
  - MCM "Destroyed head = death" (`head_death`, Causes tab, on): Body Health System's head at 0 (BHS kills the
    player itself, `PartialDamage`) = no rescue, black screen (`black_infinite.ppe`) and silence at once, HUD extras
    hidden, death reason "Your head took a fatal wound". BHS resets the limbs in its own `actor_on_before_death`;
    ours runs first (registration order, file name order: **inference**).
  - MCM "Hide 'Press Space to continue'" (`hide_continue`, on): DXML removes the blinking `st_game_over_press_jump`
    static of the vanilla `game_over` tutorial (`ui\game_tutorials.xml`); read once per game run by the engine,
    so the option applies after a restart.

- 0.6.15: The finisher aims at the player's camera (Expand; 0.6.14 confirmed in game: no more shots after the fall).
  - When he stops to aim, `device().cam_pos` (the lying camera of the fall effector) becomes his `look_position`
    for "threat" and "threat_sniper_fire"; the approach still looks at 0.4 m above the feet. Fallback to that point
    when the camera is more than 2 m from the player's feet (another camera mode).

- 0.6.14: Enemies kept shooting for 2-3 s after the fall (Expand).
  - `enable_memory_object(actor, false)` only clears the entry's `m_enabled` (checked when the enemy list is
    rebuilt); the enemy already selected stays selected while it is visible: with no new enemies
    `CEnemyManager::need_update` returns false as long as `visual().visible_now(selected)` (**verified**,
    enemy_manager.cpp / visual_memory_manager.cpp). Seeing the player again also sets `m_enabled` back to true
    (`SMemoryObject::fill`). The firing ended when they lost sight of the player (**inference**).
  - `blind()` now also calls `memory_remove_links(actor)` (visual / sound / hit / danger / enemy memory and the
    selected enemy cleared at once, `CMemoryManager::remove_links`), as G.A.M.M.A.'s disguise patch does;
    `on_enemy_eval` keeps the player from being picked again. Skipped on exes without the method.

- 0.6.13: Finishing when nobody can help, without a delay (Expand rejected the 0.6.12 timer).
  - MCM "Finish delay with nobody to help" (`finish_delay`) removed. With no rescuer, the nearest enemy that isn't
    fighting anyone starts the finish as soon as the player can see (`see_at`, ~3 s after the fall).
  - The scans go on while he walks up and aims: a rescuer found before the shot order (`f.t_fire`) calls him off
    (`fin.cancel`: help target cleared, a mutant blinded again) and the usual fight starts. After the shot order it
    is too late.
  - A finisher who fails (stuck, too slow, gone) while the wait still runs is not picked again (`seq.fin_tried`);
    another free enemy may come, or the wait goes on. At the end of the time on the ground a finisher on his way
    goes on, without further interruptions.
  - Fix: 0.6.12's `wait_scan` used `fin` above its `local fin = {}` declaration (nil global: a Lua error when the
    finish condition was met). `fin` is now declared next to the other forward declarations.

- 0.6.12: Enemies finish you off when nobody can help (Expand).
  - Down with no rescuers and enemies near: after MCM "Finish delay with nobody to help" (`finish_delay`, 0-60 s,
    default 10; time for help on its way, rescuers arriving in time start the usual fight) the nearest enemy that
    isn't fighting anyone (`best_enemy()` nil) finishes the player off with the existing sequence (stalker shot /
    mutant attack, MCM "Enemies finish you off" / "Mutants attack you"). No free enemy = keeps waiting; at the end
    of the time on the ground a free enemy also finishes, otherwise the plain death as before.
  - The finisher choice is split out of `fin.start` into `fin.pick(why)`; mutants now also finish for "alone".
  - Death reasons "Nobody came to help, and the enemy finished you off" / "... a mutant got to you"; an exposed
    disguise with a finisher now shows the disguise reason (was "your rescuers were killed").

- 0.6.11: Expand's test of 0.6.10.
  - The savior didn't always kneel: xAGNA 1.05 (enabled in `v31.1 - radiation rework`, not in base G.A.M.M.A.)
    rewrites vanilla `help_victim_1` to a standing posture and `cr_medical_1` to a standing medkit use (**verified**
    `xagna_core.script` get_posture_deltas / get_keep_entries). The help scheme now uses its own state and animation,
    `revival_system_kneel`, copies of vanilla's added to `state_lib.states` / `state_mgr_animation_list.animations`
    on first use (nothing of theirs changed; clips present in xAGNA's `stalker_scripts_animation.omf`, **verified**).
  - Empty backpack: the stash held only `wd_emptyhands` (WearableDevices' empty-hands item, kept in the inventory by
    that mod). Never moved now (`NEVER_MOVE` in revival_system_items), so no stash when nothing else is left.
  - PDA sounds while the news window is hidden (down, and "Hide news after waking"): `xr_sound.set_sound_play` for
    actor `pda_*` themes and `utils_obj.play_sound` under `device\pda\` are wrapped once and return without
    playing. New `aaa_revival_system.pda_muted()` for other mods that play PDA sounds their own way (PDA
    Notification Sounds' custom sounds are still heard until it asks this).
  - Red hit marks while down: stray bullets aimed at the rescuers reach the player; the engine draws the mark before
    god mode zeroes the damage (`CActor::Hit`, **verified**). `actor:disable_hit_marks(true)` while down (as vanilla
    `show_all_ui`), the previous value restored at the end.
  - MCM "Show why you died" (`death_reason`, on): a real death shows a red line in the middle of the screen (DXML
    static `revival_system_reason`): nobody came, rescuers killed, finished by an enemy / a mutant, didn't survive
    the way, disguise exposed, nobody near, cause off, emission / psi storm, last Ironman life. Deaths without a
    rescue show it only if the player is still dead 0.3 s later (another mod may save him after us).
  - Search preset "Max" (150 m).
  - The fall-speed camera error now logs the engine's error text (the installed exe documents the 8-argument
    `level.add_cam_effector`, so the cause of the failed call is **unknown**).

- 0.6.10: Expand's test of 0.6.8.
  - The message after waking ran past the screen edges: the game's `gameplay_notification` (`actor_menu.set_msg`)
    is one line of 630 x 30 without word wrap (non-complex `CUILines::Draw`, **verified**). New
    `modxml_revival_system.script` adds our own static `revival_system_msg` (800 x 90, `complex_mode="1"` on the
    static node, which `CUIXmlInit::InitStatic` applies after the text node, **verified**) to `ui\ui_custom_msgs.xml`
    through DXML, without shipping that file. Shown with its own end time (`m_endTime`, seconds); without DXML the
    old line is used.
  - Body Health System bars filling up from empty while blacked out before waking (after a carry to another level):
    BHS builds its HUD anew after a level change, one static every 0.2 s (`scuffed_fix` timer), and each new one was
    visible until our next 0.5 s hide - the carry's black phase ended before BHS was done, and the wake-up has no black
    window. The carried black phase now lasts until no new HUD static came up for 1.5 s (at most 10 s more); our
    black window is drawn over custom statics (`CUIGameCustom::Render`: statics first, dialogs last, **verified**) and
    is set up again on every carried tick.

- 0.6.9: Own debug log (Expand: easier to follow).
  - New `revival_system_log.script`: with MCM "Debug log" every debug line of the core, carry and items scripts goes
    to `appdata\logs\revival_system.log` (`$logs$`), with real time and `time_global` seconds, flushed per line
    (readable while the game runs, survives a crash; the xray log isn't flushed while playing). One header per game
    launch; a file above 2 MB is started anew. Its path is printed once to the xray log.
  - Errors (`!` lines) still go to the xray log with the `[RevivalSystem]` tag, and to the file too once it is open.
    Can't write the file = one error line, debug lines fall back to the xray log. Pattern as MCM's `mcm_log.script`
    (`io.open` + `os.date`, **verified**).

- 0.6.8: Expand's notes on 0.6.7.
  - New MCM "No hits time (s)" (`stall_time`, 3-60, default 8) for "Settle a fight with no hits" (was a fixed 8 s).
  - The run-out effects (dim, world volume, slower heartbeat) build up linearly from the fall to the end of "Time on
    the ground" (`aft.end_from` 0, was from its half).

- 0.6.7: One "Time on the ground" for every knockdown (Expand; replaces 0.6.6's per-knockdown limit).
  - New MCM "Time on the ground (s)" (`down_time`, 10-180, default 30): the longest time in the knockdown phase
    before the blackout, the same with or without a fight. Nobody came within it = real death; a real fight still
    going at its end is calculated (under "Black screen while calculated", then the rescuer comes or the winners
    finish you); a fight that ends sooner sends the rescuer at once (blackout after his kneel, at least 8 s down).
  - Removed MCM "Wait for rescuers: shortest/longest", "Real fight time limit", "Minimum time on the ground";
    "Search preset" now sets the radius only (40 / 60 / 100 m). "Settle a fight with no hits" uses a fixed 8 s.
  - Quick revival chance falls linearly from the cause chance to "Lowest quick revival chance" over this time.
  - The time running out (Expand): from half of it on, a `black_infinite.ppe` dim (own effector id 97108) rises to
    0.4, the world volume falls to half of the knockdown value and the heartbeat slows to 0.75 of its speed
    (`sound_object.frequency`), reaching all three at the end. Removed at blackout, wake and cleanup.

- 0.6.6: Quick revival chance over the knockdown's own time limit (Expand; replaces 0.6.5's fixed 60 s half-life).
  - chance = cause chance - (cause chance - lowest) x min(1, seconds from the fall to the savior's arrival / limit).
  - limit, chosen at the fall: the real fight time limit (the larger of "Real fight time limit" / "Minimum time on
    the ground") when rescuers are near, also with no enemies to fight; the rolled wait time when nobody could help
    yet, kept if rescuers come later. An earlier end of the fight (no hits, enemies dead) doesn't change it.
  - New MCM "Lowest quick revival chance" (`quick_min`, 0-100 %, default 10; never above the cause's chance).

- 0.6.5: Expand's test of 0.6.4 (points 1-3.1).
  - Quick revival for the whole time down: MCM "Quick revival window" removed; chance = survival chance of the cause
    x 0.5 ^ (seconds from the fall to the savior's arrival / 60), never 0 (was linear to 0 at the window).
  - Causes defaults = Expand's MCM values: fall speed stalker 120, mutant 140, explosion 160, anomaly 180, fall 140,
    radiation 80, psy 80, bleeding 80, hunger 60, other 100; "Can be rescued" off for anomalies.
  - MCM "Notice radius" (`found_radius`, 0-60 m, default 15): with "Only if seen or heard" a stalker this close counts
    (was the fixed `FOUND_R`).
  - The savior and the finisher start once the player can see: 3.2 s after the impact in knockdown-screen time
    (`see_at`, after the first dark moment of `KNOCK_LID`), or when the calculation black screen has faded out
    (Expand: the savior was already standing next to him when the screen cleared).
  - Kneeling: the scheme kneels within 2.5 m like the core's arrival (was 2.0: a savior stopping between 2.0 and
    2.5 m stood), also at the end of his path up to 4 m (player's node not reachable), and sets the kneel state again
    if it changed. The scheme also outranks looting corpses / items and helping wounded NPCs (`corpse_exist`,
    `wounded_exist`, `xr_gather_items.actid`). Debug logs the savior's state once he should kneel.
  - Smoother blackout: 4.5 s with a slow start and end (was 2.5 s), and it starts only when the knockdown screen is
    not in a dark pulse (lid <= 0.35, at most ~1.6 s later).
  - A thump at the impact of the fall (`material\dead-body\collide\hithard01-04hl`, vanilla names, replaced by
    G.A.M.M.A.'s Oleh's Miscellaneous Sound Improvements, enabled in both profiles), volume compensated for the
    muffled world.
  - News: the news window is moved off screen instead of hidden. **verified** `UILanimController.h`: a news line
    starts its fade timer at its first update and a hidden window is not updated (`CUIWindow::Update`), so news
    that came while down showed its full time after waking (Expand's screenshot: "Mission Updated" lines).

- 0.6.4: What happens after the calculation can be seen (Expand).
  - MCM "Black screen while calculated" (`calc_black`, 0-15 s, default 4, 0 = off): when a real fight turns into a
    calculated one (time limit or no hits), `black_infinite.ppe` fades in (1.5 s, pp factor), the calculation runs
    once it is fully black, holds for the set time and fades out back to the knockdown screen. Only then does the
    savior start his run, or the winners come to finish the player off (0.6.3). The disguise check and the volume
    follow the black screen. Pure "calculated" fights are unchanged (settled while the screen is dark after the
    impact).
  - The savior kneels and says the game's "heal wounded" line (theme `wounded_medkit`, as `xr_help_wounded` does;
    **verified** `script_sound.ltx`); the blackout waits for at least 3 s of kneeling and the end of the line (at
    most 8 s, or until he is gone). A savior already next to the player now kneels too (0.6.0 skipped the scheme).
  - The quick revival chance counts the arrival from the fall, so the black screen time lowers it a little.
  - Main chunk locals: the new constants and functions are in one table (`aft`, 167 of 200).

- 0.6.3: Finishing after a lost fight (Expand): when every rescuer is dead, the winners finish the player off.
  - MCM "Enemies finish you off" (`finish_lost`, on): the nearest enemy stalker with a gun, as on exposure (0.6.2).
  - MCM "Mutants attack you" (`finish_mutants`, on): when the nearest suitable enemy is a mutant (not a poltergeist
    or a psy-dog phantom), it may see the player again (memory of the actor on, `on_enemy_eval` lets only it
    through) and its own AI attacks. Death once it has picked the player and stood within reach (3 m, 4.5 m for a
    pseudogiant or chimera) for 1 s; hits on the downed player can't be seen (runtime god mode). A mutant that
    hasn't picked the player after 1 s gets one strike hit of 0.0001 from him (hit memory shows it where he is).
    Mutants use the same enemy filter (**verified** `modules.script`: `combat_ignore` is loaded for
    `stype_mobile`); AI doesn't skip a player in runtime god mode (**verified**: no god-mode check in the enemy /
    memory managers).
  - Same fallbacks as 0.6.2 (gone, stuck 8 s, run time limit): plain death after the blackout; the mutant forgets
    the player again. A debug test plays it and wakes up.
  - The enemy scan no longer blinds the mutant sent to attack.
  - Wake-up points for the last six built-in places from Expand's `places.ltx` (`agr_sr_sleep_wagon_id`,
    `agr_sr_sleep_tunnel_id`, `ds_farmhouse_sleep_id`, `val_abandoned_house_sleep_id` = the Dark Valley bandit
    base, `gar_dolg_sleep_id`, `gar_angar_sleep_id`).

- 0.6.2: Finishing (Expand): exposed with no rescuer left, the nearest enemy stalker with a gun (not a story NPC, not
  zombied) walks up (runs beyond 6 m), stops within 3 m, aims at the player, says the game's "kill wounded" line,
  waits for it to end (1-4 s) and fires one aimed shot; the player dies at that shot, credited to him.
  - Copies the engine's kill-wounded combat actions (**verified** `stalker_kill_wounded_actions.cpp`: reach, aim,
    "kill wounded" sound, fire1); they can't be used for the player, because their evaluator casts the enemy to
    `CAI_Stalker` (**verified** `stalker_danger_property_evaluators.cpp`). Lua `xrs_kill_wounded` is off in
    G.A.M.M.A. (**verified**: LSZ AI Tweaks `enable = false` wins over 123- Modular Tweaks' `true` in both profiles)
    and also only targets stalkers (`is_wounded` excludes id 0).
  - New mode "finish" in `revival_system_help.script` (same evaluator / action, states `assault` / `raid` /
    `threat` / `threat_sniper_fire` like `xrs_kill_wounded`); the voice line via `xr_sound.set_sound_play`.
  - The shot is seen as a drop in his magazine (100 ms check, only from the shot order, at most 3 s); without a seen
    shot the player dies 3 s after the order (the engine's kill-wounded also hits "virtually" when it can't shoot).
    God mode skips `CActor__BeforeHitCallback` (**verified** `Actor.cpp`), so the hit itself can't be seen.
  - Falls back to the plain death after the blackout when he is gone, makes no progress for 8 s, takes longer than
    the run limit (10 s + distance at 3 m/s, max 60 s), or aims 6 s without the shot order. A debug test plays it all
    and then wakes up.
  - Not a pistol like the engine's: the state manager only unstraps the best weapon (`state_mgr_weapon.script`
    compares the active item with `best_weapon()`).
  - The help mode re-sends a move order only when the target node changes (0.6.0 compared it with the node returned
    by `send_to_nearest_accessible_vertex`).
  - Main chunk locals: the finishing constants and functions are in two tables (172 -> 166 of 200).

- 0.6.1: Expand's answers on 0.6.0 (before testing it):
  - Disguise exposed and no rescuer left to fight for the player: real death (new outcome `exposed`, killer = one of
    the exposing NPCs), after the minimum time on the ground like a lost fight. 0.6.0 went back to waiting.
  - "Only if seen or heard" is on by default (MCM and `DEFAULTS`).
  - **verified** (no code change): `on_game_start` runs from `start_game_callback`, which the A-Life constructor calls
    before it loads the save (`alife_simulator.cpp`), so `LoadScheme` is registered before any NPC binder.

- 0.6.0: Expand's test report on 0.5.5 (18 points) and his decisions.
  - **Run to the player** (new `revival_system_help.script`): a generic NPC scheme registered with `LoadScheme`
    (as `modules.script` registers vanilla's), modelled on `xr_help_wounded`. Its evaluator is true for one NPC id
    only (`set_target`, module state, never saved), and only while he is alive, not wounded, has no enemy and no
    danger; combat is never blocked (only `alife` / `state_mgr + 2` get the precondition). He runs to the player's
    node and kneels (`help_victim_1`). The core clears the target on arrival-then-blackout, quick revival, cleanup
    (death, load, level change, quitting), savior death (one other rescuer takes over), no progress for 8 s, and the
    time limit (10 s + distance at 3 m/s, max 60 s). Story NPCs other than companions are not sent.
  - **Medicine** (new `revival_system_meds.script`, `configs\misc\revival_system_meds.ltx`, Expand's list): the
    player's inventory first, then a companion's real inventory; other rescuers have medicine by a fixed 50 % roll
    (**inference** from `death_manager.create_release_item`: NPC loot is created at death, so living NPCs rarely carry
    medkits). The cheapest matching item is used (`utils_item.discharge`).
  - **Quick revival on the spot** (MCM per cause): chance = survival chance of the cause x (1 - arrival time / MCM
    window); needs medicine and a savior who reached the player; no stash, no carry; cooldown in game hours
    (`m_data.revival_system_state`, versioned), reset when carried to a base or by `actor_on_sleep`.
  - **Survival chance per cause** (replaces "After a won fight" / "Luck chance"): rolled after the blackout, when
    the carry is known: min(100, chance + medicine bonus) x max(floor, 0.5 ^ (minutes / half-life)). A failed roll is
    a real death under the black screen (outcome `luck`). Without medicine the carry goes to bases only.
  - **Only if seen or heard** (MCM, off by default): `npc:memory_time(actor)` (**verified** `memory_manager.cpp`:
    the latest of seen / heard / hit, in `Device.dwTimeGlobal` = `time_global()`) since 3 s before the fall, or
    within 15 m; rescuers then searched up to 150 m. Scans every 1 s (was 2 s).
  - **Disguise**: no own roll. G.A.M.M.A.'s disguise system keeps judging the player while he lies there and exposes
    him itself (`gameplay_disguise.expose_actor` -> `set_comm(default_comm)`, **verified**); its suspicion values are
    file locals, not readable. Every scan moves rescuers whose relation turned hostile to the enemies; no rescuer
    left = back to waiting.
  - **MCM in tabs** Main / Causes / Rescue / Items (paths `revival_system/<tab>/<option>`: saved values of 0.5.x
    reset to the defaults once); tab names via `text` (no global `ui_mcm_menu_main`). "Search preset" uses MCM's
    `preset` widget (present in GAMMA's MCM) to fill radius / wait sliders. New: minimum time on the ground (swaps
    with the fight limit if set above it), "Settle a fight with no hits", quick window, medicine bonus, cooldown,
    survival half-life and lowest share, black screen time, hide news after waking.
  - Fix: the message after waking showed "%d h %d min": `strformat` (`_g.script`) only fills `%s`. It also vanished
    after 3 s: the engine's ttl of `gameplay_notification`; now `m_endTime = -1` (**verified**
    `StaticDrawableWrapper::IsActual`), `actor_menu` removes it at "Message time".
  - Fix: Body Health System bars seen on the black screen: a full-screen black HUD dialog (`AddDialogToRender`, drawn
    last by `CUIGameCustom::Render`; own texture `textures\ui\revival_system_black.dds`) from the end of the blackout
    to the wake-up, removed on every exit path.
  - Fix: places skipped for hostile squads that had already left: **verified** SIMBOARD keeps a squad in its old
    smart terrain's list until it reaches the next one (`se_smart_terrain:on_reach_target`); a squad now counts only
    when it stands within 100 m of the place on the same level. (The Flea Market is `gar_dolg_sleep_id`; it was in the
    list and was skipped for a Mercenary, then a Bandit squad.)
  - Fix: lying camera clipped into slopes: eye height 0.34 -> 0.45 m (`tools\build_revival_cam.py`, impact 0.43 m;
    crouch impact time 0.76 s).
  - Debug log lists the items that go into the stash; the place editor log lines no longer print a raw `%.3f`.
  - Not changed: the Train Hangar teleport came from `gar_angar_sleep_id` having no wake-up point (the smart terrain
    is used then). Six built-in places still have none: `agr_sr_sleep_wagon_id`, `agr_sr_sleep_tunnel_id`,
    `ds_farmhouse_sleep_id`, `val_abandoned_house_sleep_id`, `gar_dolg_sleep_id`, `gar_angar_sleep_id`.

- 0.5.5: `bar_actor_sleep_zone_id` (Bar, Rostok) has Expand's new wake-up point 111.853, 0.155, 67.007,
  heading -1.3984 (was 119.142, 0.099, 70.584, -2.1780).

- 0.5.4: `pri_room27_sleep_id` (Pripyat, room 27) is off by default in `revival_system_bases.ltx` (Expand).
  CHANGELOG line endings made LF again (the 0.5.3 entry was written with CRLF).

- 0.5.3: Built-in sleep places (Expand):
  - `revival_system_bases.ltx`: the exact wake-up points (map, position, heading) Expand set with the editor for
    17 built-in places are now their defaults. Still without a point: `agr_sr_sleep_wagon_id`,
    `agr_sr_sleep_tunnel_id`, `ds_farmhouse_sleep_id`, `val_abandoned_house_sleep_id`, `gar_dolg_sleep_id`,
    `gar_angar_sleep_id`, `pri_room27_sleep_id`.
  - `rad_sleep_room_id` is named "Radar. Shelter" / "Радар. Укрытие" (string
    `st_revival_system_place_rad_sleep_room`): no named smart terrain lies within the editor's 100 m, so the
    editor showed the raw id.
  - `records()`: a player's line for a built-in place without a name keeps the built-in name, and a line equal to
    the built-in one no longer counts as changed (no "changed by you", no extra Back to default needed after
    this update).

- 0.5.2: Fix: `resolve` in `revival_system_carry.script` compared two positions (`c.to_pos ~= c.pos`). **verified**
  the engine's vector class has no `==` operator (`script_fvector_script.cpp`), so comparing two vectors is a Lua
  error, the same kind that crashed the editor 0.1.2 (`No such operator [__eq] defined in class [UI_MCM]`). It ran
  only for a base on the player's level with no AI node near its smart terrain. Now a flag says whether the smart
  terrain was used.

- 0.5.1: Safer saving of the player's list (`revival_system_places.script`), after the editor's "Rename tab" crash
  (Expand, the editor's first build): the crash came between opening and writing `places.ltx`, which was left at 0
  bytes. Now the whole text is built first (only string ids and values, bad ones skipped and logged) and the file is
  opened and written in one call. The editing functions check their arguments (`set_point`, `add`, `set_map_name`,
  `remove_or_toggle`, `reset`). **verified** the modded exes remove `os.rename` / `os.remove` (`disable_os_funcs`), so
  no temporary file swap.

- 0.5.0: Sleep places reworked (Expand), with the new addon "Revival System - Sleep Place Editor" (separate mod).
  - New `revival_system_places.script`: the list of sleep places, merged from `[revival_system_places]` of
    `revival_system_bases.ltx` (the 24 built-in places; shared lists add to it as small mods with DLTX,
    `mod_revival_system_bases_<name>.ltx`) and the player's own list `<appdata>\revival_system\places.ltx` (wins per
    place, the same for all playthroughs). One line per place: `id = map | x, y, z | heading | owners | name | off`.
    A place given by map + position finds its game vertex at run time (`game_graph():nearest_vertex`, else a
    one-time index of the game graph), so lists work on any map set, new maps included; places on maps that are not
    in the game are skipped.
  - Owners "auto" (Expand), now the default of all built-in places: the factions of the squads living at the smart
    terrains within 60 m at the time of the rescue; none of them may be hostile to the player or the rescuer (nor a
    mutant squad); nobody living there = a safe spot. Fixed owners ("none" or factions) still work.
  - The message after waking names the place (its name, else the smart terrain's) and the map (renamed map names
    included).
  - The 0.4.3 debug keys "Go to next sleep place" / "Set wake-up point here" and the points kept in the save are
    removed (the editor replaces them); old saves drop those values.
  - New public `aaa_revival_system.is_active()` (a rescue or its level change is running), for the editor.

- 0.4.3: Wake-up points set by hand (Expand). New section `[revival_system_wake_points]` in
  `revival_system_bases.ltx`: story id = x, y, z, heading; a sleep place with a point puts you exactly there, facing
  that way (same level and after a level change); without one, 0.4.2's choice (base: smart terrain, safe spot: sleep
  zone). Two new debug keys (MCM > Debug, need "Debug log"): "Go to next sleep place" teleports you through the 24
  sleep places in list order, changing level when needed, to the wake-up point if it has one; "Set wake-up point
  here" makes your position and view direction the wake-up point of the place you last went to (or the nearest one
  on this level). Recorded points are kept in the save (`m_data.revival_system_points`, they override the ltx) and
  each one is written to the log as a ready ltx line (`[RevivalSystem] wake point: <id> = x, y, z, heading`).

- 0.4.2: Fix (Expand's test of 0.4.0: knocked down at the Bar, carried to the Bar sleep spot 37 m away, woke up on
  the unreachable road at the Garbage transition). The mod put the player on the sleep zone's stored AI node, which
  was not checked and pointed far away from the zone (log: zone 37 m from the player): `level.vertex_position` returns 0,0,0 for a node id that is not valid on the level (**verified**
  `level_script.cpp`), and a zone's object position can lie away from its actual area. Now a base puts you at its
  nearest smart terrain (within 60 m of the sleep zone, where its NPCs live); a safe spot at the sleep zone. A node is
  used only if it lies within 8 m of that point (stored node, else the node under the point, else the nearest node
  around it); no node = that place is skipped. A level change uses the target game vertex's own node, and the new
  level moves you onto a checked node near the point. The savior's squad goes to the same checked node (same level)
  or to the game vertex's point (another level). With "Debug log" on, the log shows the zone position and where
  you were put.
  New MCM option "Message time (s)" in the "Carry to a base" section (3-60, default 10, Expand): how long the
  message after waking up stays on screen (where you were carried, how long, your stash; also a failed test's message).

- 0.4.1: Carry order (Expand): places on your own level come first, secret sleep spots (no owner) included, before
  any place on another level. Order now: bases on your level, safe spots on your level, bases on other levels, safe
  spots on other levels; nearest first in each group (0.4.0 took any base, also on another level, before a safe
  spot on your level).

- 0.4.0: Step 4, the carry (`revival_system_carry.script`). After the items are in the stash, a successful rescue
  (also a successful test) carries you to the nearest usable base and you wake up there. Bases = the vanilla sleep
  spots (the ones on the PDA map) in the new `configs\misc\revival_system_bases.ltx` with the factions living there
  (DLTX can add or change lines). A base is used when none of its factions is hostile to you or to the savior and no
  hostile squad (or mutant squad) is assigned to a smart terrain within 60 m of it; bases on your level come first,
  then the nearest one by distance; spots without an owner (secret sleep spots) only when no base can be used;
  nothing usable = you wake up where you fell, as before. Spots behind the Brain Scorcher (Radar, Pripyat, CNPP,
  Generators) are skipped while it is on, unless you are on that level. Game time passes for the way (distance /
  MCM carry speed + 10 min), as vanilla backpack travel (an emission or psi storm running then is skipped). The
  savior's squad is moved to the base too (not if it has a story NPC); companions on the same level as well, and
  on a level change the game brings them as usual. On the same level you are moved directly; another level is a
  level change: the game saves and reloads for it, so the rescue state goes into that save (`m_data`,
  versioned) and continues on the new level under a black screen (HUD hidden, input off) with the wake-up. Ironman
  is settled before the level change. The message after waking says where you were carried and how long it took.
  New MCM section "Carry to a base": on/off (default on) and "Carry speed (km/h)" (1-10, default 3).

- 0.3.1: New MCM section "Fall speed": one slider per cause of death (stalker, mutant, explosions, anomalies, falls,
  radiation, psy, bleeding, hunger and thirst, other), 50-200 %, step 10, default 100 (= the fall of 0.3.0). A
  test knockdown uses the cause of the last hit. The speed goes to the engine as the camera animation's playback
  speed (modded exes' 8-argument `level.add_cam_effector`; an exe without it plays the fall at normal speed and logs
  one error). A slower fall starts the knockdown screen (blur and dark pulses), the sound pulse and the calculated
  fight later by the time the impact moved (up to 1 s at 50 %), so the first dark moment still lands on the impact;
  a faster fall keeps them as they are (at 200 % the impact comes 0.5 s before the dark moment).

- 0.3.0: Step 3, items and backpack stash (`revival_system_items.script`). After a successful rescue (also a
  successful test) the items you don't keep go into a backpack stash at the knockdown spot, moved during the blackout:
  a vanilla `inv_backpack` box (as `item_backpack.script` places it) on the AI node you lie on, map spot
  `treasure_player` named "Backpack: left where you were knocked out". It is a new box (your equipped backpack stays
  on you; not in `player_created_stashes`, so emptying it gives no backpack; vanilla removes the empty box and its
  spot). Always kept: items in slots, quest items. New MCM section "Items": "Leave items in a backpack" (master
  switch) and keep switches, all on: vanilla stash keep list (`backpack_stash.ltx` `[actor_backpack_keep_items]`,
  with DLTX additions such as Wearable Devices), meds (`i_medical`), food and drinks (`i_food`, `i_drink`,
  `i_mutant_cooked`), ammo for the guns in slots 1-3 (`utils_item.get_ammo`), belt artefacts, carried magazines
  (`magazine_binder.is_carried_mag`, only when a Mags mod is loaded). Items move only into a box that is online, 25
  per frame; the box gets 5 s to come online, otherwise everything stays on you. The wake-up waits for the move (at
  most 15 s after the blackout start). A message after waking says where your things are. Nothing is moved on a
  real death.
- 0.2.8: New MCM slider "Knockdown darkness (%)" (0-100, step 5, default 80) for the dark pulses while down
  (Expand: "slightly less dark", then "make it an MCM slider"). The knockdown effect is split in two:
  `revival_system_knockdown.ppe` keeps the blur (unscaled) and `revival_system_knockdown_dark.ppe` holds the darkness
  curve of 0.2.7 (= 100 %), added on its own id at the slider's strength (`level.set_pp_effector_factor`; the engine
  clamps the factor to 0..1 and drops an effect at ~0, so 0 % adds nothing). Both are cyclic, 12 s, started in the
  same frame. The dark effect is removed at the blackout (the engine fades it out); the blackout now starts from 0.17
  instead of 0.22. The world sound still pulses with the full curve. Applies from the next knockdown.
- 0.2.7: Identification UI really hidden while down: the game loads script files under lower-case names
  (`factionid_hud_mcm`), and the lookup `_G["factionID_hud_mcm"]` loaded a second, empty copy of the script (log:
  "loading script factionID_hud_mcm.script" right at the knockdown) whose `HUD` is nil, so the real window was never
  hidden. HUD windows are now looked up with `rawget` (loaded modules only, exact or lower-case name). Random wait for
  rescuers: "Wait for rescuers (s)" is replaced by "Wait for rescuers: shortest (s)" (default 30) and "longest (s)"
  (default 90), each knockdown picks a time in between (either order; both the same = fixed). New MCM slider "Pale
  screen while down (%)" (0-100, default 50): `revival_system_pale.ppe` (constant gray 1, built by
  `tools/build_revival_fx.py`) at that strength, fading in after the fall and out once the eyes are open.
- 0.2.6: "Always go down" is on by default. "Rescuers boost" is a checkbox (new id `rescuers_boost`, default on):
  on = twice the damage dealt and half taken (the old 0-300 % slider `rescuer_boost` is gone; its saved value is
  ignored). The HUD stays hidden on the black screen of a real death (`cleanup(true)` skips giving the HUD and input
  back; the next load gives them back, also input, which a load never resets: `g_bDisableAllInput`). The game's debug
  menu works while down (debug mode only): `level.disable_input()` stops key callbacks and all UI input, so the
  debug key's release (`on_before_key_release`, still sent by level_input) opens `ui_debug_launcher` here, and input
  is on while a script window is open (`GUI_on_show` / `GUI_on_hide`, `_GUIs`) and off again when all are closed.
- 0.2.5: New MCM options in the Rescue section: "Always go down" (default off) and "Wait for rescuers (s)" (10-300,
  step 10, default 60). With it on and nobody near who can help, you still go down; every enemy scan (2 s, the same
  nearby scan that already ran while down) looks for rescuers again with the usual rules, and a neutral's help roll
  is made once per stalker for the whole knockdown. Rescuers who come in time start the fight as usual (fight time
  limit and the calculated settle count from their arrival); nobody by the end of the wait = real death (outcome
  "nobody came" in the debug report; the test key wakes you up with a message instead). Every real death of the mod
  now fades the world sound to 0 during the blackout and keeps the screen black and the world and music volume at 0
  into the death; the modded exes' first-person death script (it fades the sound out from full volume) gets 0 from
  us while that death runs (`true_first_person_death.setSound` wrapped once, original kept). The volume factors are
  runtime only and come back on the next load or when the main menu opens.
- 0.2.4: The vanilla timed autosave ("Autosave every X min", `<name> - tempsave`) no longer saves while you are down:
  it saves through the console and skips the save block the mod already had for manual saves and quicksaves.
  `game_autosave_new.autosave` is wrapped (once, original kept) and waits another minute while the sequence runs; an
  overdue autosave happens after the wake-up. Correction to 0.2.3: measured, the screen is darker than 60 % for
  1.0 s after the fall (not 0.9 s); the curve is unchanged.
- 0.2.3: The first dark phase of the knockdown fade is shorter (Expand): the screen is darker than 60 % for about
  1.0 s after the head hits the ground (was about 2.1 s), peak 0.86; the rest of the pulse is unchanged. The world
  sound muffling follows the same curve.
- 0.2.2: Bleeding is fully stopped on waking: the bleeding setter subtracts the value from every part of every
  wound and G.A.M.M.A.'s wounds can be bigger than 1, so 0.2.1's value of 1 left some bleeding (and DOGMA's bleed
  overlay) after getting up; now 100. Hidden while down too: Identification UI (`factionID_hud_mcm.HUD`, never
  checks the HUD state) and the disguise suspicion meter (custom static `bar_disguise`). The knockdown fade pulse
  is smoother: fewer, wider swings (lid 0.10..0.88, the slide toward black around the impact takes 0.55 s instead
  of 0.25 s).
- 0.2.1: New MCM option "Rescuers boost (%)" (Rescue section, 0-300, step 25, default 100): rescuers deal
  1 + boost/100 times the damage and take 1 / (1 + boost/100) of it, in real and calculated fights (was a fixed x2).
  0 turns the boost off (no hit corrections at all).
- 0.2.0: Step 2, the fight (`revival_system_fight.script`). Fighters: the rescuers and every enemy nearby that is
  alive, online, not a story NPC and not invulnerable; a rescuer and an enemy fight when one is hostile to the other
  (companions fight every enemy). New MCM options: "Fight" (real, then calculated / calculated), "Real fight time
  limit" (was "Time on the ground"), "After a won fight" (always saved / luck roll) and "Luck chance". Real fight:
  the game's AI fights; every 500 ms the mod checks who is left; at the time limit the rest is calculated. Rescuers
  deal twice the damage and take half, also with G.A.M.M.A.'s ballistics, which applies stalker damage through
  health (the mod measures the health a hit took and doubles or halves it). Enemies that walk in join the fight.
  Calculated fight: rounds by stalker rank / mutant class (as the game's offline combat), rescuers x2 health and
  damage; losers are really killed by whoever hit them last, survivors keep their wounds; settled 2 s after the
  fall, while the screen is dark. You black out once the fight is over and you have been down at least 8 s
  (no enemies: 8 s). All rescuers dead or a failed luck roll: real death under the black screen (the first Ironman
  count of that death is taken back so it counts once); with the test key you wake up instead, with a message. The
  savior is picked again among the survivors. The debug report adds the fight result, enemies killed and rescuers
  lost. Fall camera: head on the ground at 1.0 s (crouching 0.78 s); getting up takes 10 s.
- 0.1.5: Camera a bit slower (Expand): the fall takes 1.25 s to the ground instead of 0.87 s (crouching 0.97 s
  instead of 0.67 s), with a slower bounce and settle; getting up after the blackout is 1.35x slower (wake-up
  animation 10.5 s instead of 9 s). The dark moment of the knockdown screen moved with the impact. The radiation bar
  of G.A.M.M.A. Minimalist HUD (bottom left) is hidden while down too: it shows itself on every update whatever
  the HUD state, so its window is hidden directly like the status icons (`HUD_WINDOWS` in the core script).
- 0.1.4: New fall camera. The game's own first-person death camera rides the ragdoll's head, so it can't be used
  on a living player; 0.1.4 copies its feel with camera animation files instead of the script-driven camera of
  0.1.0 - 0.1.3 (which slid slowly to the ground): a short flinch, the knees give way, a fall that gets faster until
  the head hits the ground on its right side with a small bounce, then lying still with slow breathing. The screen
  goes nearly black for a moment at the impact, then the half-conscious pulse starts. The wake-up file starts from
  the same lying pose (34 cm eye height, a bit higher than Sleep Animation's bed pose, for uneven ground). All
  camera files are built by `tools/build_revival_cam.py`. You now fall in the direction you were looking (0.1.3
  turned you toward the killer). Status icons are hidden while down: "G_FLAT's Status Icons Always Shown" kept them
  on screen, so their HUD window is hidden directly and shown again after waking. Heartbeat: G.A.M.M.A. Actor Damage
  Balancer's heartbeat comes first now (looped). Missing or stopped sounds are logged as errors; with "Debug log" on,
  the sound files, world volume and effects volume are logged at the start of every knockdown.
- 0.1.3: HUD hiding redone: `hud_draw` is no longer touched (in the modded exes it doesn't hide custom HUD
  elements, so 0.1.2 changed nothing). Instead Body Health System's HUD pieces are hidden by name while you are down
  (the engine skips hidden custom statics) and the news / messages window is hidden too; both come back when you
  wake up, only the ones the mod hid. Lying camera raised from 0.25 to 0.45 m above the higher of your feet and the
  nearest walkable ground point, and the head tilt reduced from 82 to 70 degrees: it clipped into the ground.
- 0.1.2: the whole HUD is hidden while you are down (console `hud_draw 0`, switched back on when you wake up, on a
  load or a level change, and only if it was on before), because Body Health System's HUD stayed on screen. The
  debug report now arrives after the HUD is back.
- 0.1.1: test fixes. Knockdown screen much lighter (0.1.0 was almost fully black, so the fall and lying camera
  could not be seen); still slides toward black once per 12 s. Heartbeat and ear ringing now use base GAMMA's own
  sounds (Perk-Based Artefacts heartbeat loop, Body Health System ringing): GAMMA silences the vanilla files, so 0.1.0
  played nothing. Body Health System limbs now set to half rounded down (head/torso 5 of 11, arms/legs 2 of 5) and
  saved where BHS keeps them; timed medicine healing cancelled. A death from bleeding, hunger etc. during an emission
  is no longer taken for the emission wave. Test key: works during an emission, and tells why nothing happened
  instead of always "nobody nearby"; the report shows spare Ironman lives. Fixed the rescuer scan flooding the log
  with "cannot access class member Alive" (it called alive() on items).
- 0.1.0: first test build (step 1 of 7). A death from a cause enabled in MCM, with a possible rescuer nearby, is cancelled: you fall to the ground half conscious (screen and sound fade in and out, heartbeat), can't be hurt, and enemies forget you. After "Time on the ground" you black out and wake up where you fell with 20% health, Body Health System limbs at half, radiation 0, psy health 100%. Never rescued: emission / psi storm deaths, the last Ironman life, a reviving artefact (Seraphim) on the belt. Saving is blocked while down. MCM: causes, search radius, neutral help chance, time on the ground, Ironman life cost, debug log + test key.
