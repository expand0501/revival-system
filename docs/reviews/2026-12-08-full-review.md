# Revival System 1.7.5 — full code review (2026-12-08)

Mod: `mods\revival-system`, version 1.7.5, commit `6d236a2` (untracked: `docs/discord_section7_en.md`, `docs/discord_section7_ru.md`;
no script changes uncommitted). Read-only review: nothing was changed, built or launched.
Profiles: active MO2 profile `Claude Test`; Expand's build `v38 - ATMOS`. Evidence labels: **verified** (read in source),
**inference** (follows from source, not seen in game), **unknown** (needs a measurement or a test).

Reviewed in two sessions. Session 1: `aaa_revival_system`, `revival_system_fx`, `_saves`, `_limbs`, `_items` (findings 1-5
below, carried over unchanged). Session 2 (this one): `revival_system_fight`, `_rescue`, `_road`, `_carry`, `_help`,
`_dialog`, `_finish`, `_hud`, `_stash`, `_editor`, `_places`, `_theft`, `_mcm`, `_buyback`, `_beacon`, `_shots`, `_paths`,
`_meds`, `_log`, `modxml_revival_system`, `zzz_revival_system`, `01 Full limb fix\...\revival_system_limb_fix`.

## Findings by severity

### Medium

**1. Empty stash box left behind when the box never comes online** (session 1, unchanged)
- Where: `revival_system_items.step()`.
- Trigger: the backpack box does not come online within 5 s.
- Consequence: the items stay on the player (fine), but the empty box, its map spot and its `revival_system_stash`
  record stay. Theft and buy-back can then act on an empty box (a thief "steals" nothing, a buy-back price is
  asked for an empty bag).
- Evidence: verified (source).
- Fix: on that path release the box (`alife_release`), remove its map spot and drop the stash record.

