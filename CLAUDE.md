# Revival System by Expand

Goal: when the player is "killed", nearby companions / friendlies / neutrals can rescue them, carry them to a base
and revive them there, for a price. Built step by step (see "Build progress"); this file holds the design.

## Design (Expand's decisions, 2026-11-17)

### Trigger
- Only deaths from causes enabled in MCM. Cause = tracked from the last hit before death (hit type + who).
- Deaths caused by an emission / psi storm: never rescued. Other causes while an emission / psi storm is running:
  rescued as usual (if the cause is enabled and everything else fits).
- Rescuers: companions (always), friendlies, neutrals (MCM chance). Friendlies / neutrals only fight enemies that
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
- Rescuers secretly get +100% HP and +100% damage (MCM "Rescuers boost", default 100 %, since 0.2.1) while fighting for the player (real fight: through hit callbacks;
  calculated: power multiplier). Removed afterwards.
- No killer (bleeding, hunger, thirst ...) → no fight, straight to the carry.
- All rescuers die → real death.
- While knocked down the player takes no damage and enemies treat them as dead.
- ~~MCM revive mode / luck roll~~: replaced in 0.6.0 by a survival chance per cause (see "0.6.0 decisions").

### Carry and wake-up
- Carried (off screen: teleport + game time forward by distance) to the nearest base that is neutral/friendly to
  both the player and the rescuer. No base qualifies, or underground lab → fallback to a safe spot.
- Brain Scorcher still on → never carried to a base / safe spot on the levels it blocks.
- ~~Player is laid on a sleeping bag~~ (no bag, Expand 2026-11-25: the wake-up points are set by hand); the rescuer stands about
  1.8 m in front of the player, looking at him, and stays put until the dialog ends (until the wake-up ends since 0.6.60; step 6 extends it).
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
- Player options: pay / take a debt task with a timer (24 h to 1 week, by harshness preset) / refuse (goodwill loss
  with that faction). MCM harshness presets scale price, goodwill loss and debt time.
- The debt is paid to the rescuer (he keeps a map marker). Rescuer dies → debt task cancelled, no penalty.
- Debt timer runs out unpaid: only a goodwill loss with that faction, bigger than for refusing (scaled by preset).
  No hostility, no bounty hunters.

### Items
- Kept on the player: slotted items, quest items, ammo for equipped guns, mags in the rig (Mags Redux integration),
  meds, food.
- Everything else: into a placeable backpack at the knockdown spot, snapped to the nearest AI node (always reachable
  ground), marked on the map as a stash.

### Stash decay, theft, beacon (released in 1.1.0, 2026-12-03: GitHub Release v1.1.0; design notes below)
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

### Ironman
- MCM: does a revival cost an Ironman life (vanilla spare lives: new-game loadout + granted over time).
- Last life (Expand, 2026-12-03, 1.7.0): with "Revival costs a life" on, no revival (real death: no spare life to pay with); with it off the free revival works on the last life too. Fallback without the taken-over count: the last life always blocks (vanilla has deleted the saves already). (A free rescue on the last life with the cost on was tried and reverted the same day.)

### 0.6.0 decisions (Expand, 2026-11-20, after testing 0.5.5)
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
- 0.6.57 (Expand): every death gets the mod's full black screen, whatever the MCM settings ("Enable rescues" off too).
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
  (`factionID_hud_mcm.HUD`) since 0.2.2. 1.5.0 (B5, Expand): `HUD_WINDOWS` removed (back in 1.7.1, Expand 2026-12-03); those mods may hide themselves on the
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

