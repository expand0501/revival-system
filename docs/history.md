# Revival System: history

Version notes, build progress, test runs and regression plans, moved from `CLAUDE.md` on 2026-12-08.
New entries: a dated section at the end. Read only when a task needs the past.

## Build progress
1. Death catch + knockdown: 0.1.0 tested by Expand 2026-11-17 (too dark, no sound, limbs 55-60 %, rescuer-scan log
   spam, test key blocked by emissions). Fixed in 0.1.1. 0.1.2 tested: test key in an emission works; HUD still
   shown (`hud_draw` doesn't hide custom statics), camera in the ground. 0.1.3: BHS HUD + messages hidden by name,
   camera raised. 0.1.3 tested: BHS HUD gone, status icon still shown, no sound, camera "not very nice" (asked to
   adapt the default death camera). 0.1.4 tested: camera "nice" but asked a bit slower, heartbeat works, one small HUD piece bottom left (Minimalist
   HUD radiation bar). 0.1.5: fall 1.25 s, getting up 1.35x slower, `HUD_WINDOWS` hides that bar too. 0.1.5 tested:
   all OK; Expand: fall 1 s, getting up 10 s (done in 0.2.0). Step 1 accepted 2026-11-17.
2. Fight: 0.2.0 (real + calculated, boost, kills, real death on a loss, luck roll). 0.2.1: boost is the MCM option
   "Rescuers boost" (Expand). 0.2.1 tested: bleeding effect stayed after waking, Identification UI and disguise meter
   shown while down, fade pulse wanted smoother. 0.2.2 fixes these. 0.2.2 tested: bleeding gone, fading smooth
   but the first dark phase too long (0.2.3: dark > 0.6 for 1.0 s instead of 2.1 s; Expand: "make it 1 s", it
   already is). Identification UI: Expand can't test it, moved on. Disguise meter shown in the 0.2.1 test without a
   disguise and with no disguise state in the save (Expand): the bar shows only while `gameplay_disguise` counts the
   player as disguised (**verified** in code) and our mod never changes community or the outfit slot (**verified**);
   cause **unknown**, hidden while down since 0.2.2 anyway. `<name> - tempsave` written while down = vanilla timed
   autosave (`game_autosave_new.script`, console save, not blocked by `on_before_save_input`): wrapped in 0.2.4.
   0.2.4 tested with the fight: "everything is working" (Expand). Step 2 accepted 2026-11-18.
   0.2.5 (Expand, before step 3): MCM "Always go down" + "Wait for rescuers"; real deaths fade to full black and
   silence (`true_first_person_death.setSound` wrapped while that death runs).
   0.2.6 (Expand): "Always go down" default on, "Rescuers boost" checkbox, debug menu while down, no HUD on the
   death screen. **verified** `level.disable_input()` (g_bDisableAllInput) blocks key callbacks and all level UI input
   (CLevel::IR_On*), `level_input.on_key_*` still runs first; a save load never resets it.
   0.2.6 tested: debug menu works; Identification UI still shown. **verified** (log) cause: script modules are
   loaded under lower-case names, `_G["factionID_hud_mcm"]` loaded a second empty copy. Fixed in 0.2.7 (`rawget`),
   plus random wait (shortest / longest) and the pale screen slider (Expand). The winning Identification UI in
   `v31.1 - radiation rework` is "Crooks Faction Identification UI" (not base GAMMA's 163-); WearableDevices can
   deactivate / re-create its HUD (`activate_hud` makes a new window), our tick hides a new one within 500 ms.
   0.2.7 tested 2026-11-19 with the test key: "nobody came in 12 s", then wake-up (a test never kills: by design).
   Identification UI hidden, pale screen, random wait and MCM texts all work (Expand, 2026-11-19).
   Expand: dark pulses "slightly less dark", then as an MCM slider: 0.2.8 "Knockdown darkness" (default 80 %;
   darkness in `revival_system_knockdown_dark.ppe` on its own id, factor = slider; blur stays in
   `revival_system_knockdown.ppe`). **verified** the engine clamps a pp factor to 0.0001..1 and drops the effect at
   ~0 (`PostprocessAnimator.cpp` `Process`).
3. Items + backpack: 0.3.0 (`revival_system_items.script`, MCM "Items": master switch + keep switches, the vanilla
   keep list as its own switch at Expand's request). 0.3.0 tested: "everything works" (Expand, 2026-11-20). Mags mods: all disabled in `G.A.M.M.A`,
   GAMMA.Mags.Reloaded-1.05 enabled in `v31.1 - radiation rework` (**verified** modlist); its own stash patch keeps
   `magazine_binder.is_carried_mag` items, we use the same check through `rawget`.
   0.3.1 (Expand, before step 4): MCM "Fall speed", one slider per cause (50-200 %). **verified** the modded exes'
   `level.add_cam_effector` has an 8-argument form (fov, hud, power, speed; `level_script.cpp`), the speed goes to
   `CObjectAnimator::Speed()`, the effector's lifetime stays the file length (fall file holds an hour, so fine).
   **unknown** whether every GAMMA 0.9.5 exe build has that overload (shallow mirror, no history): the call is
   pcall'ed once per knockdown, a failure plays normal speed and logs one error. Slower fall: knockdown ppe, sound
   pulse and CALC_AT start `seq.lag` ms later (time event `revival_system_fx`).
   0.3.1 tested: "everything works" (Expand, 2026-11-20).
4. Carry: 0.4.0 (`revival_system_carry.script`, `configs/misc/revival_system_bases.ltx`, MCM "Carry to a base" +
   "Carry speed"). Untested in game. Base owners in the ltx: **verified** from vanilla configs only for csky (Swamp),
   army (Agroprom institute, `agr_smart_terrain_1_6` base defense quest checks army), bandit base of Dark Valley
   (`val_smart_terrain_7_4` quest checks bandit), freedom (`mil_smart_terrain_7_7` quest); `mil_smart_terrain_2_4` is
   faction-controlled (default bandit), so its sleep spot has no fixed owner. The others (Rookie Village, Duty,
   Ecologists, Mercs, Monolith, Skadovsk, Yanov, Kovalsky's army in Pripyat) are **inference** from the game; unsure:
   `agr_sr_sleep_wagon` (stalker?), `agr_sr_sleep_tunnel`, `ds_farmhouse` (stalker, `ds2_domik_st` default stalker),
   `val_vagon` (bandit?), `gar_angar` (stalker?), `ros_vagon`, `pri_room27` (no owner). The live squad check at smart
   terrains within 60 m covers wrong guesses for hostile occupants, not for friendly owners listed wrong.
   **unknown** in game: a 1-frame flash of the world / HUD on the new level before the black screen; whether the
   savior's squad, teleported offline, is near when you wake (step 5 holds him).
   0.4.1 (Expand): same level first, secret sleep spots included, before any other level.
   0.4.0 tested (Expand had 0.4.0 installed, MCM text shows it): knocked down at the Bar, carried to
   `bar_actor_sleep_zone_id` 37 m away (smart `bar_visitors`), woke on the unreachable road at the Garbage exit.
   **verified** (log + code): the zone's object position was next to the player, its stored level vertex id was not:
   0.4.0 used `level.vertex_position(zone lvid)` unchecked (returns 0,0,0 for an invalid id, otherwise wherever that
   node is). 0.4.2: bases go to their nearest smart terrain, every node checked (`node_near`, within 8 m); the log
   line `carry: to ...` now has the zone position and the target.
   0.4.3 (Expand): he sets an exact wake-up point per sleep place himself: debug keys "Go to next sleep place" /
   "Set wake-up point here"; points in the save and as log lines `[RevivalSystem] wake point: ...`, to be
   copied into `[revival_system_wake_points]` of the ltx for release.
   0.5.0 (Expand, replaces the 0.4.3 keys before they were tested): sleep places in `revival_system_places.script`
   (ltx + DLTX shared lists + the player's file `<appdata>\revival_system\places.ltx`), owners "auto" = squads
   living within 60 m now (Expand's idea), map + position places for new maps. Editor = separate mod
   `mods\revival-system-sleep-place-editor` (own MCM entry, Expand chose it to keep the MCM paths).
   0.5.1: the editor's first test crashed on "Rename tab" (editor bug) and left `places.ltx` at 0 bytes; the list
   is now built as a whole before the file is opened.
   0.5.2: `c.to_pos ~= c.pos` in carry `resolve` compared two vectors (no `==` on engine vectors: Lua error), found
   after the editor crashed on the same kind of comparison.
   Editor 0.1.4 + main 0.5.2 tested 2026-11-20: no crashes (Expand). 0.5.3: Expand's wake-up points for 17 built-in
   places copied from his `places.ltx` into the ltx; `rad_sleep_room_id` named "Radar. Shelter" (my name choice,
   no named smart within 100 m); a player line equal to the built-in one is not "changed". Still without a point:
   agr wagon / tunnel, ds farmhouse, val abandoned house, gar dolg / angar, pri room27 (Expand has room27 off in his
   own file only). 0.5.4: room27 off by default (Expand). 0.5.5: new Bar point (Expand).
   0.6.0 (Expand's 18-point report on 0.5.5 + decisions above): built 2026-11-20, untested in game. Not done:
   wake-up points for `agr_sr_sleep_wagon_id`, `agr_sr_sleep_tunnel_id`, `ds_farmhouse_sleep_id`,
   `val_abandoned_house_sleep_id`, `gar_dolg_sleep_id`, `gar_angar_sleep_id` (Expand sets them with the editor; the
   Train Hangar teleport came from `gar_angar` having none). The editor lists them (vanilla sleep zones, `pda.script`)
   on their map tabs with a "sleep zone" point; Expand's `places.ltx` has points for the other 17 (Bar set off there).
   0.6.1: exposed with no rescuer left = real death; "Only if seen or heard" on by default.
   0.6.2: finishing (the nearest enemy stalker shoots the player the game's kill-wounded way). Untested.
   0.6.3: finishing after a lost fight with every rescuer dead (MCM `finish_lost`), mutants attack (MCM
   `finish_mutants`); Expand's points for the last six places copied into the ltx (every built-in place has one
   now except `pri_room27`, off by default; `val_abandoned_house_sleep_id` is the Dark Valley bandit base, the editor names it "Bandit Base"). Untested.
   0.6.4 (Expand): black screen over the calculated rest of a real fight (MCM `calc_black`), then back to the
   knockdown screen to see the savior come and kneel (with the `wounded_medkit` line) or the finishing. Untested.
   0.6.4 tested by Expand up to point 3.1 of the test list (2026-11-21): "Only if seen or heard" works. Reported: the
   savior arrived during the first dark moment and stood without kneeling (log not flushed, cause **unknown**; likely
   the 2.0 / 2.5 m mismatch), blackout fade too abrupt, news popups after waking, wants a thump. 0.6.5 fixes these,
   removes the quick window, copies his Causes values as defaults, adds "Notice radius". Next: test from point 3.2.
   0.6.6: quick revival chance over the knockdown's own limit (Expand's rule), MCM "Lowest quick revival chance".
   0.6.7: one "Time on the ground" replaces the wait times, fight limit and minimum time; run-out screen/sound effects.
   0.6.8: MCM "No hits time"; run-out effects from the fall on.
   0.6.9: debug lines in their own file `appdata\logs\revival_system.log` (`revival_system_log.script`).
   0.6.10: wrapping wake message (DXML static `revival_system_msg`); carried black phase waits for BHS's HUD rebuild.
   0.6.11: own kneel state (xAGNA), death reason line, PDA sounds muted while news hidden, hit marks off, Max preset,
   `wd_emptyhands` never stashed. Open: fall-speed camera call fails on Expand's exe (cause unknown, error now logged);
   PDA Notification Sounds should ask `aaa_revival_system.pda_muted()` for its own sounds (done in its 1.0.1).
   Fall speed: Modded Exes 2026.11.15 has no 8-argument `level.add_cam_effector` ("no matching overload").
   0.6.12: nobody to help + free enemies near = finished off after MCM "finish_delay" (Expand).
   0.6.13 (Expand rejected the delay and a "possible helper in range" rule): the free enemy comes at once; help found
   before his shot order calls him off and fights. `finish_delay` removed; fixed 0.6.12's nil `fin` in `wait_scan`.
   0.6.14: enemies blinded with `memory_remove_links(actor)` too (they kept firing 2-3 s at the selected enemy).
   Confirmed in game (Expand). 0.6.15: the finisher aims at `device().cam_pos`.
   0.6.16: re-blind every tick (the engine's 200 ms enemy-check cache), MCM `head_death` (BHS head 0 = instant
   silent death) and `hide_continue` (DXML on `ui\game_tutorials.xml`).
   0.6.17: `test_head()` for the console (`run_string`, needs `-dbg`; Expand's MO2 launches with it).
   0.6.18 (Expand): death screen shows only the reason: MCM `hide_game_over` (DXML drops `st_game_over`), every
   death without one of the 13 reasons (rescues off, revive artefact) says "You died." (`other`). Untested.
   0.6.19: Expand's reason texts (see CHANGELOG), psi storm split into `event_psi`. Untested.
   0.6.20: one reason per cause switched off in MCM (`cause_<cause>`), new head text. Untested.
   0.6.21: `cause_anomaly` = "You died of burns." (Expand). Untested.
   0.6.22: `cause_hunger` / `cause_thirst` reasons (detail value from `detect_cause`). Untested.
   0.6.23: `head_shot` reason when the last hit was a bullet. Untested.
   0.6.18-0.6.23: death screen texts (see CHANGELOG). 0.6.24 (Expand's 0.6.17 test): finisher no longer taken over
   by vanilla "meet" (merc stood holstered); a shot order that gives no shot plays the weapon's shot sound; death
   500 ms after the shot so it's heard; "Knockdown darkness" default 50 and also scales the run-out dimming.
   **verified** the engine's `manager:action(id)` returns the NEXT action for a missing id (lower_bound, no
   equality check, problem_solver_inline.h): only add preconditions to actions of loaded schemes.
   0.6.25: DXML text match fixed (GAME OVER / Press Space really hidden).
   0.6.26 (Expand): slow blinks every 3-5 s replace the 12 s darkness loop (`revival_system_blink.ppe`, `BLINK` in the
   core, `lid_at` must match `BLINK_*` in `tools/build_revival_fx.py`); darker / paler / quieter steps while the eyes
   are shut; heartbeat beat by beat with a growing gap (ADB file), `HEART_MAX` 20 (**verified** the engine clamps the
   final gain to 1); finished off = 0.2 s fade (`revival_system_death.ppe`), death reason 0.2 s later. Untested.
   `revival_system_knockdown_dark.ppe` is no longer used (still in `src`, ask Expand before deleting).
   0.6.27 (Expand): blinks 2x slower (1.0 / 0.6 / 1.6 s) and 2x rarer (every 6-10 s). Untested.
   0.6.27 test (2026-11-22): three finishers in a row "made no progress" (action 89), plain death. 0.6.28: **verified**
   vanilla `post_combat_idle` keeps `property_enemy` true 20-25 s after an enemy is lost; `end_post_combat` sets its
   `post_combat_wait.timer` to 0 for the finisher and the savior. Untested.
   0.6.32: calculated fight only between fighters in contact; debug log of rescuer deaths (see CHANGELOG). Untested.
   0.6.33: debug log covers every companion (Expand: one died, unexplained, while another NPC rescued him). Logs fine in game.
   0.6.34: savior without contact runs during the real fight (`aft.early_run`), see CHANGELOG. Untested.
   0.6.35: finishing shot from `bullet_on_init`; black (`aft.shot_pp`) at the shot, death 500 ms later. Untested.
   0.6.36: mutant finishing plays its attack sound (`fin.bite_sound`), black with it, death after it. Untested.
   0.6.38: black layer on death screens too (tracers are drawn over .ppe black), see CHANGELOG. Untested.
   0.6.39: black layer on the blackout and the calculation too, linear `revival_system_calc.ppe`. Untested.
   0.6.40: shot log (`revival_system_shots.script`, debug only) to find why enemies shoot at the downed player once
   they see his companion (Expand, 0.6.33 test: 22:28 knockdown, cause **unknown**, no "still targeted" line). Untested.
   **verified** (source mirror; Expand saw the marks) with runtime god mode `CActor::Hit` still runs
   `CEntityAlive::Hit` with power 0: blood wallmarks appear. Expand's `AnomalyDX11AVX.exe` (2026-11-22) is not the
   mirror's code (no `set_visible_enemy_bias` in it): engine findings are inference for his game.
   0.6.41: rescuer's name in the message; savior placed next to the player before the wake-up (`aft.place_savior`,
   `revival_system_carry.place_savior`, help mode "stay"), squadless saviors carried too. Untested.
   0.6.42: every rescuer dead after the fight = lost (`aft.rescuers_lost`). Untested.
   0.6.43: the finisher waits for his line with `active_sound_count` (`set_sound_play` returns nil for NPC themes; see
   0.6.44). Untested. 0.6.44: the savior's wait in `aft.kneel_over` the same way (`heal_snd` removed). Untested.
   0.6.45: hostile rescuers (Expand: no truce; they fight, the calculation settles them too, winner rescues):
   `rivals` / `rival_contact` / `rival_of` / `free_rescuer` in the fight script, `aft.takeover`, `aft.reopen_fight`,
   `aft.log_run` in the core. Friendlies must never enter `seq.enemies`.
   First automatic run (2026-11-24 00:55, `tools\autotest`, Expand's MCM values: no-hits time 3 s): takeover of a wounded
   savior works, rivals settled by the calculation work (the real fight between rivals was never reached), a free third
   rescuer came, alone finishing works, 19 rescues in a row with save + load between them work. Open, **verified** in the
   log: (1) 00:58:42 "no enemy is in contact: no fight", within 3 s the savior met the enemy, fought him (29 m away),
   "did not arrive in time": the player woke up without a savior (older than 0.6.45; `aft.reopen_fight` only handles
   rivals). (2) 01:00:27 bloodsucker finisher had picked the player (33 x YES) but stayed 6-8 m away for 8 s: plain
   death (cause **unknown**). (3) 00:59:31 three monolith_4 counted as killed within 2.7 s with one novice rescuer
   (cause **unknown**, the runner logs killers now).
   Second run (01:27, default MCM values): **verified** real: `third` (free rescuer, no waiting), `rivals_calc`,
   `takeover`, `rescue`, `alone`. (1) again in `late_enemy` (2 of 2). (2) boars too (5 m): every logged mutant finishing
   that began 5 m or farther away failed (10 of 10, also the snorks of 2026-11-22), all 3 that began at 1-3 m worked.
   (3) not the mod: all three had themselves as killer, 1 s after the knockdown (cause **unknown**; not the Monolith suicide
   grenade Expand named: `xr_wounded.script`, Modular Tweaks, needs a wounded one within 1.5 m of the player who sees him,
   they stood at 19-20 m). (4) new,
   `rivals` 01:28:43: both rivals survived the calculation, 17432 down (health 0.14); the savior 17772 kept the wounded
   rival as his enemy for 24 s (`rival_contact` is false for a wounded one, so `rival_of` gave nil) and died in an
   anomaly; "is gone" (`update_help`) then chose the wounded 17432 (`pick_savior` without the free filter): stuck 8 s.
   `saveload`: "HUD hidden" was the runner's fault (UIIntroScreen open after a load).
   0.6.46 fixes (1), (2), (4): `enemy_of` + `aft.reopen_fight(now, who, id)`, `ignore_wounded` /
   `drop_wounded`, `pick_savior(..., "up")`, `f.aom` in `fin.update_mutant`. Mutants: `best_enemy` (CEnemyManager) is not
   what they attack, `get_enemy` (EnemyMan, from EnemyMemory: feel 50 m, sight, hit memory 200-350 m) is. Attack-on-move
   mutants (`monster_state_attack_on_run_inline.h`) never stand still at the player. No Lua hit callback for the player
   in god mode (`Actor.cpp CActor::Hit`), so a strike can't be detected by its hit. Boars also have `panic_threshold`
   0.3-0.5 (panic if they judge the player too strong): **unknown** whether that matters here.
   Third run (10:48, 0.6.46): 8 of 11 PASS. Mutant finishing works (boars, bloodsucker, 1 run each). "the fight is open
   again" was never reached: `late_enemy` passed without a late enemy. FAIL: `rivals`, `saveload` (savior in danger,
   action 188113; AlifeTactics' `at_danger` replaces xr_danger in `Claude Test`), `rivals_calc` (savior just killed by the
   calculation); after that 17444 "not placed (wounded or fighting)", **unknown** why. The runner's HUD check after a load
   was not reached.
   0.6.47 / 0.6.48 (same code): `revival_system_help.ignore_danger` (only `start_help` turns it on; off on arrival, in
   `clear` / `set_target`; Expand OKed the run only, grenades excepted: kneeling and early run still yield to danger),
   `F.lost` in `pick_savior`.
   Fourth run (11:09, 0.6.48): 10 PASS, `third` UNCLEAR (rival A died early, nobody had to be skipped), 0 FAIL. 7 of 7 runs
   arrived, danger false throughout. Not proven: that the veto decided anything (not logged; best_danger was nil or
   type 2 / 4), the dead savior fix (the calculation killed the other one), the reopened fight (`late_enemy` again without
   a late enemy).
   Fifth run (11:21, 0.6.48, five scenarios x 3): 13 PASS, `rivals_calc` FAIL 2 of 3, third / rivals / late_enemy /
   saveload 3 of 3. **verified**: both FAILs = the only survivor had health 0.15 after the calculation (`MIN_HEALTH` 0.1)
   and lay wounded ("wounded_heavy"; threshold 30 % in Modular Tweaks, 20 % vanilla): no replacement, 8 s, then woken up without a savior, "not placed
   (wounded or fighting)". Older than 0.6.47 (its log lines: run 10:50 not placed probably the same, **inference**). Open:
   11:26:52 savior 14989 stood at 3.0 m in state run 3 s after arriving (cause **unknown**; danger wins again after arrival).
   0.6.49: `MIN_HEALTH_R` 0.35 for rescuers in `apply_result` (Expand's OK). Run 11:46, `rivals_calc` x 5: 4 PASS, 1 FAIL.
   **verified**: no survivor wounded, 3 of 5 at exactly 0.35 (floor applied). FAIL 11:49:50: savior 17772 stood 8 m away for
   8 s with no enemy, wound or danger, action 197120 (ours), state run: he was sent and did not move, cause **unknown**.
   `move_to` sends the destination only once per action run (`self.vid`).
   0.6.50: `revival_system_help.resend` after 2 s without progress, debug log of his path. Run 11:55, 11 scenarios +
   `rivals_calc` x 5: 14 PASS, 2 FAIL. 0.6.46's "the fight is open again" reached for the first time, twice, both then arrived
   (12:00:24 enemy, 12:06:48 rival). Dead savior fix (0.6.47): **verified** 11:48, 11:57, 12:05: the knockdown savior was
   killed by the calculation, the other one was picked. FAIL 1 = runner ("B did not come online alive"). FAIL 2 12:06:01 =
   the 0.6.49 standstill again: **verified** target movement type 2 (stand) with script state "run", 8 s, resend useless
   (destination right, path not complete). So the state manager never set "run"; which of its steps holds it (weapon
   strapping lock?) **unknown**. In normal runs it is 0 / 0 (walk) for ~3 s, so the resend fires there too (7 runs) and
   says nothing.
   0.6.51: `run_drawn` (state "rush") when the target movement type is stand, weapon state logged. Run 12:24,
   `rivals_calc` x 12: 10 PASS, 2 FAIL, both the standstill (12:25:46, 12:32:02). **verified**: "rush" did not help, and the
   weapon does not lock him (state 0, unstrapped, not going to be strapped; the log prints nil for false there). So the
   weapon guess of 0.6.51 is refuted. **verified** (code, vanilla `state_mgr.script`): the manager is also locked by
   `st.state_mgr.combat` / `.alife` (`eva_state_mgr_locked_external`) and by `is_body_turning()`. combat / alife are only
   cleared inside the idle evaluators. **inference**: one of them stays true from the fight, so nothing sets "run".
   0.6.52: resend, "rush" and weapon log removed; `lock_text` (log), `unlock` (clears the two flags).
   Run 0.6.52 (2026-11-24 12:49, `Claude Test`, `rivals_calc` x15): 11 PASS, 3 FAIL, 1 UNCLEAR, 0 Lua errors.
   - 12:54:19 and 12:55:47 standstill. **verified** (log): combat false, alife false, turning false, flags never cleared:
     the flags hypothesis is refuted, `unlock` does nothing and can go. State manager step 4, later 72: only in these two
     runs (normal: 1, 2, 11). **verified** (`state_mgr_goap.script`): 4 = locked_animation, 72 = animation_stop, and
     movement_run needs animation_locked false and animation_none_now true. So he is in a script animation that must end
     first. **unknown**: which animation, and why its end takes 8 s. Not the health floor: standstills had 0.35, 0.50
     and 0.68, and most saviors with 0.35 ran fine.
     0.6.53: `unlock` removed, `lock_text` also logs `sm.animation.states`, `sm.animstate.states`,
     `animation_count()` and the logic section; the state before the run is logged in `start_help`. A possible fix is vanilla's own clear (`act_state_mgr_to_idle`: `clear_animations`, then
     `animation:set_state(nil, true)`); it needs Expand's OK, and the name first.
     Run 0.6.53 (2026-11-24 13:28, `Claude Test`, `rivals_calc` x15): 15 PASS, 0 Lua errors, no standstill (about 1 in 7
     to 1 in 5 before, so 0 of 15 can be chance; nothing in 0.6.53 should have fixed it). Baseline for comparison: in all
     15 "before the run" lines animation and animstate were nil -> nil, marker nil, played 0, logic section nil. Several
     of them had combat or alife true at that moment and ran fine.
     Run 0.6.53 (2026-11-24 14:07, `Claude Test`, `rivals_calc` x30): 28 PASS, 2 FAIL, 0 Lua errors, 5 fights reopened.
     **verified** (log): both standing saviors had started a script animation before the run, which went on under our
     "run": 14:14:11 savior 15243 state search_corpse (animation nil -> search_corpse, marker 1 = in, played 1), 14:18:58
     savior 17787 state threat_danger (nil -> bloodsucker_search, marker 1). Until its "in" part ends (4-8 s) step 4 locks
     him, then step 72 plays the "out" part: longer than the 8 s without progress. Where the states come from
     (**verified**, vanilla): search_corpse = `xr_corpse_detection` (looting), threat_danger = `xr_danger` (AlifeTactics'
     `at_danger` in `Claude Test`). In all 48 other starts of a run
     (0.6.53) nothing was set, and none of those saviors stood still. **inference**: the
     earlier standstills are the same; the danger veto (0.6.47) ends "danger" but not the animation it had started.
     0.6.54 (Expand's OK): `stop_animation` in `action_revival_help:initialize` (only while
     `no_danger`, mode "help"; not our kneeling): vanilla's `act_state_mgr_to_idle` sequence. In initialize and not in
     `start_help`, because the NPC's previous action still runs there and would set its state again.
     Run 0.6.54 (2026-11-24 14:57, `Claude Test`, `rivals_calc` x30): 30 PASS, 0 Lua errors, no "stands for" line.
     **verified** (log): the fix acted twice: 15:08:00 savior 16656 (`bloodsucker_search`, marker 1) and 15:14:54 savior
     16342 (`pickup_crouch`, item pickup, marker 1); movement went from 2 to 1 in the same second, they arrived 3 s later
     and knelt. `search_corpse` did not come up.
     Three odd cases, all PASS, causes **unknown**: 15:00:26 savior 16649 in state raid, 5.6 m away 3 s after arriving
     (placed next to the player at the wake-up); 15:09:24 savior 16347 still in state run, 2.5 m away 3 s after arriving
     (**inference**: on the edge of ARRIVE 2.5 m); 15:20:34 savior 16317 "not placed (wounded or fighting)" at the
     wake-up although he knelt with health 1.00 before it.
     Run 0.6.54 (2026-11-24 15:28, `Claude Test`, all 11 scenarios): 10 PASS, `third` UNCLEAR (the fights ended together,
     nobody had to be skipped), 0 Lua errors; no savior was in an animation in this run.
     Run 0.6.54 (2026-11-24 15:57, `Claude Test`, `third` x5): 3 PASS (C came while A and B fought), 2 UNCLEAR (the
     situation did not come up), 0 Lua errors; every savior who arrived knelt. 15:58:37: "fights another rescuer, 15270
     takes over" worked.
     Feature tests of 0.6.54 (2026-11-24 16:12-17:05, `Claude Test`, 39 new scenarios, each with its last verdict): 37 PASS,
     `cause_hunger` FAIL, `carry_same` UNCLEAR (no usable sleep place on the save's level). PASS = all 10 death causes except
     hunger, cause off, mod off, nobody, neutrals 0 / 100 %, waiting time out, emission, psi storm, head destroyed (on / off),
     the 6 failed-rescue death reasons (`alone_finished`, `finished`, `mutant`, `lost`, `luck`, `alone`), finishing by
     mutants off, companion, seen / heard, search radius, calculated fight, quick revival + cooldown + off, items to a stash,
     protection while down and the wake-up state, save load while down, revive artefact (left to it).
     **Bug, verified** (engine source + log): `actor.satiety` always reads 1.0: `CEntityCondition::GetSatiety() const` is not
     overridden by `CActorCondition::GetSatiety()` (no const), so `detect_cause` never returns "hunger" from satiety (thirst
     is separate). At the knockdown the condition object gave 0.00, `actor.satiety` 1.00. Fixed in 0.6.55
     (`satiety_of`: `actor:cast_Actor():conditions():GetSatiety()`, as GAMMA's own scripts read it); run in game: `cause_hunger`, `cause_bleeding`, `cause_other`, `cause_stalker` PASS.
     A load right after a real death broke 3 of 3 times on this exe today: twice Ledge Grabbing - Demonized line 244 (`db.actor`
     nil in `on_loading_screen_key_prompt`), once a hang while the runner skipped that callback (so maybe caused by that).
     One load after a death worked 2026-11-24 01:35. Once it happened with Revival System off in MCM (`disabled`). Cause
     **unknown**: real-death scenarios run last or alone in a launch.
     0.6.56: phantoms ignored (`revival_system_fight.is_phantom`, by squad section `*_phantom_x`; details: CHANGELOG). **inference**:
     the carry's base check (`revival_system_carry.scan`) never meets them: `scripted_target` "actor", so in no smart's list.
     In the frame between xcvb's release (`unregister_member`) and going offline one looks like a squadless mutant; accepted.
     The automatic launch must use PowerShell (`tools/autotest/README.md`).
     0.6.58 (runs and details: CHANGELOG; 0.6.57 = same, not delivered). The three odd cases of 2026-11-24, **inference**: "raid" = danger after the
     arrival (AlifeTactics), fixed by the longer veto; "run" at 2.5 / 3.0 m = measured just inside by the core, just outside by the
     scheme, fixed (`arrived`); 15:20:34 = a rival as `best_enemy` at the wake-up, now logged apart. Load after a real death:
     **verified** cause, the runner's own `load` under the game over screen (`reference/notes.md`, "Saves"); not our mod.
     0.6.58: the real cause is named also with rescues off / the revive artefact ("You died." only for "other").
     0.6.59: the run limit doesn't stop a savior who is still coming closer (`run_gain`, `run_more`; details: CHANGELOG).
     0.6.59: exact kneeling spot, 1.2 m to the camera (Expand's choice after 1.4 / 1.3), measured 1.23-1.25; 0.7.1: 0.05 closer, `SPOT` 1.12, measured 1.19. The camera lies about 0.45 m
     above the player's feet, but 0.6-0.65 m above the savior's on a slope: the height counts. AlifeTactics: `end_maneuver`
     (**inference** cause, see CHANGELOG and `reference/notes.md`; the end itself was not seen in game).
   - 13:02:29 (handled in 0.6.57: rescue lost) savior 15270 wounded at health 0.29 (below 30 %) with nobody to replace him: the limit noted for 0.6.49
     (bleeding after the calculation, or already lower before it; **unknown** which).
   Shots at the body (0.6.40 log 2026-11-23): **verified** no YES answer, no shooter had the player as `best_enemy`, all
   blinded; at 23:18 bullets 4-8 deg off the player, 9-25 deg off their target (the savior). **inference** cause: the
   engine's `CStalkerActionCombatBase::fire` only needs the head within `ai_aim_fire_angle` (22.5 deg in Expand's
   user.ltx) of the target, `memory_remove_links` leaves the aim frozen on the player (`CSightAction::remove_links`)
   and small turns are slow (`ai_aim_min_speed` 0.24 rad/s). 23:21 was different: player on the line to the savior.
   Damage impossible (god mode). Savior 50199 (23:22): see 0.6.45.
5. Wake-up at base: 0.6.60 (savior about 2 m in front, exactly 1.8 m since 0.7.1, `in_front` / `beside_actor` in the carry script, tested automatically, see
   CHANGELOG; untested by Expand; a carry to another level is not automated: it writes the autosave). 
   0.7.2 (Expand): place = nearest by route through the transitions, base preferred within 30 % (0.7.3; carry script `measure`, `best_place`).
   Expand's own `places.ltx` has the Bar off.
6. Dialog + debt: 0.7.0 (`revival_system_dialog.script`; values and flow: CHANGELOG; untested by Expand). Why it is built this way:
   - Start dialog of the savior (`set_start_dialog` + `run_talk_dialog`), because DXML can't add topics to simulation NPCs
     (`dxml_core` skips `character_desc_general.xml`, **verified**). The debt is paid in a second start dialog (`revival_system_debt`),
     set again by the task's status functor whenever he comes online; normal topics follow it.
   - Dialog file registered with DLTX (`mod_system_revival_system.ltx`: `![dialogs]` `>files = ...`).
   - The debt check is the task manager's own (status functor every 0.5-1 s), no polling of ours; debts in `m_data.revival_system_debts` (v1).
   - `pay_*` scenarios open the real dialog, then call the phrases' functions; `click*` wait for real answers (number keys, sent by
     Claude with computer use; the game's mouse cursor is relative and can't be aimed). `pay_level`: `-Isolated` only.
   - 0.7.1: the reason in the story = `aft.why` (core, at the knockdown) + `reason` (dialog); `why_*` scenarios check the text. 0.8.5 (Expand): stalkers only the general
     line, no names; `mutant_f` = feminine Russian names.
   - Known: a paid debt counts as a completed task (statistics, toolkit progress). Uninstalling with an open debt leaves a task without its section.
7. MCM completion: 0.8.0 (Expand): sliders `base_more`, `kneel_dist`, `wake_dist` (`set_options` in carry / help), two hints. Untested in game.
   Left fixed: the rest of the constants. 0.8.1 (Expand): `wake_health`, `limb_health`, tab `screen`; 0.8.2: `limb_other`; 0.8.3: `pay_cancel`, `LAB_WAY`, `aft.patch_limbs`; 0.8.4: `aft.drop_stored_loss`. Untested in game.

   Runs 2026-11-25 20:46-20:58 (0.8.2, `-Isolated`): `no_route` (Truck Cemetery -> Rostok, the runner's FAIL = its own check, the carry worked),
   `lab_carry` from Agroprom Underground PASS x2 (agr_army_sleep_id, 1288 m). X-18 UNCLEAR x2: two lurkers (ids 7548 / 7549, no squad, not
   removable with `alife_release_id`, never reach or attack: **inference** caged) count as enemies 5 m away, the calculated fight kills the rescuer.
   **inference**: the way out of a lab is too long (leg to the entrance = game graph points: underground levels lie far off on the global map).
   **verified** callback order: `FS_FileSet` is sorted by name (`LocatorAPI_defs.h`), `on_game_start` runs in that order, `make_callback` in
   registration order (installed exe and mirror), so aaa_ < grok_actor_damage_balancer < zzz_player_injuries.

8. Carry journey: 0.9.7 (Expand): red bar = `condition()` in the road script, empty exactly at the death; fades. 0.9.6 (Expand): survival rolled on the way (one hidden number against F ^ part of the way), a won fight costs 10 game min. 0.9.0 (Expand, 2026-11-26): The Long Road Ahead built in for the carry only (author's permission). Expand's choices: calculated
   ambushes, lost fight = death; costs time only; watch only (no skip key). Claude's choices: 14 s, 75 m, 2 fights, sneak 40 % / 85 %, map fitted to
   the way (not scrolled; scrolled since 0.9.5), no sounds (added in 0.9.1). Nothing of it is saved. Run automatically (0.9.3-0.9.6, see CHANGELOG), untested by Expand. 0.9.2 (Expand): roads moved onto the AI mesh (`revival_system_grid.script`, generated), distance on foot (`revival_system_paths.script`, A* under the
   black screen; algorithm tested with lupa outside the game). 0.9.1 (Expand): TLRA's roads used as they are (9 of
   about 160 points outside the levels, 14 of 78 off the AI mesh on 4 levels: looks only, plus where ambushes are looked for); sounds; time by distance and speed; lab exit.

9. 0.9.10 (Expand, after the big test of 0.9.9): waiting penalty (`wait_factor`, MCM `wait_loss`), red bar starts at the chance (`j.B0`),
   `face_savior` at the wake-up, wagon / Radar points (Radar off), `limb_bone` (`aft.limb_of`, `L.fix`). FOMOD (Expand's OK): main files stay in
   `src/gamedata` (the MO2 link `Revival System (Claude live)` points there), option `src/01 Full limb fix` (`revival_system_limb_fix.script`, sets
   BHS's local `last_damaged_hitbox` with the debug library). Brain Scorcher maps (Zaton, Jupiter, Pripyat, Red Forest, Limansk, Radar,
   Chernobyl, Generators) are tested later, with the Scorcher off (Expand).

10. 0.9.11 (Expand): quick revival opens the dialog too (story + thanks, free; savior stays where he knelt). Debt surcharge by goodwill
    (`debt_markup` in the dialog script, MCM `pay_interest`): 0 at the top goodwill limit, max at the goodwill where his `general_goodwill` would
    turn hostile. The existing price factor (x0.75-1.25 = 1 - goodwill / 6000) stays. 0.9.12: presets set it (25 / 50 / 100 %).

## Version

2.1.0 (2027-01-02): release, the code of 2.1.0-test2.

2.1.0-test2 (2027-01-01): the death screen names the one who refused ("Danya Carp left you to die."), only when nobody came by the end of the time. Offline test with both death screens. Run `20270102-014803` (`Claude Test`, Quark, live link): `refusal` PASS, black death screen with his name seen on a screenshot; "Black screen on death" off: offline only.

2.1.0-test1 (2027-01-01): own faction helps more often, whoever refuses says a line (`docs/rules.md`). One review: 1 finding (the line stayed on screen after giving up), reproduced offline and fixed.
Runs on the code before the build (`Claude Test`, Quark, live link, save `claude_test`):
`20270101-185507`: `refusal` FAIL, the test's fault: "Custom balance" was off, so the preset's 50 % counted and not the 0 set by the test, and the village loners always help a loner.
`20270101-185905`: `refusal` PASS (Clear Sky, 7 m: "Just relax, we'll all end up there.", sent to his sound player, text at the bottom center for 4 s by screenshot, one line, real death), `own_always` PASS (a loner helps with the strangers' chance at 0).
Not played: the other voices, a disguise, a refuser in a fight, the chances of Bandits, Renegades, Mercs and Freedom (offline tests). Nobody has listened to the voice.

2.0.2-test1 (2027-01-01): findings 1 to 10 and decisions 1 to 3 of the full review of that day, findings of the review of the 2.0.1 changes.
Runs on the code before the build (`Claude Test`, Quark, live link, save `claude_test`):
`20270101-171336` `cause_radiation` PASS; `sound_shock` PASS, trace: 0.100 for 2.3 s, one rise to 1.000 at 5.5 s, then ours (0.587), no jumps.
`20270101-170913` before it proved nothing: `g_god on` in `claude_test.ltx` keeps every hit from the scripts; the runner now switches it off for its hit.
`20270101-171641` showed the launcher fix without effect: a second check, `IsAmmo`, doesn't know launcher grenades; removed, offline test added. Its gun and that of
`20270101-172112` (plain Groza) has a removable launcher that was off: wrong setup. `20270101-172628` (Groza with a fixed launcher): `items` PASS, grenades stay; stopped after it.
`road_map`: never reached the map, the runner found no place near the save's spot (mended, not run since). So one heartbeat on the map: offline test only.

2.0.1 (2026-12-30): decisions 2 to 6 of the full review. One review: 3 findings, all reproduced offline and fixed.
Run `20261230-222719` (`Claude Test`, Quark, live link, save `claude_test`): `pay_hud` and `pay_enemy` are reported as FAIL, but only for the error line "stored health loss: no
condition update"; the runner puts that text only over a PASS, so all their own checks passed. Log: talk opened 20 s late with the HUD off, refusal -50 and savior not hostile; debt 1
void 4 s after it was made, no goodwill loss. The error line is the test setting `g_god on` in `claude_test.ltx`: with god mode the engine skips the condition
update (`ActorCondition.cpp:219`). Not a mod bug; the runner now ignores this line while god mode is on (not run since).

2.0.1-test3 (2026-12-30): a sitting savior gets up at once (cause: run `20261230-205626` below). One review: no finding in the mod, one in the test (fixed).
Runs on the code before the build (`Claude Test`, Quark, live link, save `claude_test`): `20261230-211622` nothing tested, both setups wrong.
`20261230-211934`: `fix_detour` PASS: 22 m away, 85 m walked, 27 s without getting closer, arrived 40.9 s after the fall; the rule before test2 would have given
him up after 8.2 s. `fix_sit` PASS, but weak: `sit_ass` was only requested (marker nil, no animation playing), the mod ended it and he ran after 1.4 s. A savior
already on the ground (marker 3, as in `20261230-205626`) was not played with the fix; the scenario now asks for a playing animation.
Run `20261230-213758` on the built 2.0.1-test3: `fix_sit` UNCLEAR, test setup: the sitting animation set by the runner was dropped at once (played 0), he never sat. The mod
ended the pending `sit_ass` again and he arrived 6.6 s after the fall. Still open: one who really sits; skipped (Expand). If it comes up again: an open game (live link), with a stalker who sits by himself.

2.0.1-test2 (2026-12-30): the savior's run. The way to a spot can lead past the player and back (about 8 s; logged runs of 2026-12-25 14:32, 12-29 15:57,
12-30 13:12 and 13:13), but only a straight line was measured; and a savior who knelt about 3 m away was never counted (12 of 13 logged runs at node 59902).
Run `20261230-134702` (`Claude Test`, Quark, live link): the wounded savior was replaced, the second one arrived after 4 s and knelt, the player woke up. The runner
said FAIL "savior not in view" (153 deg): a fault of the check, the log line is written in the same frame as `face_savior`'s turn, and `direction()` follows later
(xray-monolith `script_game_object2.cpp:433`). The detour itself did not come up.
Run `20261230-135347` on the built 2.0.1-test2 with the corrected check: `fix_kneel` PASS (first savior wounded, second one arrived after 4 s, quick revival by him). Again no detour.
Detour played on purpose (new scenario `fix_detour`, same build and profile): `20261230-205626` FAIL, no detour: the savior was sitting with his PDA (animstate `sit_ass`) and stood
at state manager step 62 for about 17 s; given up after 8 s, another one came. `stop_animation` ends an animation, not an animstate (open since 0.6.54). `20261230-210032` FAIL (sitting kept
off by the runner): 9 m away, 107 m to walk; the rule before test2 would have given him up after 8.0 s (24 m away), test2 let him go on for 43 s (106 m walked), then the 30 s
limit past his time replaced him 6 m from the player; the next one came 67 s after the fall. The detour rule works; an arrival after a detour is not shown yet (the scenario now looks for ways under 80 m).

2.0.1-test1 (2026-12-30): fixes for the 18 findings of the full review. Three launches, profile `Claude Test`, save `claude_test`, Quark, live link:
- `20261230-125021`: nothing tested, both scenarios set up wrongly.
- `20261230-125410`: knocked down by a psy death, then the runner stopped: Quark has no `level.is_input_captured`. The fix for finding 1 called it on every tick,
  so no rescue would have gone on there; now it is tested first (offline test "an engine without level.is_input_captured").
- `20261230-131054`: `fix_psy` PASS (one death event, awake, thirst 5640, satiety 0.25, quest package kept, compass back; the input part not checked on Quark; psy
  scene flag not proven, Psy Stress Remake clears it itself). `fix_kneel` FAIL: the wounded savior no longer counts and another one took over (finding 10 acts), but he
  ran past the player and was 4 m away at his time limit; the player woke up all the same. Cause: a detour of the path, see `CLAUDE.md`, "Open items".
- Not played: `fix_road` and the other fixes.

1.7.4 (2026-12-06): severe thirst wins over low satiety if both can drain health (fixed tie-break, shared Hunger and
Thirst MCM settings). A rescue drink invokes the thirst module once using the selected item's section, including
companion and virtual aid. Verify thirst-only, hunger-only and mixed falls, both revival paths, one use spent, and a
missing drink falling back to the normal rescue. Verify a returned stash with a depleted transmitter and a
charged spare, including a saved theft; next theft should use the spare. The place editor keeps the last complete
list in places.ltx.bak; inject a close failure and verify recovery of the previous list. Fall speed hints now describe
the normal-speed fallback. Check these scenarios in game only with launch approval.

1.7.3 (2026-12-06): Energy Drink, UCC Cold Brew Coffee and Tea "The Beak" join Beard's Tea and the existing waters in the fixed thirst-aid list. To check in game, carry one eligible drink and trigger a thirst knockdown with a companion nearby. The rescue should select that drink and consume one use. A knockdown caused by something else does not exercise this list.

1.7.2 (2026-12-05): fixes for Seraphim, road arrival and survival odds, and stolen backpack buy-back. LuaJIT 2.0 compiled all 28 shipped scripts and passed 21 focused checks with mocked engine objects. In-game regression results (isolated `claude_test` at Truck Cemetery, profile `Test Profile`, 1.7.2 live link, Quark 1.5.2 on modded exes 2026.11.21):
- Run `20261205-004321`: 6 PASS, 1 UNCLEAR, 0 FAIL. Seraphim restored health after both strike and firearm damage. The second lethal event at 9.648 s reached the normal rescue callback. Ironman recorded 0 handler calls, 0 file deaths and 0 in-memory deaths for the artefact revival. A normal road carry and the initial 0% case passed. `road_carrier_gone` was inconclusive because the release helper left the squadless NPC alive.
- Run `20261205-004917`: 6 PASS, 0 FAIL. With two backpacks on one thief, only the transmitting stash was returned, for one 7000 RU charge. Removing the quoted stash caused a failure reply and zero charge. Ordinary buy-back, the no-beacon option, the saved negotiated price and thief's offer, and theft after save/load all passed.
- Run `20261205-005640`: 3 PASS, 0 FAIL. The sole carrier died while offline and the rescue ended before travel. The living offline carrier reached travel and was present at wake-up. An exact 0% chance with a forced 0.05% draw resulted in death with reason `luck`.
- No Revival System Lua failures or fatal crashes. The expected cleanup warning after leaving the second-hit scenario was logged. The host MCM settings hash matched its pre-test backup. The base profile `G.A.M.M.A` had the mod disabled and was not run.

Regression setup:
- Seraphim: trigger it with a lethal Actor Damage Balancer hit, then cause another lethal event after recovery. Expect the artefact to handle the original hit and the second event to follow normal rescue and Ironman rules. If the artefact never triggers, the run is inconclusive.
- Road: with ambushes controlled, check the last carrier dead or gone, alive offline, and replaced by another living carrier. Confirm the terminal outcome and whether travel runs. Test effective 0%, a positive chance below 0.1%, and 100% with forced rolls. Check a delayed road against its final chance. Put player deaths last or use isolated runs.
- Buy-back: give two stashes to one thief, with only the second beacon sending and buy-back without a beacon off. Verify the price and returned stash ID. Remove the box after the quote and verify no charge. Repeat a successful payment and verify one charge. Check a negotiated quote after save and load. A missing thief or offer makes the scenario inconclusive.

In `mod.json` (1.7.1, 2026-12-03: `HUD_WINDOWS` back (status icons, Minimalist HUD radiation bar, Identification UI hidden by name while down; Expand, after seeing Identification UI in the 1.7.0 run); death reason on the black screen 0.8 s after it starts, 0.2 s fade-in (Expand); run 20261203-223532 (`Claude Test`): 8 of 8 PASS incl. new `hud_windows`, reason 0.81 s after the death, 0 Lua errors; not tested by Expand. 1.7.0, 2026-12-03: code review: head-death fix (BHS limbs copied before BHS resets them), defaults only in `DEFAULTS` (MCM defs from it, values typed once), one calculated fight `simulate` (rescue + road), shared price / teardown / death-screen / savior helpers; then review items 6-15: bullet-only finisher shot, straight map bar, simpler carry destination, `tick()` stages, old editor addon support removed, `limb_bone` hint, shared helpers in `revival_system_log`, cached BHS static group; Ironman last life blocks the rescue only with "Revival costs a life" on; run automatically 2026-12-03 in profile `Claude Test` (runs 20261203-214130 .. -221110 + reruns, see CHANGELOG): every scenario PASS after runner fixes, 0 Lua errors; not tested by Expand. 1.6.0, 2026-12-03: B6 Ironman count taken over from `gamemode_ironman`, no save file writes; untested. 1.5.0, 2026-12-03: B5 HUD callbacks, `HUD_WINDOWS` removed; run 20261203-180211 (profile `Claude Test`, live link): 9 of 9 PASS incl. `hud_events`, 0 Lua errors. 1.4.0, 2026-12-03: core split into six `revival_system_*` parts, no gameplay change, not built yet; run 20261203-173444 (profile `Claude Test`, live link): 13 of 13 regression scenarios PASS, 0 Lua errors. 1.3.1 built 2026-12-03: load-order split (`zzz_revival_system.script`), autosave via `ResetTimeEvent`, Seraphim through ADB's hit path; run automatically in profile `Claude Test` (runs 20261203-150619, -152421, -154012, -154436, -155213, -160651, see CHANGELOG; all 1.3.1 scenarios PASS, 0 Lua errors; base GAMMA profile `G.A.M.M.A` with the installed zip: runs -164218, -165656, -170222, 10 of 10 PASS), not yet tested by Expand. 1.0.1 built 2026-12-02: wake-end crash fix (ZoneBench, deferred `finish()`), "Give up" key + hint, see CHANGELOG; Run automatically 2026-12-02 02:40 (run 20261202-023952, profile `Claude Test`, save `claude_test`, live link = 1.0.1 code, Modded Exes 2026.11.21): 7 PASS, 0 FAIL, 0 UNCLEAR, 0 Lua errors. `wake_end` (rescue ends through the camera callback, no fallback), `giveup_hold` (hint "G", still down 1 s into the hold, give-up 2.06 s after the press, reason gave_up), `giveup_press`, `giveup_short` (let go after 1 s: nothing, then "alone"), `giveup_off` (unbound: no hint, key does nothing), `giveup_nohint`, `giveup_test` (test knockdown wakes up). Screenshot: hint at the bottom centre at 1920x1080. Not tested: the ZoneBench engine itself, 4:3, a press during the blackout.; 1.0.0 = first public release 2026-11-26; `versionFiles` lists the readmes, both scripts, the text xml files and `tools/strings.py`).

## Moved from CLAUDE.md (2026-12-18)

- Old names: the 1.3.x module tables are gone since 1.4.0 split the core into six parts. `aft.*` / `GU.*` / `fin.*`
  names above now live as plain functions (e.g. `aft.kneel_over` -> `revival_system_rescue.kneel_over`,
  `fin.update_mutant` -> local in `revival_system_finish`, `aft.fx` -> `revival_system_fx.blink_event`, `aft.why` ->
  core `why_of`). `revival_system_fx`, `_hud`, `_limbs`, `_saves`, `_finish`, `_rescue` date from 1.4.0.
- Design: the MCM revive mode / luck roll was replaced in 0.6.0 by a survival chance per cause. The player was first
  laid on a sleeping bag (dropped 2026-11-25). The rescuer stayed until the dialog ended; until the wake-up ends since
  0.6.60. Ironman: a free rescue on the last life with the cost on was tried and reverted on 2026-12-03.
- Modder's review B4-B7 (Expand, 2026-12-03): B5 HUD callbacks done (1.5.0). B6 Ironman: keep MCM "Revival costs a
  life", vanilla's count taken over (1.6.0; Seraphim and deaths another mod cancelled are not counted). B7 payment: no
  change (the player's own money never enters the price; the current formula stays). B4 savior walk fallback: skipped
  (Expand).
- Code review 2026-12-03: every item done in 1.7.0 (Expand approved 1-5 and 13 first, then "do everything" for 6-15;
  12: keep MCM `limb_bone` and the FOMOD "Full limb fix", the hint notes the overlap). Left on purpose: the road's
  `valid` / `hostile` copies of the carry's (ten lines, a cross-module dependency would cost more), the two progress
  trackers of the savior's run (they measure different things). 1.7.0 tests: run 2026-12-03, all PASS (CHANGELOG).
- Done 2026-11-26: README.md, LICENSE, public repository `expand0501/revival-system`, release v1.0.0.
