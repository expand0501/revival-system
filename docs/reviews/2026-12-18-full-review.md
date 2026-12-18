# Revival System 1.9.0 — full code review (2026-12-18)

Mod: `mods\revival-system`, version 1.9.0, commit `f7fdae1`, no uncommitted script changes. Read-only review: nothing
changed, built or launched. Skipped on request: `revival_system_grid.script` (generated). MO2 profiles: none checked;
no new override or monkey-patch since the 2026-12-08 review, and the engine calls added in 1.9.0 were checked in
`reference\repos\xray-monolith-baseline` instead.
Labels: **verified** (read in source), **inference** (follows from source, not seen in game), **unknown**.

Method: the diff since the last review (`6d236a2..f7fdae1`, 1.7.6-1.9.0) and `revival_system_zones.script` were read
here; three read-only passes went over every other script (core + fx/hud/limbs/saves/mcm; rescue/fight/finish/help/
shots/zones/meds; carry/road/paths/items/stash/theft/buyback/beacon/dialog/places/editor/modxml). Every finding below
was checked against the source; rejected claims are listed at the end.

## Findings

Status (2026-12-18, Expand: "Fix as 1.9.1"): findings 1-6 **fixed in 1.9.1** (3b accepted, noted in the
zones header; 5 fixed with a pcall around `start_sequence` + `cleanup`, not by moving the tick). 1.9.4 (Expand's
choices): 7 → MCM `rescue/reopen_time` (20 s); 8 → BHS checked once; 9 → left as it is (comment); 10 → the whole place
recorded again after a drop; 11 → a grown debt keeps every stash.

### Medium