## Files (log tag `[RevivalSystem]`)
- `src/gamedata/scripts/aaa_revival_system.script`: core (death catch, cause, knockdown sequence `seq`, carry start,
  wake-up, callbacks, save/load, MCM defaults table `DEFAULTS`, public functions). Early file name on purpose (runs
  before GAMMA's damage balancer). 1.4.0 split the rest into the six parts below. The core owns `seq` and hands every
  new value to the parts' `set_seq`; in its `on_game_start` it calls each part's `bind(core)` with
  `{cfg, DEFAULTS, FAILED, die, start_blackout, cooldown_active}`. Parts never call each other at load time. The
  1.3.x module tables are gone: `aft.*` / `GU.*` / `fin.*` names in the history below now live as plain functions in
  these files (e.g. `aft.kneel_over` -> `revival_system_rescue.kneel_over`, `fin.update_mutant` -> local in
  `revival_system_finish`, `aft.fx` -> `revival_system_fx.blink_event`, `aft.why` -> core `why_of`).
- `src/gamedata/scripts/revival_system_fx.script` (1.4.0): screen and sound effects (fall / wake camera, blinks,
  heartbeat, pale and dim screen, black layer, explosion deafening). Exports `PP_ID`, `SHOT_PP`, `BLACK_ID`, `DIM_ID`,
  `FADE`, `BLACK_VOL`, `BLINK`.
- `src/gamedata/scripts/revival_system_hud.script` (1.4.0): HUD hiding (BHS statics, news window; callbacks `revival_system_on_down` / `_on_up` since 1.5.0),
  debug menu, "Give up" key and hint, wake message, death reason, PDA sound mute.
- `src/gamedata/scripts/revival_system_limbs.script` (1.4.0): Body Health System limbs (`recieved_damage` wrapper,
  `limbs_now`, `restore_limbs`, `head_gone`).
- `src/gamedata/scripts/revival_system_saves.script` (1.4.0): Ironman lives, save block, autosave hold.
- `src/gamedata/scripts/revival_system_finish.script` (1.4.0): blinding enemies, the finishing (shot / mutant attack);
  exports `RUN_BASE` / `RUN_SPEED` / `RUN_MAX` / `RUN_STUCK`.
- `src/gamedata/scripts/revival_system_rescue.script` (1.4.0): rescue on the spot (enemies, real / calculated fight,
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
  `mods\revival-system-sleep-place-editor` (read its `CLAUDE.md` "Technical notes": every MCM crash rule there still
  applies). MCM tab "Sleep places" = `mcm_tab()`, called from `revival_system_mcm.on_mcm_load`.
- `src/gamedata/configs/misc/revival_system_bases.ltx`: `[revival_system_places]` (24 built-in places, owners
  auto), `[revival_system_map_names]`, Brain Scorcher levels.
- `src/gamedata/scripts/revival_system_mcm.script`: MCM (id `revival_system`, tabs main / causes / rescue / screen / items / stash /
  payment / places, paths `revival_system/<tab>/<opt>`); defaults must match `DEFAULTS` (tab map `TAB` in the core).
  Tab `places` is a group, not a page: its pages are MCM tree level 3 (`revival_system/places/new`, `.../m_<level>`).
- `src/gamedata/scripts/revival_system_help.script`: generic NPC scheme, the savior runs to the player and kneels.
- `src/gamedata/scripts/revival_system_meds.script` + `configs/misc/revival_system_meds.ltx`: medicine per cause.
- `src/gamedata/configs/ui/revival_system_black.xml` + `textures/ui/revival_system_black.dds`: the black layer.
- `src/gamedata/anims/revival_system_*.ppe`: generated by `tools/build_revival_fx.py` (knockdown pulse, blackout,
  wake-up). `KNOCK_LID` in the core script must match `KNOCKDOWN_LID` there.
- `src/gamedata/anims/camera_effects/revival_system/{fall,wake}_*.anm`, `breath.anm`: generated by
  `tools/build_revival_cam.py` (method and wake curve from Sleep Animation, Fenix / denis_62587).
- `src/gamedata/configs/text/{eng,rus}/*.xml`: generated by `tools/strings.py` (edit strings there).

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

## Open items
- Modder's review B4-B7 (Expand, 2026-12-03): B5 HUD callbacks done (1.5.0). B6 Ironman: keep MCM "Revival costs a
  life", vanilla's count taken over (1.6.0; Seraphim and deaths another mod cancelled are not counted). B7 payment: no
  change (the player's own money never enters the price; the current formula stays). B4 savior walk fallback: skipped (Expand).
  1.6.0 tests (7 `im_*` scenarios) written, not run: Expand wants all tests later.
- Code review 2026-12-03: every item done in 1.7.0 (Expand approved 1-5 and 13 first, then "do everything" for 6-15; 12: keep
  MCM `limb_bone` and the FOMOD "Full limb fix", the hint notes the overlap). Left on purpose: the road's `valid` / `hostile` copies of the carry's (ten lines,
  a cross-module dependency would cost more), the two progress trackers of the savior's run (they measure different things).
  1.7.0 tests: run 2026-12-03, all PASS (CHANGELOG).
- (done 2026-11-26) README.md, LICENSE, public repository `expand0501/revival-system`, release v1.0.0.
