# Revival System: design details and technical notes

Moved from `CLAUDE.md` on 2026-12-08. Read only the section the task needs; the current state stays in `CLAUDE.md`.

## Stash decay, theft, beacon (released in 1.1.0, 2026-12-03: GitHub Release v1.1.0; design notes below)
- Decay: every item with a condition in the rescue stash (weapons, outfits, helmets, devices = charge, parts, artefacts),
  applied lazily from the game time passed (when the stash is opened), floor 15 % (MCM). Modifiers: level type (ltx
  table), anomaly near the stash (checked once at creation), emissions / psi storms passed. No weather history.
- Theft: only rescue stashes. Thief = a real stalker on that level (no traders, story NPCs, companions). Without a
  beacon there is no trace at all. Friendly / neutral thief: buy back in a start dialog; threatening a neutral can
  turn him hostile. The savior is the likely thief when the player refused to pay or a debt ran out.
- Beacon: own device (charge = condition, vanilla battery recharge via DLTX `[power_consumption]`), goes into the
  rescue stash when carried; live map marker on the thief while charged. Traders: own hook on `trade_manager.update`
  (not the shared `trader_autoinject.script`); crafting via DLTX on `craft.ltx`.
- Proposed 2026-12-02 (waiting for Expand's OK on the rays): indoor / outdoor once at stash creation, method of
  base GAMMA's "426- Dynamic Emission Cover" (Utjan): about 100 static `ray_pick` rays over a hemisphere, 8 m, bushes and
  water skipped by material name; our own code, no dependency on its `demonized_geometry_ray.script`. Cover fraction
  scales decay smoothly (upward rays weigh more). Anomaly factor falls smoothly with distance (strongest online anomaly; the player is at the stash then).
  Correction (run 20261202-203945): **verified** (vanilla `bind_anomaly_zone.script`, `bind_anomaly_field.script`, `zone_base.ltx`)
  `db.anomaly_by_name` only holds the artefact-spawning anomaly fields (`anomal_zone` in the spawn ini); every single anomaly
  (`zone_base`, `script_binding = bind_anomaly_field.bind`, also Dynamic Anomalies' spawns) is in `bind_anomaly_field.fields_by_names`
  while online (GAMMA's ZCP copies keep it, main and dev2). The mod reads that table since this fix.
- Rays approved (Expand, 2026-12-02): about 100 rays once per stash, spread over frames under the black screen.
- Anomaly type factors approved (Expand): by the anomaly section's `hit_type` (**verified** in vanilla `configs\zones\*.ltx`,
  so mod anomalies work too) x item group, fixed in ltx; campfires (`zone_campfire`, hit_type burn) excluded.
- Level types: the game itself only knows outdoor vs underground (**verified**: `weathers = w_indoor_*` in
  `game_maps_single.ltx`, `level_weathers` sets event "underground"); wet / normal / contaminated are ours (ltx).
  Underground detected from the game's data (new mod maps too), unknown outdoor levels = normal.
- Beacon on/off switch dropped (Expand: not needed).
- No "contaminated" level type (Expand: radiation doesn't decay non-living things). Radiation (anomaly `hit_type`
  radiation) decays devices only.
- Proposed: ground surface under the stash from one ray straight down (`material_name` of the result: **verified**
  exported by the modded exes, `level_script.cpp`, `raypick.h`), material -> surface group mapping fixed in ltx;
  all five group factors (water x2.0, soil x1.3, hard x1.0, metal x1.1, wood/cloth x0.9) are MCM (Expand, 2026-12-02).
  Unknown material = x1.0 (constant). Level types: wet x1.5, normal x1.0, underground x0.7, all MCM.
- Emissions / psi storms decay all items (MCM loss per emission, default -3 %) plus devices extra (MCM, -25 % charge)
  (Expand, 2026-12-02).
- Box prototype (2026-12-02, suite `run.ps1 -Suite stash`, runner `zzz_claude_autotest_stash.script`, engine only, no
  mod code). **verified** (mirror, `alife_update_manager.cpp`): `teleport_object` switches an online object offline, then
  sets graph vertex (other levels allowed), level vertex, position; children are not touched. `set_interactive` only
  matters for anomalies / monsters / traders: no use for hiding. Hiding candidate: `alife():set_switch_online(id, false)`.
  Scenarios (box `inv_backpack` 4 m away, filled with weapon (condition, 5 rounds, one upgrade), outfit, helmet, device,
  artefact, ammo box 17, part, food; fingerprint = id, section, condition, rounds, upgrade, ammo count):
  `tp_basics` (API, sections, far / other-level vertices), `tp_far` (same level 300+ m: offline, moved, children kept,
  back 5 m: online, same fingerprint, no fall), `tp_online` (teleport while online 12 m), `tp_hidden` (switch-online off,
  teleported 6 m away stays offline 8 s, on again: online, same fingerprint), `tp_level` (another level and back),
  `tp_save` (hidden on another level, save + load `claude_autotest`, flag kept, back, same fingerprint; overwrites
  `claude_autotest`). PASS of all = the theft design is possible; any FAIL goes to Expand before more design.
  Run 20261202-195851 (profile `Claude Test`, save `claude_test` at Truck Cemetery, Modded Exes 2026.11.21 / Quark, 4 min):
  `tp_basics` PASS, the other 5 FAIL only on the item comparison; 0 Lua errors, 0 FATAL. **verified** in game: teleport
  far (669 m), to another level (Great Swamps), while online, hidden with `set_switch_online(false)` 6 m from the player
  for 8 s, and across save + load (box, level, children, hidden flag kept): box exactly at the target, items stay its
  children (their own graph vertex stays on the old level; harmless), same ids, upgrade, ammo counts. Differences:
  (1) weapon / outfit condition +-1/255 (**verified** source: `CSE_ALifeItemWeapon::UPDATE_Write` `w_float_q8`): engine
  rounding on any offline round trip, not the teleport; (2) `prt_i_scrap` 0.386 -> 1.0: **verified** `prt_i_*` parts
  (`tch_part`, class II_ATTCH) have no condition at all; only `tch_part_con` parts (prt_w_*, prt_o_*, `use_condition`,
  `bind_item.bind`) do. Test bug, fixed: barrel part, tolerance 4/1000. Design point: decay only items with a condition.
  Rounds in the gun untested (set_ammo_elapsed(5) left 0; an extra 5-round ammo box appeared, **inference**: a mags mod
  unloaded it).
  Rerun 20261202-201325 (same profile, save, exe; fixed runner, 3 min): **6 of 6 PASS**, 0 Lua errors, 0 FATAL; largest
  condition change 2/1000 in every scenario, barrel part `prt_w_barrel_1` kept its 0.386. Prototype done: theft holds
  the stolen items in the box, moved with `teleport_object` and hidden with `set_switch_online(false)`. Not covered:
  rounds in a gun (still 0 after `set_ammo_elapsed(5)`), base GAMMA profile `G.A.M.M.A`, a real NPC carrying it.
- Theft checked by a 5 s real-time timer (Expand's OK 2026-12-02; real work once per game hour while a rescue stash
  lies on the ground; roll + thief pick only then), so a "beacon is moving" PDA alert can fire at the theft.
- Live marker (not pings). Own icon: drawn by a build script into its own texture (`icons_texture`), drafts as PNG for
  Expand first; world model reused (walkie / radio), no new .ogf.
- Stolen items stay in the whole box (moved with `alife():teleport_object`), not in the thief's inventory: no offline
  item transfer exists, copies lose upgrades / mag rounds / part data, the NPC would use the gear, and
  `death_manager.decide_items_to_keep` releases items at corpse spawn. Teleporting a box: **unknown**, prototype first.
- Decay built 2026-12-02 (`revival_system_stash.script`, `configs/misc/revival_system_stash.ltx`, MCM tab Stash, 22 options;
  version not bumped yet). Underground stashes lose nothing to emissions (Claude's proposal, confirmed by Expand 2026-12-02).
  Autotest run 20261202-203945 (profile `Claude Test`, save `claude_test` at Truck Cemetery, live link, Modded Exes 2026.11.21 / Quark,
  5 min, 14 `decay_*` scenarios): 12 PASS, 0 Lua errors, 0 FATAL. Verified in game: defaults / MCM / eng+rus strings / ltx / factor
  formula, record (grass = soil, cover 0.016 with 3 of 93 rays, scan 300-308 ms real time, `begin` < 0.01 ms), rate 48 + 24 h, group
  multipliers, grace, floor (items below it kept), emissions (devices extra, underground none), off = no backlog, loot window applies /
  inventory doesn't, save + load (record, counter, pending emission), real item move records its stash (168 items), no MCM = defaults.
  `decay_gone` FAIL = runner bug (`tostring()` without a value; the mod's log shows "gone, forgotten"). `decay_anomaly` UNCLEAR = the
  wrong anomaly table above (mod and runner both), fixed.
- Beacon values (Expand, 2026-12-02; MCM = player setting, fixed = ltx / script constant):
  item `revival_system_beacon` (`configs/items/items/items_revival_system.ltx`): class like the vanilla battery (`tch_device`, charge =
  condition), walkie world model, 1x1, 0.3 kg, cost 1800, own icon (drafts first) - fixed. Battery drag-drop recharge and "Unpack battery"
  are vanilla (`item_device.script`, listed in `devices.ltx [power_consumption]` with 0, 0, 0 so vanilla drains nothing; **verified** all
  three GAMMA copies keep the check). New beacons full (fixed).
  Carried: drains, slower than transmitting (Expand): MCM `beacon_carry_hours` (full charge lasts, game hours; Claude's default 168),
  applied by our script from the game time passed (check every 30 s real time, only when a beacon is carried). PDA message when the
  charge falls below 50 % and again below 20 % (Expand; thresholds fixed), once per crossing, again after a recharge above it.
  In the rescue stash, not stolen: standby, no time decay; emissions hit it like any device (fixed). Stolen: transmits, full charge lasts
  MCM `beacon_hours` (48); marker only above 5 % (fixed, vanilla `power_critical`); several beacons: the fullest one transmits (fixed).
  Traders: technicians + general traders (not barmen, medics, companions; fixed table), MCM `beacon_trade_chance` 35 % per restock,
  at most 1 in stock (fixed). **verified** an item missing from a trader's sell list sells at default factors (`trade_parameters_inline.h`).
  Craft: basic toolkit tier, `recipe_basic_0`, walkie 1, batteries_dead 1, prt_i_transistors 2, prt_i_copper 2 (fixed, DLTX `craft.ltx [1]`).
  Icon (Expand chose the lit photorealistic draft A2, "Icon is great"; asked for two builds): default = own 64x64 texture, 50 px icon, 1x1
  (`ui\revival_system_beacon_icon`); HD = FOMOD option `02 HD Icons Framework`: 128x128 texture, 100 px icon, 2x2 cells with
  `inv_grid_scale = 2` (shown in 1 slot only by HD Inventory Icons Framework; base GAMMA doesn't read the key, so it can't go in the
  main files). **verified** UIStaticItem UV = rect / real texture size, 50 px per cell. Built by `tools/build_beacon_icon.py --dds a2`.
  Built 2026-12-02 (`revival_system_beacon.script`, item ltx, `mod_devices_` / `mod_craft_revival_system.ltx`, MCM `beacon_carry_hours`,
  `beacon_trade_chance`; icon drafts `tools/build_beacon_icon.py` -> `tools/icon_drafts/`; own icon A2 since).
  Autotest run 20261202-213416 (`Claude Test`, `claude_test`, live link, Quark, 6 min): 7 of 7 PASS, 0 Lua errors, 0 FATAL: item values,
  battery-device entry and recipe read back through DLTX, carried drain at 10 h / 168 h / off, one message at 50 % and one at 20 %,
  recharge arms them again, vanilla battery drag-drop recharge (old charge comes back as a battery), stash standby + emission, mark
  kept over save + load. Theft and the transmitting beacon not built yet.
  Run 20261202-215304 (`-Isolated`, 2 min): `beacon_workshop` PASS (**verified** GAMMA's real workshop window lists it on page 1 Devices,
  toolkit tier 1, `recipe_basic_0` known, 4 parts). `beacon_trader` FAIL = runner bug (it only searched stalkers; Sidorovich is a
  trader-class object: 0 traders found in Cordon); fixed. Rerun 20261202-215708: `beacon_trader` PASS (Sidorovich got exactly one
  beacon, none more after a second restock; barmen / medics / companions untested: none online in Cordon). Open: the runner read a nil
  logic `trade` field for Sidorovich, yet the mod's `sells_beacons` let him stock: **unknown** why.
  Run 20261202-221710 (2 min): `beacon_icon` PASS, default icon seen in the loot window and backpack (1x1, `reports\shots-beacon_icon_default`).
  Run 20261202-222923 (2 min, option `02 HD Icons Framework` live-linked and enabled in `Claude Test`): `beacon_icon` PASS, 2x2 at scale 2
  shown in 1 slot, visibly sharper than the default (`reports/shots-beacon_icon_hd/compare.png`). Not seen: the HD option without
  the framework (expected 2x2 slots, so the FOMOD text says to leave it off) and base GAMMA `G.A.M.M.A`. Run 20261202-221453 failed `icon_values`: the item ltx held a
  Run 20261203-095234 (HD option on, `HD_Inventory_Icons_Framework.19` off in `Claude Test`): `beacon_icon` PASS (texture
  `_hd`, 2x2 cells, scale 2 read back, loot window opens, no error line). Not judged by eye (Expand: no screenshots needed).
  CR instead of `\r` (shell escaping while writing it); fixed.
  Decay rerun 20261202-204715 (same setup, 2 min): `decay_record`, `decay_anomaly`, `decay_gone` 3 of 3 PASS, 0 Lua errors, 0 FATAL. Truck Cemetery's own anomalies now recorded (strike 34.4 m, shock 49.2 m, radiation 45.7 m); the spawned acid anomaly at 2.9 m (real 2.94) gave the outfit factor 2.53 and the expected 24 h loss; `begin` 1-2 ms with the anomaly list (once per stash, under the black screen).

- Theft and transmitting beacon built 2026-12-02 (`revival_system_theft.script`; Expand: "Go to the next stage"; values not yet
  confirmed by Expand). Roll once per game hour passed (5 s real-time check), only while the box is offline and after MCM
  `theft_grace` (0 game h; Expand 2026-12-03, was 24); MCM `theft_chance` 10 % per game day (Expand 2026-12-03, was 20); MCM `theft` on/off.
  `beacon_hours` 48 and `beacon_carry_hours` 168 confirmed by Expand 2026-12-03. Thief: offline living stalker of a squad on a
  smart of the stash's level within 200 m (fixed), no story id (squad or NPC), no companion squad, not zombied / monolith (fixed).
  The box is hidden (`set_switch_online(false)`), teleported to him and follows him once per game hour when he moved 20 m (fixed).
  Beacon: the fullest one in the box (charge recorded at deposit and on every opening, less the emissions not counted yet) sends
  above 5 % (fixed): map spot `treasure_player` on the thief (GAMMA's player stash icon), news at the theft, drains MCM `beacon_hours`
  (48) per full charge, news when it goes silent. No beacon: no trace; one PDA line when the player reaches the empty spot (15 m,
  fixed). Thief dies online (death callback) or is found dead / gone at the hourly check: the box lies at his body (or his last
  spot) and is visible again; with a sending beacon its stash spot returns and a news line says it stopped. No decay while stolen
  (`off_h`), the beacon's spent charge is set on the item when the box is next opened (`bset`). Level type / ground / anomalies of
  the first spot stay (fixed, cheap).
- Buy-back, threat dialog, savior as thief: built 2026-12-03 (Expand's values; untested in game). `revival_system_buyback.script`, dialog
  `revival_system_buyback` (start dialog of a near, friendly / neutral thief, armed on the theft script's 5 s check, restored like the
  debt dialog; MCM `buy_nobeacon` on = also without a sending beacon). Value: `item:cost()` (**verified** engine: section cost +
  upgrades' `cost` (`install_upgrade_impl`), weapon attachments + loaded rounds, ammo by rounds left) x condition for wearing groups,
  devices at full; read at creation (`note_value` from the items moved) and at every opening (`value_seen`), estimated at the theft
  (`value_now`: decay since the reading, average wearing-group factor) into `st.val`. Price set once (`st.price`): stranger = value x
  MCM `buy_greed` 50 % x 0.75-1.25 goodwill factor; savior = unpaid sum x (1 + MCM `buy_savior_extra` 25 %). Chances fixed (Expand: no
  MCM): g = goodwill share 0..1 (0 = lowest not-hostile goodwill as in `debt_markup`, 1 = top limit, own faction = 1 via
  `get_actor_true_community`), r = rank step difference (`game_relations.ltx` rating, 8 steps); bargain 15 % + 45 % g + 5 % r, threat
  15 % + 45 % (1 - g) + 5 % r, 5-90 %. Success cuts MCM `buy_bargain_cut` 25 / `buy_threat_cut` 50 %; failure +10 / +25 % (fixed); threat
  costs MCM `buy_threat_gw` 100 x `pay_goodwill`; failed threat turns a neutral (never the savior) hostile with MCM `buy_threat_hostile`
  50 % (`set_relation` enemy on that NPC). Paid: `revival_system_theft.give_back` (box at his feet, online, stash spot back, no news).
  Savior grudge: `rec.grudge = { id, name, sum }` set on a refusal (sum = price) or a debt run out (debt record field `box`, missing in
  older saves = no grudge); the core keeps the box id in `seq.box` (and `pending.box` over a level change). Roll MCM `theft_savior` 50 %
  per game day before the stranger roll, savior offline, any level / distance, no open debt or talk with him; grace and the master
  switch apply. MCM `theft_grace` default 0 h (Expand). Readmes don't describe 1.1.0's stash features yet (release step).
  Test plan (suite `stash`, written 2026-12-03, not run): the thief's whole squad is brought next to the player (`TeleportSquad`) and set
  to the relation a scenario needs (`set_relation`; a relation that doesn't stick = SKIP); rolls forced by wrapping `math.random`
  around one phrase call; phrase functions called with (actor, npc) like the pay scenarios; the real start dialog opened once with
  `run_talk_dialog` (engine calling `text_open` = our dialog). Expected prices / chances / values from the runner's own formulas.
  `buy_basics` (API, chance formula on fake NPCs incl. clamps and own faction, defaults, eng/rus strings), `buy_value` (value at
  creation / opening / estimate after 48 h), `buy_pay` (offered, real dialog, price, pay: money, box at his feet online, spots, no
  longer offered), `buy_bargain` (bargain ok -25 %, then a failed threat +25 %, goodwill -100, a friend doesn't turn at 100 %),
  `buy_threat` (threat ok -50 %, bargain fail +10 %, once each), `buy_hostile` (neutral, failed threat at 100 %: turned, enemy, no
  longer offered), `buy_nobeacon` (option off: not offered without a beacon; on through `on_option_change`: offered), `buy_save` (price
  and bargain kept over save + load, offered again), `savior_refuse` (real talk, refuse -> grudge = price; savior far -> stolen by him
  with theft_chance 0; his text and price sum x 1.25; never turns), `savior_debt` (debt keeps the box; run out -> grudge = debt sum),
  `savior_debtopen` (open debt: no savior theft). For Expand: the dialog's look and wording in English and Russian.
  Runs 2026-12-03 (profile `Claude Test`, save `claude_test` at Truck Cemetery, live link, Quark, 0 Lua errors): 20261203-044147 (5 min):
  `buy_basics` PASS (8 chance cases equal the runner's formula, defaults, strings), `buy_value` PASS (value at creation 4952 + 62901 RU
  equal, opening, estimate); the 6 `theft_*` and 5 world `buy_*` UNCLEAR: no offline stalker 250+ m away. Runner relaxed to the
  farthest offline one; 20261203-044739 (2 min): `buy_save`, `savior_*` UNCLEAR: **verified** (runner line) 0 offline stalkers on
  any smart of Truck Cemetery at all. **inference**: the level is small enough that every squad on it is online near the player, so a
  theft (box and thief offline) can't happen there while the player stays on that level. Theft / buy-back still untested in game.
  Runner then forces the chosen squad and the box offline (`sq_off`, as `utils_obj.switch_offline`); 20261203-062854 (4 min): all 11
  UNCLEAR, **verified** 0 squads (online or not) on the 21 smarts of Truck Cemetery. Runner then spawns a `stalker_sim_squad_novice`
  on the nearest smart (`t_spawn`, registered there: verified); 20261203-063359 (6 min, 15 scenarios, 0 Lua errors):
  `theft_grace`, `theft_off` PASS; 9 scenarios UNCLEAR "no thief within 200 m" although the box was put at the spawned member's
  position and he was offline (cause **unknown**, test setup suspected: runner must log the mod's candidate rules per member at the
  roll); `buy_pay` FAIL `stolen`: the theft worked once (Bogdan Aladdin) but `st.val` nil. **verified**: the runner's box never gets
  `note_value` (the mod calls it at the end of the real item move) - test gap; but **verified** in code the same happens to a 1.0.x
  stash stolen before it was ever online after updating (no `vfix`): `price_of` then asks 0 RU. `savior_*` and `buy_pay` summon:
  UNCLEAR `setup_relation` - relation 0 (friend) after `set_relation(neutral)`, NPC 106 m away instead of 8 m (runner setup).
  Fix (Expand OK 2026-12-03, in 1.1.0): `revival_system_stash.value_offline(rec)`: a box never valued is counted at the theft from its
  server items (`alife():get_children`, engine, used by base GAMMA 0.9.5 too) at full section `cost` (condition, upgrades and ammo
  left can't be read offline: leans high), stored as the box's value (`set_value`, line "counted at the theft, full cost");
  `steal` uses it when `value_now` is nil. Runner: spawns a squad of a faction neither the player's nor hostile (ecolog, csky,
  stalker, duty, freedom), puts a summoned NPC at the summon point once online, logs the mod's thief rules per member when the mod
  finds no thief (`t_why`), checks `value_at_theft` (full cost if counted offline, cost x condition if seen open).
  Run 20261203-075138 (1 min): `theft_beacon` stole for real (spawned ecolog Malafeev, value 2430 RU, spot on thief, charge 0.90,
  `drain_3h` PASS), then FATAL in the runner: `alife():kill_entity` on the offline thief asserts `children.empty()`
  (`CALifeCombatManager::kill_entity`, **verified** stack: zzz_claude_autotest_stash.script). Runner bug, not the mod: `t_kill`
  now releases his carried items first. Rest of the 15 not reached.
  Run 20261203-085334 (7 min, 15 scenarios, no FATAL): PASS `theft_silent` (11 checks, real theft by a spawned ecolog, value 630),
  `theft_grace`, `theft_off`, `savior_refuse` (12: grudge 8700 = price, stolen by the savior, value 12740, offered 4.2 s after
  online, his text, price 10900 = 8700 x 1.25, never turns, given back), `savior_debt`, `savior_debtopen`. UNCLEAR 9 (`theft_beacon`,
  `theft_lost`, `theft_save`, `buy_*` x6) "no thief within 200 m": **verified** by `t_why`: 2 s after its spawn A-Life moved the squad
  off the smart (smart_id nil, once to `esc_smart_terrain_2_12` on Cordon), so the mod's search (squads registered on smarts of the
  box's level) skipped it although it stood at the box. Runner: the spawned squad gets `scripted_target` = its smart. Design note
  for Expand: squads between smarts or heading to another level never steal (fine for a cheap search; **inference**: most squads
  on a level are registered there).
  Run 20261203-091841 (6 min, 9 scenarios, no FATAL, 0 Lua errors): PASS `theft_lost`, `theft_save` (17), `buy_bargain`,
  `buy_threat`, `buy_nobeacon`, `buy_save`; `value_at_theft` PASS (14540 counted offline = runner's full cost). FAIL 3:
  `buy_hostile` `enemy` = **mod bug, verified**: `set_relation(enemy)` only sets personal goodwill -1000 (engine
  `RELATION_REGISTRY::SetRelationType`), the relation adds faction goodwill (ecolog +190 -> -810 > threshold -999 = neutral).
  Fixed: `on_hostile` uses `force_set_goodwill(-5000, actor)` as vanilla dialogs (fallback `set_relation`). `theft_beacon`
  `drop_at_body` 9.3 m = test bug: `kill_entity` moves the body (`assign_death_position`), the runner compared with the spot before
  the kill; now after. `buy_pay` `paid`: player -7000 correct, thief's money 1426 below the start 2 s later (**inference**: something
  else sets an NPC's money after he comes online; the mod uses vanilla `dialogs.relocate_money`); runner reads it right after the pay.
  Run 20261203-092805 (3 min, 0 Lua errors): `buy_hostile` PASS (relation 2 = enemy: the `force_set_goodwill` fix works).
  `buy_pay` `paid` again: player -7000 correct, thief's balance -1471 even read right after `transfer_money` (engine adds it at once;
  cause **unknown**, outside the mod): the runner now only logs his balance. `theft_beacon` `drop_at_body` 13.3 m: the body's
  server position changed again after `kill_entity` (-9.1 at the call, -22.3 when the mod dropped 1 s later): test bug, the
  runner now compares with the body's position at check time. Run 20261203-093231 (2 min, clean exit): `theft_beacon` PASS (17,
  box 0.0 m from the body), `buy_pay` PASS (14; player -7000, thief's balance -1266 again: still unknown). With that every theft,
  buy-back and savior scenario has passed on `Claude Test` / `claude_test` (runner-spawned thief squads; Truck Cemetery has none).
  Autotest scenarios written (`theft_beacon`, `theft_silent`, `theft_lost`, `theft_grace`, `theft_off`, `theft_save`), not run yet.
- Sound fix (from session "Звук заглушен после возрождения", 2026-12-02): **verified** cause there: an explosion hit starts the
  engine's SndShockEffector before the script hit callback; it keeps psSoundVFactor, sets 10 % and writes the kept value back at
  its end (at most 6 s). The knockdown (and the two death-screen paths) saved the muffled volume as normal. Fix in
  `revival_system_fx.script` (`note_shock` / `real_volume` / `after_shock`; in the core before 1.4.0): a fresh effect is seen in
  `actor_on_before_hit` (volume <= 0.1 right after an explosion hit) and its kept value (x10, max 1) is used for 7 s (fixed);
  an effect started while down sets our volume once more 0.5 s after it can have ended. Not tested in game yet (needs a real
  grenade knockdown, revival suite).
  Run 20261203-093846 (`Claude Test`, `claude_test`, live link, Quark): `sound_shock` (explosion-hit knockdown, rescue, a second
  explosion hit at the start of the wake-up): **verified** volume 1.000 before, 0.100 after the hit (engine SndShockEffector), 0.050
  after the second hit, 1.000 at and 9 s after the wake-up = the fix works for both paths. Verdict FAIL only for an error line from
  another mod (SoC-style PDA, below).

- Public revival event (2026-12-03, asked in session "PDA statistics immersive filtering" for SoC-style PDA's "times brought
  back"): script callback `revival_system_on_revived` (AddScriptCallback at script load of `aaa_revival_system.script`), sent from
  `finish()` once per revival that ends with the player up, never for debug test knockdowns, give-ups or deaths. Argument table:
  kind (`base` / `safe` = carry destination with `dest.safe`, `spot` = quick revival or no carry), cause, savior, savior_name,
  level, place, count. Totals saved in `m_data.revival_system_stats` (v1: total, base, safe, spot), read with
  `aaa_revival_system.revivals()`. The carry state across a level change now keeps `safe`. Documented in both readmes ("For
  modders"). Not tested in game yet. **Keep `revivals()` and its fields `total`, `base`, `safe`, `spot` stable:** SoC-style PDA
  0.10.0 (`socpda_stats_tab.script`) calls it on every Statistics-tab refresh (shows the total in immersive mode, the split in
  the hint); it does not register the callback.
  Correction 2026-12-03 (run 20261203-093846): SoC-style PDA does register it (`socpda_core.script` `on_revived`), and its handler
  fails in 1.0.1 (installed) and 1.0.2 (workspace source): `inc_by` is a local declared after `on_revived` (line 373 vs 267), so
  it resolves as a nil global. **verified** our pcall'ed `SendScriptCallback` logs the error, but the failing handler stops the
  callbacks registered after it (axr_main calls them in one loop): the runner's handler got 0 events in `revived_event` although
  `revivals()` went 0 -> 1 (spot) and SoC PDA received the event. `revived_test` (debug test key: no event, no count) and
  `revived_giveup` (give-up death: no event, no count) PASS. `revived_event` needs a rerun once SoC PDA is fixed.
  Rerun 20261203-095031 with SoC-style PDA 1.0.3 live (its 1.0.1 release off in `Claude Test`): `revived_event` PASS: one event
  (kind spot, cause other, savior Miha Spark, count 1), `revivals()` 0 -> 1 (spot), no handler error.

## 0.6.0 decisions (Expand, 2026-11-20, after testing 0.5.5)
- MCM tabs Main / Causes / Rescue / Items; per cause: rescue switch, fall speed, survival chance, quick revival.
- Search presets (close / normal / wide / custom) move the radius slider (wait sliders removed in 0.6.7). Scan every 1 s.
- "Only if seen or heard" (on by default since 0.6.1): `memory_time(actor)` since 3 s before the fall, or within 15 m; search
  radius then up to 150 m. Disguise: no own roll; GAMMA's disguise system exposes the player, we move rescuers whose
  relation turned hostile to the enemies; no rescuer left = real death, outcome `exposed` (0.6.1); since 0.6.2 the
  nearest enemy stalker with a gun finishes the player off (help scheme mode "finish", the engine's kill-wounded
  sequence), plain death if he can't. 0.6.3 (Expand): the same after a lost fight with every rescuer dead (MCM), and a
  mutant winner comes and attacks (its own AI, memory of the actor back on; MCM). 0.6.4 (Expand): the calculated
  rest of a real fight happens under a black screen, then the player sees what follows; the savior kneels and says
  the "heal wounded" line before the blackout.
- 0.6.57 (Expand): every death gets the mod's full black screen, whatever the MCM settings ("Enable rescues" off too). Since 1.8.0 MCM `death_black` (default on) turns it off, except when the screen is black already.
  The savior kneels close to the camera, in view. Every rescuer left wounded with nobody else = rescue lost. Danger is ignored until
  the blackout (grenades, enemies, wounds still win).
- The savior runs to the player and kneels (generic scheme `revival_system_help`). Every risk handled: combat /
  danger / wounded first, stuck 8 s, time limit, savior death, story NPCs, saves blocked, load resets.
- Medicine per cause (`revival_system_meds.ltx`, Expand's list): player first, companion's real inventory, others a
  fixed 50 % (no MCM). Used up for the quick revival and for the bonus. Without medicine: carried to bases only.
- Quick revival on the spot (0.6.6/0.6.7): chance falls linearly from the cause's survival chance at the fall to MCM
  "Lowest quick revival chance" at the end of "Time on the ground", then stays; read at the savior's arrival (window
  slider removed in 0.6.5); needs medicine; cooldown in
  game hours only for quick revivals, reset by a base carry or by sleeping.
- Survival roll after the blackout: min(100, chance + medicine bonus) x max(floor, 0.5^(minutes / half-life)).
- One "Time on the ground" (0.6.7, Expand, default 30 s) for every knockdown: nobody came = death, a real fight still
  going = calculated, a fight ending sooner = savior at once (blackout after his kneel, at least 8 s down). From the
  fall to its end the screen dims, the sound fades and the heartbeat slows (0.6.8). "Settle a fight with no hits"
  with MCM "No hits time" (0.6.8, default 8 s); black screen time; hide news after waking.

## Technical design
`DESIGN.md` (how each piece is built; open questions in its section 5).

## Technical findings
- **verified** `bind_stalker_ext.actor_on_before_death`: a handler setting `flags.ret_value = false` cancels the death.
- **verified** (1.3.1, run 20261203-153314) In GAMMA, Perk-Based Artefacts' death handler never runs: G.A.M.M.A. Actor
  Damage Balancer replaces `perk_based_artefacts.actor_on_before_death` with an empty function and fires the artefact
  death functions (only Seraphim's) from its own hit handler on a lethal hit; the engine's death follows ~10 ms later.
  The mod wraps those functions (`wrap_revive_artefacts` in the core) and cancels a death within 12 s after one fired, with no
  rescue. Deaths that aren't lethal hits through ADB never fire Seraphim: normal rescue.
- **verified** Vanilla `gamemode_ironman.script` counts the death in `actor_on_before_death` by rewriting
  `death_count` in every save file of the playthrough, and deletes the saves when the limit is reached, even if
  another handler cancels the death. Expand's profile `v31.1 - radiation rework` replaces this file with
  "Sleeping Ironman" (disabled in `G.A.M.M.A`). Its handler is local, so it can't be unregistered or patched.
  Sleeping Ironman's death handler is the same as vanilla (only log text differs; it changes the life timer).
  **Decision (Expand):** let Ironman count the death, and on the last life don't revive (real death). The handler
  only rewrites the save files; the in-memory `alife_storage_manager.get_state().ironman` is not changed, so:
  read `death_count`/`death_limit` from memory to decide (independent of handler order), then after the death
  event (next tick or at wake-up) make files and memory agree with the MCM "costs a life" option: costs → memory
  `death_count + 1`; free → write the files back to `death_count - 1`. Invictus allows 1 spare life, so it stays
  reachable. (Rejected: cancelling the lethal hit in `actor_on_before_hit`, too unreliable.)
  1.6.0 (B6, Expand 2026-12-03: keep the option, no file rewriting): the handler is taken over instead
  (`revival_system_saves.take_over_count`: upvalue `actor_on_before_death` of `gamemode_ironman.on_game_start`,
  `UnregisterScriptCallback`; the mod calls it for every real death it doesn't turn into a knockdown (not for Seraphim or a death
  another mod cancelled: Expand), before its own kill
  after a failed rescue, and at the knockdown when the revival costs a life). The file rewrite stays only as the
  fallback when the handler isn't found. Untested in game (needs an Ironman save).
- **verified** G.A.M.M.A.'s ballistics (`grok_bo.script`, G.A.M.M.A. Close Quarter Combat) applies bullet damage to
  stalkers itself (`npc:set_health_ex(npc.health - life_remove)`) and sets `shit.power = 0.0001`; it recomputes the
  power from the weapon, so changing `shit.power` before it does nothing. The real-fight boost therefore measures
  health in `npc_hit_pre` (registered at game start from `aaa_revival_system`, so before grok_bo if scripts start in
  file name order: **inference**) and corrects it in `npc_hit_post` (registered at fight start = last). If the order is
  different the health part does nothing (no harm); the power part still works for mutant / explosion hits.
- **verified** MCM list entries are looked up as `<root>_<option>_lst_<key>` WITHOUT `ui_mcm_` (`ui_mcm.script`
  `cc(path, opt) .. "_lst_"`), fallback `ui_mcm_lst_<key>`; mod-check reports missing ones.
- **verified** Vanilla offline combat (`sim_offline_combat.script`): stalker power = rank, mutant = class x 27000
  (+-20 %), damage per round = power x (0.4 + rand x 0.2); faction multipliers only in Warfare.
- Other `actor_on_before_death` users to check: Body Health System (resets limbs), Mags Redux, engine
  `true_first_person_death`, Ironman Roguelite (disabled in both profiles).
- **verified** GAMMA silences the vanilla `affects\heartbeat` (3.6 KB file in "G.A.M.M.A. Desman Horror Overhaul
  fixes") and "No Tinnitus Sound Effects" silences `affects\tinnitus3a`; real sounds in base GAMMA:
  `perk_based_artefacts\heartbeat_loop` (Perk-Based Artefacts), `bhs\tinnitusx` (Body Health System).
- **verified** "You were given a second chance by the Zone" = Psy Stress Remake's psy-death zombification
  (`arszi_psy.script` ~line 915), not this mod.
- **verified** Body Health System limbs are whole points (`math.ceil` damage), maxhp head/torso 11, arms/legs 5;
  winning copy in `v31.1 - radiation rework`: "G.A.M.M.A. Medications Balance". Its HUD visibility is a local
  variable (`show_hud_type`) and `HUDUpdate` is local.
- Sleep Animation (`F:\GAMMA\mods\Sleep Animation`, enabled only in `v31.1 - radiation rework`): camera files
  `anims\camera_effects\sleep\wake_*.anm` / `lie_*.anm` per stance (c/s) and start pitch; built by its
  `tools\build_sleep_anim.py`. Author: Феникс (denis_62587); credit in the readmes.
- **verified** (0.1.2 test) The console `hud_draw 0` only hides the main in-game window; custom HUD statics (Body
  Health System's limb display, `get_hud():AddCustomStatic`) are still drawn. The engine skips a custom static whose
  window is hidden, so since 0.1.3 BHS's statics are hidden by name (`GetCustomStatic(n):wnd():Show(false)`, list
  `BHS_STATICS` in the core script, with the `_43` / `_1610` aspect variants) and the messages window with
  `ActorMenu.get_messages_menu():Show(false)`; only what the mod hid is shown again. `hud_draw` is no longer used.
- **verified** (0.1.2 test) Camera at 0.25 m above the feet with 82° roll clipped into the ground on slopes.
  0.1.3 raised it; 0.1.4 replaced the script-driven custom camera (`level.set_cam_custom_position_direction`, whose
  EMA smoothing made the fall a slow slide; Expand: "not very nice") with camera effector files.
- **verified** The engine's first-person death camera (`first_person_death`, ActorCameras.cpp `cam_Update`) puts the
  camera on the ragdoll's eye bone; only exists for a dead actor with a physics shell, so it can't be reused while
  alive. `true_first_person_death.script` only fades screen and sound. 0.1.4 imitates its feel in
  `fall_<tag>.anm` (built by `tools/build_revival_cam.py`: flinch, accelerating drop, impact on the right side with a
  bounce, lying pose 0.34 m eye height (0.45 m since 0.6.0), 0.28 m forward, roll -80°, held for an hour) + cyclic `breath.anm`; the
  wake files start from the same pose. Effectors work in the start view's frame, so the actor's heading decides
  the fall direction (no turning toward the killer).
- **verified** Status icons (`actor_status.HUD`, a dialog added with `AddDialogToRender`) hide themselves through
  `main_hud_shown()` (`_HUD_STATE` from `show_indicators(false)`), but "G_FLAT's Status Icons Always Shown" (enabled
  in `v31.1 - radiation rework`) replaces `actor_status.main_hud_shown` with `return true`. `DoRenderDialogs` skips
  hidden dialogs, so since 0.1.4 the window itself was hidden while down. Same for G.A.M.M.A. Minimalist HUD's radiation bar
  (`ui_sidhud_mcm.HUD`: its Update always calls `self.dialog:Show(true)`), since 0.1.5 (`HUD_WINDOWS`), and Identification UI
  (`factionID_hud_mcm.HUD`) since 0.2.2, D.O.G.M.A's compass (`zzzz_dogma_gui_compass_05_hud.HUD`, follows only its own key state) since 1.9.6. 1.5.0 (B5, Expand): `HUD_WINDOWS` removed (back in 1.7.1, Expand 2026-12-03); those mods may hide themselves on the
  callbacks `revival_system_on_down` / `revival_system_on_up` (`revival_system_hud.script` `send_down` / `send_up`); disguise meter = custom static `bar_disguise`. "Cur: 92" top left = Simple FPS Monitor.
- **verified** `show_indicators(false)` in `start_sequence` also turns on the engine's runtime god mode
  (`AF_GODMODE_RT`, see `reference\notes.md` "Damage and hits"): while down no hit reaches the player. Every path
  that ends the knockdown must call `show_indicators(true)` (`restore_ui`, `restore_death_ui`), or the player stays
  immune with `g_god 0`. The real death uses `actor:kill`, which doesn't go through hits.
  The 2026-11-19 anomaly immunity (mod disabled, HUD shown, grenades still hurt, fixed by an older save) was not this
  flag: cause unknown.
- **verified** `actor.bleeding = x` calls `ChangeBleeding(x)`: subtracts x from every hit-type part of every wound
  (`CWound::Incarnation`), not a fraction; wounds above 1 survive `= 1`. 0.2.2 uses 100.
- 0.1.4 test: heartbeat audible (with ADB's `grok_adb\heartbeat` first). Was the 0.1.3 silence PBA's file or volume?
  Not known, not needed. Earlier note: 0.1.3 test: no heartbeat or ringing heard although both files exist in the profile (PBA
  `heartbeat_loop` 6.45 s mono, BHS `tinnitusx` 12 s) and the engine path looks right (2D sounds ignore distance;
  `psSoundVFactor` scales them, compensated for the heartbeat). The game was still running, so the log wasn't
  flushed. 0.1.4 logs errors for missing/stopped sounds and (debug) the files and volumes; heartbeat now prefers
  ADB's `grok_adb\heartbeat` (0.59 s, looped).
- **verified** SIMBOARD keeps a squad in a smart terrain's list until it reaches its next target
  (`se_smart_terrain:on_reach_target`); 0.6.0 counts a squad only within 100 m of the place on the same level.
- **verified** `npc:memory_time(obj)` = latest of visual / sound / hit memory, in `Device.dwTimeGlobal` = `time_global()`.
- **inference** NPC loot is generated at death (`death_manager.create_release_item`), so living NPCs rarely carry meds.
- **verified** Generic stalker schemes: `LoadScheme(file, scheme, modules.stype_stalker)`; `setup_generic_scheme` ->
  `xr_logic.assign_storage_and_bind` -> `add_to_binder`; `configure_actions` adds the evaluator's false precondition
  to `xr_actions_id.state_mgr + 2` and `alife` (pattern of `xr_help_wounded`, `axr_npc_vs_box`). Id 197120 unused.
  **verified** `on_game_start` (our `LoadScheme`) runs from `start_game_callback`, called in the A-Life constructor
  before the save is loaded (`alife_simulator.cpp`), so before any NPC binder.
- **verified** MCM `type = "preset"` widget (`content`, `presets = {value = {option = value}}`, same page) exists in
  GAMMA's MCM; tab names via the group's `text`.
- **verified** `strformat` (`_g.script`) only fills `%s`. A `gameplay_notification` static never expires with
  `m_endTime = -1` (`StaticDrawableWrapper::IsActual`).
- **verified** `CUIGameCustom::Render` draws dialogs added with `AddDialogToRender` after custom statics, so a
  full-screen black dialog covers BHS bars (0.6.0 black layer).
- **verified** `gameplay_disguise`: suspicion runs in `npc_on_update`; `expose_actor` -> `set_comm(default_comm)`;
  `is_actor_disguised()` public, suspicion values are file locals.
- **verified** `sed -i` in git bash strips CRLF: don't use it on game files.
- **verified** The engine's kill-wounded (`stalker_kill_wounded_actions.cpp`: reach within 3 m, aim, sound
  `eStalkerSoundKillWounded`, one shot with the slot-2 pistol if it can kill, else a "virtual" hit) only targets a
  wounded `CAI_Stalker` (`CStalkerPropertyEvaluatorEnemyWounded`). Lua `xrs_kill_wounded` is off in both profiles
  (LSZ AI Tweaks `enable = false` wins over 123- Modular Tweaks) and excludes the actor (`is_wounded`: id ~= 0).
- **verified** With runtime god mode `CActor::Hit` returns before `CActor__BeforeHitCallback` and the eHit callback
  (`Actor.cpp`), so a hit on the downed player can't be seen from Lua; the finishing watches the shooter's magazine.
- **verified** `enable_memory_object(obj, false)` doesn't drop an enemy already selected (kept while visible,
  `CEnemyManager::need_update`) and is undone when the NPC sees him again (`SMemoryObject::fill`);
  `memory_remove_links(obj)` clears every memory and the selection (0.6.14). The modded exes cache the enemy
  check (`CEnemyManager::useful`) for 200 +-97 ms, so it must be repeated once that ran out (0.6.16).
- **verified** `on_enemy_eval` (sent by `xr_combat_ignore.is_enemy`) also decides for mutants: `combat_ignore` is
  loaded for `stype_mobile` (`modules.script`). The enemy / visual memory managers have no god-mode check.
  `set_enemy` is bloodsucker-only, `make_object_visible_somewhen` stalker-only (`script_game_object_use2.cpp`,
  `script_game_object3.cpp`).
- **verified** `state_mgr_weapon` unstraps only `best_weapon()` (its "unstrapped now" check compares the active item
  with it), so a state's `weapon_slot` can't force a pistol.
- **verified** A news line (`CUIGameLog`, `ui_main_msgs_short` color animation) starts its fade timer at its first
  update (`UILanimController.h` `UpdateColorAnimation`, start time -1 until then) and `CUIWindow::Update` skips hidden
  children: news received while the window is hidden show their full time once it is shown. 0.6.5 moves the window
  off screen instead. Public news hook: `on_news_received` (`callbacks_gameobject.script`, modded exes).
- **verified** `xr_sound.set_sound_play` returns the sound already playing for that NPC if there is one (then ours
  doesn't play), nil if the theme has no line for his community (`wounded_medkit`: no ecolog / monolith).
- **verified** Vanilla `post_combat_idle.script` (every stalker, from `xr_motivator.script`; no MO2 mod ships it)
  replaces `property_enemy` in the motivation and combat planners: true for 20-25 s after the enemy is lost
  (`db.storage[id].post_combat_wait.timer`, 0 = no wait, nil = recomputed when the enemy is gone). Any scheme needing
  `property_enemy` false waits that long after combat; `utils_obj.get_current_action_id` 89 = combat planner.
- `xr_sound.set_sound_play` returns the theme's sound object (`:playing()`); NPC script sounds are not counted by
  `active_sound_count` (**inference**: that counts the engine sound player).
- 2026-12-02, player report with "[Vasgen's Cozy Spots] Bar (Rostok) Expansion" (VCS S2 Wormhole 1.5: "carried to
  Rostok, woke up in backrooms with broken textures, crash when the wake-up ended"). Not reproduced. Wormhole replaces
  the Bar's level geometry (not `level.ai` / game graph); its rooftop spot is above our `bar_actor_sleep_zone_id` point.
  **verified** its `level.cform` keeps the floor at y 0.10-0.156 there (same as GAMMA's "442- Expanded & Fixed Maps").
  Autotest, profile `G.A.M.M.A` with Wormhole at row 3, save `claude wormhole test` (copy `claude_wormhole_test`,
  `-Isolated`), live link 1.0.1: runs 20261202-100412 `bar_wake` PASS (same level) and 20261202-100713 `go_ros` PASS,
  `bar_wake_far` PASS (level change from Wild Territory); no FATAL, no Revival / Wormhole Lua error; screenshots show
  normal textures. **inference**: the player's install mixes Bar files (Wormhole below GAMMA's Bar map mods: their
  `level`/`geom`/`cform` with Wormhole's lightmaps/LODs/`level.hom`). Waiting for the player's log and load order.
  Expand's own `appdata\revival_system\places.ltx` has `bar_actor_sleep_zone_id` **off**.
- **verified** (run 20261202-100412) loading a save while an NPC still talks to the player (our thank-you dialog
  open) is fatal: vanilla `xr_motivator` `net_destroy` (copy in Oleh's Extended MovementSFX) calls
  `db.actor:stop_talk()` after the actor is gone. Our dialog can't be broken off, so a player could only load or quit
  out of it. Fixed in 1.0.2 (talk ended in `actor_on_net_destroy`), corrected in 1.0.3: **verified** (run 20261202-102108)
  at the load the player is no longer talking while the savior still is, so each side is checked on its own. Regression scenario `talk_load`.
- **verified** (2026-12-02) the MO2 executable "Anomaly QUARK" runs `AnomalyDX11AVX.exe`, which on this PC is
  Quark Engine v1.5.2 on top of modded exes 2026.11.21, not GAMMA's default exes: autotest results are Quark results.

## Sleep Place Editor merged (1.2.0, Expand 2026-12-03)
- Expand: the editor becomes a tab of Revival System's MCM page; maps as a third row of tabs (Claude's proposal, chosen
  over a map dropdown: **verified** MCM fires `on_selection_functor` inside the dropdown's own LIST_ITEM_SELECT, so
  rebuilding the page there is the addon 0.1.1 crash pattern, and **inference** time events don't run while the menu
  pauses the game). No on/off switch for the editor (Expand: every player sees it, "Go there" teleport included).
- The 2026-11-20 reason for a separate entry (changed option paths) no longer holds: the main page has had tabs since
  0.6.0; `places` adds paths and changes none. **verified** `ui_mcm.script` handles level 3 (`tr_index`, `Open_to`,
  `Register_Tree(tr+1, path, group.gr)`; tab row key `ui.tree[3]["revival_system/places"]`).
- Strings `ui_mcm_revival_system_places_*`, `st_revival_system_places_*`, list `revival_system_places_new_faction_lst_*`
  (no clash with the old addon's `*_editor_*` file). Save key `revival_system_places_go` (old key read when the addon is gone).
- Old addon still installed: log line + orange note on "Add and share"; it keeps working (API 1), so the player sees
  two editors until it is removed. Its repository / README are not changed yet (public: Expand decides).
- Version bump done by hand, not with `tools\bump.ps1`: its dry run would also have rewritten the historical `(1.1.0)`
  feature markers in code comments and the 1.1.0 history lines.
- 1.2.0 built 2026-12-03, run automatically (suite `places`, 10 of 10 PASS), not yet tested by Expand.
- Test plan (suite `places`, written 2026-12-03): see `tools\autotest\README.md` "Revival System Sleep Place Editor".
  Proof per scenario = the editor's own state after a click through its MCM tree (record fields from `revival_system_places`,
  the test list file, the fake window's message text and OK callback, the rebuilt tree). Expected ids / names / paths from the
  runner's own rules. Launches: one on `claude_test` with the 9 scenarios (~5 min), one `-Isolated` with `ed_go_level` (~3 min).
  For Expand (not automatable): the real MCM window: clicking tabs, page rebuild after OK, renamed / new tab shown at once,
  several changes in a row, main menu after leaving a game with a map tab open, the orange old-addon note, Russian texts.
  Run 20261203-125619 (profile `Claude Test`, save `claude_test` at Truck Cemetery, live link = 1.2.0 code, old addon disabled
  there, Quark on Modded Exes 2026.11.21, 3 min): 9 of 9 PASS (82 checks: `ed_basics` 16, `ed_add` 15, `ed_set` 8, `ed_builtin` 12,
  `ed_rename` 8, `ed_export` 6, `ed_reload` 5, `ed_busy` 4, `ed_go_here` 8), 0 Lua errors, 0 FATAL. **verified**: tab order
  main..payment, places; 17 map tabs (no built-in place on Truck Cemetery); "Go there" 0.00 m, facing equal to the place's heading.
  Run 20261203-125942 (`-Isolated`, 2 min): `ed_go_level` FAIL `new_level`, `at_point` = **test bug, verified**: the check step
  read its DATA line with `S.data and match(...)`, which keeps only the first value (level and point nil). **verified** from the
  log: "Go there" changed the level Truck Cemetery -> Agroprom (`agr_army_sleep_id`) and the runner resumed there; 0 Lua errors.
  Rerun 20261203-134655 (`-Isolated`, same setup, 2 min): `ed_go_level` PASS (6 checks): Truck Cemetery -> Agroprom, player 0.50 m
  from `agr_army_sleep_id`'s wake-up point 4 s after the runner resumed (limit 1 m; **inference**: the 0.47 m sideways offset is
  movement after the placement, not a wrong target), 0 Lua errors, 0 FATAL. With that all 10 `places` scenarios have passed.

## Quiet anomalies (1.9.0, moved from CLAUDE.md 2026-12-18)

- `revival_system_zones.start(pos)` at the knockdown disables the enabled anomalies within 30 m (**fixed**; one scan,
  Expand's OK) and replays their idle particles; `stop()` (core `stop_parts`, same-level carry, first update) enables
  them again. MCM `screen/quiet_zones` (default on until 1.9.6, off and experimental since 1.9.7).
- Own `save_state` / `load_state` (`m_data.revival_system_zones`, `v`): ids still off are saved and fixed after load;
  MCM button `screen/zones_reset` (`button(ui)`) does it on demand.
- Only our own ids, never all disabled zones: Dynamic Anomalies, `bind_anomaly_field` and quest effects switch zones
  off on purpose.

## Way-on-foot search time (measured 2026-12-18, 1.9.5)
Offline with the engine's LuaJIT (`external\luajit\luajit.exe`), farthest pair of ground cells per map:
zaton 11 104 cells / 12-13 ms, k01_darkscape 9 482 / 8 ms, jupiter 9 046 / 7 ms, marsh 5 731 / 4 ms,
escape 5 150 / 4 ms. Worst case (no path, whole area searched) about 20 ms; the 20 000-cell cap (1.9.4) never
triggers on vanilla maps.

## Balance presets (1.10.0, Expand 2026-12-24)

**MCM** `main/balance` Easy / Normal / Hard, `main/custom_balance` (off). Source: `revival_system_balance.script`. All values below are hidden sliders.

| Value | Easy | Normal | Hard |
|---|---|---|---|
| `own_chance` killer / freedom / bandit / renegade (2.1.0, no MCM option; others 100) | 95 / 95 / 80 / 75 | 85 / 90 / 55 / 50 | 75 / 85 / 40 / 35 |
| `neutral_chance` | 75 | 50 | 35 (25 until 2.0.1; Expand 2027-01-01) |
| `down_time` | 45 | 30 | 20 |
| `wait_loss` | 15 | 30 | 45 |
| `meds_bonus` | 20 | 15 | 10 |
| `quick_min` | 25 | 10 | 0 |
| `quick_cooldown` | 12 | 24 | 48 |
| `falloff_half` | 120 | 60 | 30 |
| `falloff_floor` | 50 | 30 | 15 |
| `road_fights` | 1 | 2 | 3 |
| `road_range` | 50 | 75 | 100 |
| `road_sneak` | 60 | 40 | 20 |
| `road_sneak_max` | 95 | 85 | 75 |
| `wake_health` | 35 | 20 | 10 |
| `limb_health` | 75 | 50 | 25 |
| `rescue_radius` | 100 | 80 | 60 |
| `pay_price` | 50 | 100 | 150 |
| `pay_goodwill` | 50 | 100 | 150 |
| `pay_hours` | 168 | 72 | 48 |
| `pay_interest` | 25 | 50 | 75 |
| `decay_rate` | 1 | 2 | 4 |
| `decay_floor` | 30 | 15 | 10 |
| `decay_grace` | 24 | 12 | 0 |
| `em_loss` | 1.5 | 3 | 4 |
| `em_device` | 5 | 10 | 15 |
| `beacon_carry_hours` | 240 | 168 | 96 |
| `beacon_trade_chance` | 50 | 35 | 20 |
| `beacon_hours` | 72 | 48 | 24 |
| `theft_chance` | 5 | 10 | 20 |
| `theft_grace` | 24 | 0 | 0 |
| `theft_savior` | 25 | 50 | 75 |
| `buy_greed` | 35 | 50 | 75 |
| `buy_savior_extra` | 10 | 25 | 50 |
| `buy_bargain_cut` | 35 | 25 | 15 |
| `buy_threat_cut` | 60 | 50 | 40 |
| `buy_threat_hostile` | 25 | 50 | 75 |
| `radius` | 60 | 60 | 60 |
| `found_radius` | 15 | 15 | 15 |
| `reopen_time` | 20 | 20 | 20 |
| `base_more` | 30 | 30 | 30 |
| `carry_speed` | 3 | 3 | 3 |
| `road_delay` | 10 | 10 | 10 |
| `limb_other` | 100 | 100 | 100 |
| `survive_<cause>` | 100 | 100 | 100 |

- Fixed, no slider: `fall_speed_<cause>`, `stall_time`, `buy_threat_gw` (100, x `pay_goodwill`), the decay factors of item, place, ground and anomaly.
- Why Normal changed: walking distance from random ground to the nearest place on the same map: median 244 m (15 min), 90 % within 609 m (22 min), so a half-life of 120 min hardly mattered. GAMMA's emissions (24 h) and psi storms (48 h) average about 2 per game day.
- `decay_floor` stays above 5 % in every preset: a beacon needs more than that to send.
- Goodwill 150 % on Hard: an unpaid debt costs 600; at 200 % (800) one debt nearly makes a neutral faction hostile (about -1000).
- Distances: with "Only if seen or heard" on, friendly and neutral rescuers up to 150 m who noticed the player (or within `found_radius`), the same in every preset; off, anyone within `rescue_radius`. Companions up to 150 m always. Enemies within `radius`, whoever downed the player, and any enemy who hits a rescuer in the real fight.
- No enemy within `radius` when help is found = no fight (as before 1.10.0): the hit rule needs a running real fight. An enemy the savior meets on his run still opens it again (`enemy_of`).
