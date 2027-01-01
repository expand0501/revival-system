# Revival System by Expand

Goal: when the player is "killed", nearby companions / friendlies / neutrals can rescue them, carry them to a base
and revive them there, for a price. Built step by step (see "Build progress"); this file holds the design.

## Design (Expand's decisions, 2026-11-17)

### Trigger
- Only deaths from causes enabled in MCM. Cause = tracked from the last hit before death (hit type + who).
- Deaths caused by an emission / psi storm: never rescued. A death while sleeping (info `actor_is_sleeping`): never rescued (Expand 2026-12-08: SleepAnimationImSleep can't be interrupted). Other causes while an emission / psi storm is running:
  rescued as usual (if the cause is enabled and everything else fits).
- Rescuers: companions (always), friendlies, neutrals (MCM chance; own faction more often, 2.1.0: `own_chance`, `docs/rules.md`). Friendlies / neutrals only fight enemies that
  are hostile to them too; companions always fight. No rescuer in range → real death.
- No Azazel mode support. No xrRazom support for now.
- Target (Expand, 2026-11-26, 0.9.16): Anomaly 1.5.3 + modded exes; G.A.M.M.A. not required. Stock 1.5.3 exes are not supported (DLTX registers the dialog file, DXML + `CScriptXmlInit:NodeExist` the messages). GAMMA integrations stay optional (runtime checks). One medicine list for both games: sections missing in the game are skipped, no FOMOD choice.

### Knockdown and fight
- Player falls to the ground, eyes half open, drifting in and out of consciousness (screen and sound fade in/out),
  so the fight can still be seen or heard.
- MCM fight mode:
  1. Calculated: instant, scored by stalker rank / gear / mutant class (adapt `sim_offline_combat.script`).
  2. Real fight for up to N seconds (MCM), then the calculated resolution for whatever is left. A check every
     500 ms while the real fight runs is approved (Expand, 2026-11-17).
- Rescuers secretly get +100% HP and +100% damage (MCM "Rescuers boost", default 100 %) while fighting for the player (real fight: through hit callbacks;
  calculated: power multiplier). Removed afterwards.
- No killer (bleeding, hunger, thirst ...) → no fight, straight to the carry.
- All rescuers die → real death.
- While knocked down the player takes no damage and enemies treat them as dead.
- Survival chance per cause (`docs/notes.md`, "0.6.0 decisions").

### Carry and wake-up
- Carried (off screen: teleport + game time forward by distance) to the nearest base that is neutral/friendly to
  both the player and the rescuer. No base qualifies, or underground lab → fallback to a safe spot.
- Brain Scorcher still on → never carried to a base / safe spot on the levels it blocks.
- No sleeping bag: the wake-up points are set by hand (Expand 2026-11-25). The rescuer stands about 1.8 m in front of
  the player, looking at him, and stays put until the wake-up ends.
- Brain Scorcher rule only; the Miracle Machine is ignored (Yantar bases always allowed).
- Fade in from black + blur, wake-up camera animation taken from Sleep Animation (credit its author), then the rescuer
  stands in front of the player and the dialog opens.
- After waking: main HP 20% (MCM), radiation 0, psy health 100%. Body Health System limbs hurt by the knockdown at half (MCM), all
  others as they were at the knockdown x MCM `limb_other`, without temporary health; rounded up (0.8.1 / 0.8.2, Expand).

### Dialog and payment
- Dialog with lines filled in by script: what happened, cause, whom they killed.
- The dialog always opens (0.9.14, Expand). MCM "Ask for payment" (`pay_dialog`) off or "Cancel all debts" on: story and
  thanks only, nothing asked.
- During that talk the camera turns to the savior's face (0.9.15, MCM `talk_look`), unless Dynamic Dialog UI tracks the NPC.
- Companions ask nothing. Friendlies, and neutrals more, ask payment from: faction relation, fight difficulty (kill
  count, stalker rank / mutant class), drag distance.
- Player options: pay / take a debt task with a timer (2 to 7 days) / refuse (goodwill loss with that faction). The balance preset
  scales price, goodwill loss, debt time and surcharge.
- The debt is paid to the rescuer (he keeps a map marker). Rescuer dies → debt task cancelled, no penalty.
- Debt timer runs out unpaid: only a goodwill loss with that faction, bigger than for refusing (scaled by preset).
  No hostility, no bounty hunters.
- 2.0.1 (Expand): no goodwill loss goes past the point just before hostile (`lose_goodwill`; since 2.0.2 also threats and unpaid debts). A creditor who becomes an enemy (his real attitude) cancels the debt; far away
  this is checked only at the deadline. A hidden HUD doesn't block the talk; its 15 s stand still while a window or scope is open, he fights or the
  player talks with somebody else, 2 min at most (`WAIT_MAX`).
- 2.0.1 (Expand): no quick revival while an emission or psi storm runs (the carry ends it). Waking up on the spot anyway: it goes on and can kill.
- 2.0.1 (Expand): no rescue for a fighter in the Bar arena (`in_arena`). Scripted deaths stay rescued.

### Items
- Kept on the player: slotted items, quest items, ammo for equipped guns, mags in the rig (Mags Redux integration),
  meds, food.
- Everything else: into a placeable backpack at the knockdown spot, snapped to the nearest AI node (always reachable
  ground), marked on the map as a stash.

### Ironman
- MCM: does a revival cost an Ironman life (vanilla spare lives: new-game loadout + granted over time).
- Last life (Expand, 2026-12-03, 1.7.0): with "Revival costs a life" on, no revival (real death: no spare life to pay with); with it off the free revival works on the last life too. Fallback without the taken-over count: the last life always blocks (vanilla has deleted the saves already).

## Files (log tag `[RevivalSystem]`)
- `src/gamedata/scripts/aaa_revival_system.script`: core (death catch, cause, knockdown sequence `seq`, carry start,
  wake-up, callbacks, save/load, MCM defaults table `DEFAULTS`, public functions). Early file name on purpose (runs
  before GAMMA's damage balancer). The core owns `seq` and hands every new value to the parts' `set_seq`; in its
  `on_game_start` it calls each part's `bind(core)` with `{cfg, DEFAULTS, FAILED, die, start_blackout,
  cooldown_active}`. Parts never call each other at load time. Old `aft.*` / `GU.*` / `fin.*` names in the history:
  `docs/history.md`, "Moved from CLAUDE.md (2026-12-18)".
- `src/gamedata/scripts/revival_system_fx.script`: screen and sound effects (fall / wake camera, blinks,
  heartbeat, pale and dim screen, black layer, explosion deafening). Exports `PP_ID`, `SHOT_PP`, `BLACK_ID`, `DIM_ID`,
  `FADE`, `BLACK_VOL`, `BLINK`.
- `src/gamedata/scripts/revival_system_hud.script`: HUD hiding (BHS statics, news window; callbacks `revival_system_on_down` / `_on_up` since 1.5.0),
  debug menu, "Give up" key and hint, wake message, death reason, PDA sound mute.
- `src/gamedata/scripts/revival_system_limbs.script`: Body Health System limbs (`recieved_damage` wrapper,
  `limbs_now`, `restore_limbs`, `head_gone`).
- `src/gamedata/scripts/revival_system_saves.script`: Ironman lives, save block, autosave hold.
- `src/gamedata/scripts/revival_system_refuse.script`: what a stalker who doesn't help says (recordings per voice, 2.1.0).
- `src/gamedata/scripts/revival_system_finish.script`: blinding enemies, the finishing (shot / mutant attack);
  exports `RUN_BASE` / `RUN_SPEED` / `RUN_MAX` / `RUN_STUCK`.
- `src/gamedata/scripts/revival_system_rescue.script`: rescue on the spot (enemies, real / calculated fight,
  savior's run and kneeling, takeovers, quick revival decision); exports `NOTICE_BEFORE`, `RESCUERS_BOOST`.
- `src/gamedata/scripts/zzz_revival_system.script` (1.3.0): late file name on purpose; calls `aaa_revival_system.late_start()`
  (death handler after every other mod's, wrappers of other scripts' functions). Fallback: the first update registers it.
- `src/gamedata/scripts/revival_system_fight.script`: rescuer / enemy / savior selection (fight comes in step 2).
- `src/gamedata/scripts/revival_system_items.script`: step 3, items not kept -> backpack stash (started at the
  blackout of a successful rescue; the core waits for `busy()` before the wake-up).
- `src/gamedata/scripts/revival_system_carry.script`: step 4, base choice (`pick`), time skip + squads (`travel`).
  The core keeps the carry state for a level change in `pending` (`save_state` / `load_state`,
  `m_data.revival_system_carry`, version field `v`) and resumes in `actor_on_first_update`.
- `src/gamedata/scripts/revival_system_road.script` (0.9.0) + `configs/ui/revival_system_road.xml` + `textures/ui/revival_system_road.dds`: the
  carry on the map, ambushes; adapted from The Long Road Ahead (MIT, `src/LICENSE_The_Long_Road_Ahead.txt`).
- `src/gamedata/scripts/revival_system_paths.script` + `revival_system_grid.script` (0.9.2, generated by `tools/build_revival_paths.py`): way on foot.
- `src/gamedata/scripts/revival_system_places.script`: the sleep place list (ltx, shared lists, player file),
  editing API (`API` = 1, still checked by the old addon), export, game vertex lookup for map + position.
- `src/gamedata/scripts/revival_system_editor.script` (1.2.0): the Sleep Place Editor, merged from the addon
  `D:\Claude Mods\_retired-mods\revival-system-sleep-place-editor` (read its `CLAUDE.md` "Technical notes": every MCM crash rule there still
  applies). MCM tab "Sleep places" = `mcm_tab()`, called from `revival_system_mcm.on_mcm_load`.
- `src/gamedata/configs/misc/revival_system_bases.ltx`: `[revival_system_places]` (24 built-in places, owners
  auto), `[revival_system_map_names]`, Brain Scorcher levels.
- `src/gamedata/scripts/revival_system_balance.script` (1.10.0): Easy / Normal / Hard values and the fixed ones; a balance value lives here,
  not in `DEFAULTS`. Numbers and reasons: `docs/notes.md`, "Balance presets".
- `src/gamedata/scripts/revival_system_mcm.script`: MCM (id `revival_system`, tabs main / causes / rescue / screen / items / stash /
  payment / places, paths `revival_system/<tab>/<opt>`); defaults must match `DEFAULTS` (tab map `TAB` in the core).
  Tab `places` is a group, not a page: its pages are MCM tree level 3 (`revival_system/places/new`, `.../m_<level>`).
- `src/gamedata/scripts/revival_system_help.script`: generic NPC scheme, the savior runs to the player and kneels.
- `src/gamedata/scripts/revival_system_meds.script` + `configs/misc/revival_system_meds.ltx`: medicine per cause.
- `src/gamedata/scripts/revival_system_dialog.script`: the wake-up dialog (story lines, payment, debts) for
  `configs/gameplay/dialogs_revival_system.xml`.
- `src/gamedata/scripts/revival_system_stash.script` (1.1.0): stash records, decay, cover scan; `forget` (1.7.6) when the
  items part releases a box that never came online.
- `src/gamedata/scripts/revival_system_theft.script`, `_buyback.script`, `_beacon.script` (1.1.0): stash theft, buying it
  back from the thief, the transmitting stash beacon.
- `src/gamedata/scripts/revival_system_zones.script` (1.9.0): quiet anomalies within 30 m (**fixed**) while down, MCM
  `screen/quiet_zones` (off, experimental since 1.9.7), reset button `screen/zones_reset`. Only our own ids, never all disabled zones. Details:
  `docs/notes.md`, "Quiet anomalies".
- `src/gamedata/scripts/revival_system_shots.script`: debug shot log (wraps `xr_combat_ignore.is_enemy` for the session); enemy check for 60 s after a rescue (2.0.1).
- `src/gamedata/scripts/revival_system_log.script`: shared log / debug helpers. `modxml_revival_system.script`: DXML
  messages.
- `src/01 Full limb fix/gamedata/scripts/revival_system_limb_fix.script`: FOMOD option "Full limb fix" (BHS
  `actor_on_hit_callback`).
- `src/gamedata/configs/ui/revival_system_black.xml` + `textures/ui/revival_system_black.dds`: the black layer.
- `src/gamedata/anims/revival_system_*.ppe`: generated by `tools/build_revival_fx.py` (knockdown pulse, blackout,
  wake-up). `KNOCK_LID` in the core script must match `KNOCKDOWN_LID` there.
- `src/gamedata/anims/camera_effects/revival_system/{fall,wake}_*.anm`, `breath.anm`: generated by
  `tools/build_revival_cam.py` (method and wake curve from Sleep Animation, Fenix / denis_62587).
- `src/gamedata/configs/text/{eng,rus}/*.xml`: generated by `tools/strings.py` (edit strings there).
- `tests/unit/`: offline tests, not shipped (workspace `tools\lua-test.ps1`).

## Open items
- 1.10.0 (balance preset, two distances, joining enemy), 2.0.0 (offline rescuer, joined enemies finish the player) and 2.0.1 (emission ends with the carry, disguise, log lines, right-hand fingers, wake-up health, debt and thief dialogs, thief left before his last answer, script error after a rescue, MCM Reset): offline tests pass, not tested in game.
- Full review (`docs/reviews/2026-12-29-full-review-2.0.1.md`): findings 1 to 18 fixed in 2.0.1-test1, decisions 2 to 6 settled in 2.0.1. Open there:
  "Likely, needs a game test first", the Low table. Played: psy death with thirst, hunger and a quest package; a wounded savior is replaced
  (`docs/history.md`, "2.0.1-test1"). The other fixes: offline tests only.
- Review of the changes since then (`docs/reviews/2027-01-01-review-2.0.1-changes.md`): 2 Medium (lost ambush ends the rescue although rescuers live; GAMMA: bullets can't kill a boosted rescuer), 8 Low, 3 decisions. Both Medium fixed in 2.0.2.
- Second full review (`docs/reviews/2027-01-01-full-review.md`, with the unreleased fixes): 3 High (radiation death inside a field, crash in the thief's talk,
  stolen backpack lost), 7 Medium, 4 decisions, Low table. All ten and decisions 1 to 3 (2: psychic fields, own switch `cause_psy_field`;
  3: wounded enemies don't count) built in 2.0.2-test1; decision 4: a paid debt stays a completed task (Expand). Played: radiation, explosion sound, launcher grenades
  (`docs/history.md`, "2.0.2-test1"). The rest: offline tests only.
- 2.0.1-test2: a savior on a detour isn't given up while he moves, and counts as arrived when he kneels up to 4.2 m away (`KNEEL_DIST`):
  played: takeover (run 20261230-135347) and a detour of 85 m (run 20261230-211934). Kneeling 3 to 4 m away: offline test only.
- 2.0.1-test3: a sitting savior gets up at once (`stop_animation` ends the animstate too). Offline test; in the game only one who was about to
  sit (run 20261230-211934), not one already on the ground.
- 2.0.1, played (run 20261230-222719): the talk with a hidden HUD after an open window, refusing near hostile, a creditor who turns hostile. Offline tests only:
  the arena, no quick revival in an emission, scope, fight and other talk as reasons to wait. A spectator killed at the arena is not covered.
- Quark has no `level.is_input_captured`: there input stays on when another script switches it on while the player is down.
- Player report on 1.8.0: all enemies ignore the player after a revival. Possible cause: finding 1 of the full review (fixed) (psy death with vanilla
  `arszi_psy.script`, reproduced offline); not proven for that player. Ask: GAMMA or plain Anomaly, and what knocked them down.
- 1.6.0 Ironman tests (7 `im_*` scenarios) written, not run: Expand wants all tests later.
- Left on purpose (code review 2026-12-03): the road's `valid` / `hostile` copies of the carry's, the two progress
  trackers of the savior's run. B4 savior walk fallback: skipped (Expand). B7: the player's own money never enters
  the price. Background: `docs/history.md`, "Moved from CLAUDE.md (2026-12-18)".

## More detail (read only the section the task needs)
- What must always be true: `docs/rules.md`; checked facts about game code: `docs/game-facts.md`.
- Current version: `mod.json`; version notes: `CHANGELOG.md`.
- `docs/notes.md` (design details, technical findings): "Stash decay, theft, beacon"; "0.6.0 decisions"; "Technical
  design"; "Technical findings"; "Sleep Place Editor merged"; "Quiet anomalies"; "Balance presets".
- `docs/history.md` (versions, build progress, test runs, regression plans): "Build progress"; "Version"; "Moved from
  CLAUDE.md (2026-12-18)".