**2. SleepAnimationImSleep conflicts** (session 1, unchanged; compat patch pending Expand's OK)
- Where: SleepAnimationImSleep's `ui_sleep_dialog.script` / `zz_sleep_bed.script` against a knockdown during or after a sleep.
- Consequence: console `snd_volume_eff` / `snd_volume_music` left at 0, the bed path drives the camera every frame
  (`zz_sleep_bed.update`), `xr_effects.enable_ui` gives input back while down, a console save while down,
  `actor_is_sleeping` left set.
- Evidence: inference (from its scripts, not tested in game).
- Fix: the proposed compatibility patch.

**3. Hardcore Saves: sleep save checkpoint mid-knockdown** (session 1, unchanged)
- Hardcore Saves itself is compatible: the save-block messages overlap, the autosave hold still works, the carry's
  level-change save is written by the engine, and the carry state is read at load before archiving (inference).
- Risk: a sleep (SleepAnimationImSleep) interrupted by a knockdown still runs `ui_sleep_dialog.dream_callback2`, whose
  `save ... - sleep` Hardcore Saves may allow as a checkpoint in the middle of a knockdown.
- Evidence: inference. Fixed by the same compatibility patch as 2 (cancel the sleep's save while `aaa_revival_system`
  is active).

**4. News window can stay off screen for the rest of the session after a same-map load** (new)
- Where: `aaa_revival_system.script:1144-1153` (news hold after waking) with `revival_system_hud.script:199-208`
  (`hide_extras` moves the messages window to x = 5000) and `:224-234` (`show_news` needs `news_pos`);
  `aaa_revival_system.script:1798-1808` (`actor_on_net_destroy` only cleans up while `seq` runs).
- Trigger: MCM "Hide news after waking" > 0 (default 10 s) and the player loads a save of the same map within that
  time after a wake-up (a quickload right after a rescue). Saving is blocked then, loading is not.
- Consequence: `seq` is already nil, so `actor_on_net_destroy` restores nothing; the scripts restart, so
  `hidden_news` / `news_pos` are lost and `actor_on_first_update` (`hud.news_hidden()` = false) restores nothing.
  A same-map load keeps the HUD (the finding behind `modxml_revival_system.ready()`, 0.6.30), so the messages window
  stays at x = 5000: no PDA news on screen until a level change rebuilds the HUD. The next knockdown can't fix it
  either (`hide_extras` sees x >= 2500 and keeps no `news_pos`).
- Evidence: inference (code path verified; that the messages window survives a same-map load is inferred from the
  0.6.30 finding about the HUD).
- Fix (small): in `actor_on_net_destroy`, after the `changing_level` return, call `hud.show_news()` when
  `hud.news_hidden()` and remove the `revival_system_news` / `show` time event. Safer still: `show_news` puts the
  window back to its xml position when `news_pos` is missing but the window is at x >= 2500.
- Check: wake up after a rescue, quickload the same map within 10 s, send yourself a PDA message.
  Inconclusive: a load of another map (HUD rebuilt).

### Low

**5. A dropped stolen stash keeps its old level name** (new)
- Where: `revival_system_theft.script:229-277` (`drop`) updates `rec.x/y/z` but not `rec.lvl`; only `give_back`
  (`:425`) sets it. `steal` (`:148`) copies `rec.lvl` into `st.olvl` for the "stash gone" line (`check_gone`, `:367-385`).
- Trigger: a grudge savior steals the box from any level (`savior_of`: any level), or a thief walks to another level
  (`follow` moves the box after him), and he dies or vanishes there, so `drop` leaves the box on that level. Later the
  box is stolen a second time without a beacon.
- Consequence: `st.olvl` is the first level while `st.ox/oz` are the new coordinates: the "your stash is gone" PDA
  line fires at the wrong spot or never. Cosmetic. (Related design point, not a bug: after a drop the decay keeps the
  first spot's level type, ground, cover and anomalies.)
- Evidence: verified (source).
- Fix: in `drop`, set `rec.lvl` from the drop vertex: `alife():level_name(game_graph():vertex(gv):level_id())`.

**6. Way-on-foot search has no expansion limit** (new; performance, unknown)
- Where: `revival_system_paths.script:67-136` (`search`), called per leg from `revival_system_carry.on_foot` and, through
  `best_place(..., real)`, for every candidate that could still be the nearest.
- Consequence: A* over a whole level grid (8 m cells; up to ~60 000 cells on the biggest maps) in Lua, several times
  per carry. Runs once per carry under the black screen and results are cached (KEEP = 400), so the worst case is a
  hitch at the blackout, not lasting cost.
- Evidence: unknown (no timing). Measure the `pick()` time on the largest grid map before changing anything; if it is
  over ~100 ms, cap the expansions and fall back to the straight line.
- Status: capped at 20 000 cells in 1.9.4; measured 2026-12-18: 4-13 ms on the biggest maps, worst case ~20 ms
  (`docs/notes.md`, "Way-on-foot search time"). Closed.

### Nits

**7. Stale comment above `die()`** (session 1, unchanged): `aaa_revival_system.script` ~line 997 still describes the
pre-1.6.0 Ironman correction; since 1.6.0 `saves.before_real_death()` counts once. Fix: rewrite the comment.

**8. Debug wrapper stays installed** (new): `revival_system_shots.script:155-168` wraps `xr_combat_ignore.is_enemy` at
the first debug knockdown and keeps it for the session (one `if S` per call, a very hot function). Acceptable for a
debug-only path; to be exact, install it only while `S` is set or leave a comment that this is accepted.

**9. Docs and headers** (new): mod `CLAUDE.md` "Files" doesn't list `revival_system_dialog`, `_stash`, `_theft`,
`_buyback`, `_beacon`, `_shots`, `_log`, `modxml_revival_system` or the "Full limb fix" script. Script headers mix
versions: `_theft`, `_buyback`, `_beacon` say "1.1.0", `_meds`, `_stash`, `_places` carry none, the rest "1.7.5".

## Compatibility (session 1, unchanged)

- **Sleeping Ironman** (wins `gamemode_ironman.script` in `v38 - ATMOS`): compatible, verified. Its local
  `actor_on_before_death` is an upvalue of `on_game_start`, so `take_over_count` works; same in-memory `ironman` table.
- **Hardcore Saves**: compatible apart from finding 3.
- **SleepAnimationImSleep**: finding 2; compatibility patch pending.

## Checked and found sound (session 2)

- Monkey-patches: `trade_manager.update` (beacon: original kept, all results returned, patched once),
  `xr_sound.set_sound_play` / `utils_obj.play_sound` (HUD PDA mute: guard flag, all arguments and results),
  `xr_combat_ignore.is_enemy` (shots, debug only), BHS `actor_on_hit_callback` (limb fix: `recieved_damage` looks it up
  through the module on every call, so the replaced field is used; DOGMA fix and missing upvalue detected).
- Dynamic callbacks are unregistered on every end: real fight hit/death callbacks (`fight.end_real`), danger override
  (`help.ignore_danger`), bullet hook (`finish.unhook_shot`), give-up / debug-menu keys (`hud`), shot log (`shots.stop`).
  A load restarts the scripts, so none survives a load.
- Stale objects: ids resolved again with `alive` / section / name checks everywhere (debts: `se:name()`, thieves and
  saviors: `character_name`, stash boxes: section + position). The NPC start dialog that debts and buy-backs set is
  not saved by the engine (`CAI_PhraseDialogManager`), so nothing sticks after a load.
- Save data: debts, stash records, beacon marks, editor "Go to" — plain tables with a version field, missing keys handled.
- Per-frame work: only the road map window (while it is shown) and the stash's cover rays (20 per frame, ~5 frames,
  approved). Everything else is on the 500 ms knockdown tick or throttled (theft 5 s, beacon 30 s); the help scheme's
  evaluator is one comparison for every NPC that isn't the target.
- `game_graph():nearest_vertex` returns nil for an unknown map (engine `game_graph_script.cpp`), and the pcall fallback
  covers exes without it.
- MCM: every option id maps to its tab in the core's `TAB` (unlisted ids default to "rescue", which matches).
- No dead code: `dialog.debts_open` and `places.map_known` are used by the autotest scripts; `help.*_generic_scheme`
  and `add_to_binder` are engine scheme entry points.

## Recommended order of work

1. Compatibility patch for SleepAnimationImSleep (findings 2 and 3), once Expand approves the design.
2. Finding 1 (empty box on the items timeout path): an ownership hole that theft and buy-back can act on.
3. Finding 4 (news window after a same-map load): a few lines in `actor_on_net_destroy`.
4. Finding 5 (`rec.lvl` on drop): one line.
5. Nits 7-9 with the next version's doc pass.
6. Finding 6 only if a measurement shows a hitch.

## Not covered

- No in-game test, no package (ZIP / FOMOD) check, no MO2 winner check beyond the files named above.
- `revival_system_grid.script` (generated) not read; configs, XML dialogs (`dialogs_revival_system.xml`), string files
  and the `.ppe` / `.anm` assets not reviewed.
- Base GAMMA / `gamma-dev2` checked only for the functions the reviewed scripts patch (BHS `actor_on_hit_callback`).
- Findings 4 and 6 need the checks named there; finding 2's conflicts were not reproduced in game.