**1. Real fight: a rescuer that goes offline counts as dead, and the fight is lost — fixed 1.9.1**
- Where: [revival_system_rescue.script:236-238](../../src/gamedata/scripts/revival_system_rescue.script#L236)
  (`if r == 0 then end_fight(false)`), with `revival_system_fight.status()` counting only online objects.
- Trigger: MCM "Only if seen or heard" picks rescuers up to 150 m away; the only rescuers are far or running and cross
  the online switch distance during the real fight.
- Consequence: outcome "lost": the enemies come to finish the player or he dies, while his rescuer is alive offline.
  The later paths already handle this (`offline_alive`, `:443`, used by `rescuers_lost` / `rescuers_wounded`); this
  check doesn't.
- Evidence: inference (code path verified; how often a rescuer actually leaves the online radius depends on the
  profile's switch distance).
- Fix: `if r == 0 and not offline_alive(seq.rescuers) then end_fight(false)`; with an offline rescuer left, go to the
  calculation (`calc_rest`) instead.
- Check: debug knockdown with a single rescuer placed ~140 m away; log should show the calculation, not "lost".

### Low

**2. Items timeout path can release a box that already holds items — fixed 1.9.1** (side effect of the 1.7.6 fix of the last
review's finding 1)
- Where: [revival_system_items.script:137-150](../../src/gamedata/scripts/revival_system_items.script#L137).
- Trigger: the box was online, some items were moved, then `level.object_by_id(j.box_id)` returns nil for more than
  5 s after `t0` (box gone offline or destroyed mid-move).
- Consequence: `alife_release(se)` removes the box and the items already in it. Rare: the player lies still next to
  the box and the carry waits for `busy()`.
- Evidence: inference (no `j.moved == 0` guard; the comment says "never came online").
- Fix: release only when `j.moved == 0`; otherwise keep the box, its spot and record, and just end the job.

**3. Quiet anomalies: two edge cases of `restore()` — fixed 1.9.1** (new in 1.9.0)
- Where: [revival_system_zones.script:63-83](../../src/gamedata/scripts/revival_system_zones.script#L63).
- a) A listed zone that is offline (or whose id now holds another section) when `stop()` runs is dropped from the
  list while still disabled: no save entry, no MCM button can fix it. The comment accepts this (`shortcut`); the
  carry calls `stop()` before moving the player, so the trigger is unlikely.
- b) A zone another mod switches off during the knockdown (Dynamic Anomalies at an emission, a quest) is switched on
  at the wake-up: `not zone:is_enabled_anomaly()` can't tell who switched it off.
- Evidence: inference (code verified; engine `ZoneDisable` / `ZoneEnable` just switch the state,
  `CustomZone.cpp:1365-1373`).
- Fix (cheap): for a) keep the entry when the zone is offline on the current level (`keep[#keep+1] = q` when
  `level.object_by_id` is nil but `alife_object(q.id)` still has `q.sec`). For b) nothing without another mod's API;
  accept and note it in the header.

**4. Carry way and minutes end at the sleep zone, not at the wake-up point — fixed 1.9.1**
- Where: [revival_system_carry.script:431-442](../../src/gamedata/scripts/revival_system_carry.script#L431)
  (`best_place`: `real(c)` before `usable(c)`), `way_to` `:382` (`c.to_pos or c.pos`), kept at `:535` ("not computed
  again").
- Consequence: `resolve()` (inside `usable`) sets `c.to_pos` only after the way is measured, so the map's end point
  and the carry minutes use the zone position: off by up to `NEAR_SMART` (60 m) or the zone-to-hand-set-point
  distance. Cosmetic / a few minutes of game time.
- Evidence: verified.
- Fix: in `way_to` use `c.to_pos or c.exact or c.pos`, or call `resolve` before `real`.

**5. `start_sequence` disables input before the tick exists — fixed 1.9.1**
- Where: [aaa_revival_system.script:1511-1563](../../src/gamedata/scripts/aaa_revival_system.script#L1511):
  `level.disable_input()`, `show_indicators(false)`, HUD hidden, then `zones.start` (1.9.0), fall camera, sounds,
  `rescue.begin_fight`, and only then `CreateTimeEvent("revival_system_tick", ...)`.
- Consequence: a Lua error in any of those calls leaves `seq` set, input off and no tick; `actor_on_before_death`
  errors before `flags.ret_value` is set. No concrete erroring call was found, so this is robustness only.
- Evidence: inference.
- Fix: create the tick right after `set_seq` (the tick already tolerates the first stage), so `tick` -> `cleanup`
  can still end a broken start.

**6. Ambush at the very end of the way: division by zero in the survival rate — fixed 1.9.1**
- Where: [revival_system_road.script:354](../../src/gamedata/scripts/revival_system_road.script#L354)
  (`/ (1 - j.d / j.len)`).
- Trigger: an ambush with `j.d == j.len` (a squad whose projection clamps to the last point but is outside
  `close_to(last, ...)`) and a lost-time fight that lowers the chance.
- Consequence: `j.rate = inf`; masked later by `j.d >= j.len and j.F`, but inf/NaN can reach the bar or the roll.
- Evidence: inference (whether `close_to(last)` always excludes such squads was not traced).
- Fix: `max(1e-3, 1 - j.d / j.len)`.

**7. Reopened fight goes straight to the calculation** (question for Expand, may be intended)
- Where: `reopen_fight` [revival_system_rescue.script:565-578](../../src/gamedata/scripts/revival_system_rescue.script#L565)
  resets `t_fight` only; `update_fight` `:247` ends the real fight when `now - seq.t_start >= seq.t_limit`.
- Consequence: after the savior's run (up to 60 s) the reopened real fight is usually past the ground-time limit and
  is calculated on the next tick (with its black screen if `calc_black` > 0).
- Evidence: verified (code); whether "time on the ground" should cap the reopened fight is a design question.

### Nits

8. `hud.hide_extras` without Body Health System looks up ~100 custom statics every 0.5 s while down
   ([revival_system_hud.script:184-197](../../src/gamedata/scripts/revival_system_hud.script#L184)): remember "no BHS
   statics" once per knockdown.
9. `adb_hit_depth` is incremented without a pcall around `boost()`
   ([aaa_revival_system.script:1982-1987](../../src/gamedata/scripts/aaa_revival_system.script#L1982)); a throw in GAMMA's
   damage balancer leaves it > 0 until the next load. Harmless alone (the death block also needs `seraphim_health`).
10. Stash decay keeps the first site's level type, cover and anomalies after a theft drop (`theft.drop`); already noted
    as a design point in the last review. Recomputing at least `ltype` on drop would be cheap.
11. `add_debt` keeps one box per rescuer (`r.box = d.box or r.box`): a second debt with the same NPC forgets the
    first stash for the grudge theft. Probably fine; say so in a comment.

## Previous review (2026-12-08) — status

| # | Finding | Status |
|---|---|---|
| 1 | Empty box when it never comes online | fixed 1.7.6 (but see finding 2) |
| 2, 3 | SleepAnimationImSleep / Hardcore Saves sleep checkpoint | mitigated 1.7.7: no rescue while `actor_is_sleeping` |
| 4 | News window off screen after a same-map load | fixed 1.7.6 (offset move + `restore_stray_news`) |
| 5 | Dropped stash keeps old level name | fixed 1.7.6 |
| 6 | Path search without expansion limit | open (needs a timing) |
| 7 | Stale comment above `die()` | fixed |
| 8 | Debug `is_enemy` wrapper stays | accepted, comment added |
| 9 | Docs / headers | fixed (CLAUDE.md lists every script; headers 1.9.0 except `_theft`/`_buyback`/`_beacon`, 1.1.0 on purpose?) |

## New code 1.7.6-1.9.0: checked and sound

- `pay_to`: `actor:transfer_money` + `news_manager.relocate_money` (the 1.7.9 crash fix) — one transfer, news only.
- `death_black` off (1.8.0): `clear_death` in all three death paths; `reason_later(key, true)` skips the black layer in
  both events; the finisher's shot skips `f.black`.
- Finisher 1.7.8: `fin_wait` fully removed (no reader left); `hold_until` defaults to 0; stuck checks treat the hold as
  progress, so no false "stuck" during `see_at`.
- Zones: engine methods exist in the baseline exes (`script_game_object_script3.cpp:403-405`, `SAFE_WRAP`);
  `iterate_nearest` callback returns false (no early stop); method check with a one-time error; particles via pcall;
  save data plain with version; `stop()` on every end (cleanup, same-level carry, first update); MCM button refuses
  while down.
- News hold: `actor_on_net_destroy` restores the window and removes the `show` event.

## Rejected claims (checked, not defects)

- "Ironman `vanilla_count()` called without its `(who_id, flags)`": vanilla's handler takes no arguments
  (`reference\anomaly-1.5.3\scripts\gamemode_ironman.script:101`).
- "Debt dialog text gets the actor as first argument": the engine passes (FirstSpeaker, SecondSpeaker), and for a
  start dialog the NPC's manager initiates it, so the NPC is first (`PhraseDialog.cpp:172-173`, `UITalkWnd.cpp:92`).
- "Failed `ChangeLevel` leaves a dead state": no failing path found; speculative.

## Recommended order

1. Finding 1 (offline rescuer = lost fight).
2. Finding 2 (one guard) and finding 3a (keep offline zones listed).
3. Findings 4, 6 (one line each), 5 (move the tick creation).
4. Decide finding 7 (design).
5. Nits with the next doc pass; previous finding 6 only after a timing.

## Not covered

- No in-game test, no ZIP / FOMOD check, no MO2 winner check.
- `revival_system_grid.script`, configs, XML, strings and assets not reviewed.
- The order of `npc_hit_pre` / `npc_hit_post` against grok's balancer (real-fight boost) not re-checked.
