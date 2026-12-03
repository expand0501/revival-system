# Revival System — technical design (draft 1, 2026-11-17)

Gameplay decisions: `CLAUDE.md` → "Design". This file says how each piece is built.
Labels: **verified** = read in code, **inference** = reasoned, **unknown** = must be tested in game.

## 1. Files (planned)

| File | What |
|---|---|
| `scripts/aaa_revival_system.script` | Core: hooks, state machine, save/load. Early name on purpose (see 2.3). Log tag `[RevivalSystem]`. |
| `scripts/zzz_revival_system.script` | 1.3.0: late name on purpose; its `on_game_start` calls the core's `late_start()` (death handler, wrappers of other scripts' functions), see 2.3. |
| `scripts/revival_system_fight.script` | Rescuer/enemy selection, calculated fight, real-fight boost and timeout. |
| `scripts/revival_system_carry.script` | Base choice, backpack + item split, teleport, time skip, bed placement. |
| `scripts/revival_system_dialog.script` | Dialog text functions, price, debt, goodwill. |
| `scripts/revival_system_saves.script` | 1.4.0: Ironman life bookkeeping, save block, autosave hold (planned as `revival_system_ironman.script`; in the core until 1.4.0). |
| `scripts/revival_system_fx.script`, `_hud`, `_limbs`, `_finish`, `_rescue` | 1.4.0: parts split out of the core (effects, HUD, BHS limbs, finishing, rescue on the spot); see `CLAUDE.md` "Files". |
| `scripts/revival_system_mcm.script` | MCM menu (`revival_system`); defaults table in the core script. |
| `scripts/modxml_revival_system.script` | DXML: adds our dialog to `gameplay\dialogs.xml`. |
| `configs/misc/revival_system_bases.ltx` | Base and safe-spot table (2.6). |
| `configs/text/{eng,rus}/st_revival_system*.xml` | Strings (rus = cp1251). |
| `anims/camera_effects/revival_system/*.anm` | Fall + lying-on-ground camera; wake-up = Sleep Animation's `wake_*.anm` (credit Феникс / denis_62587). |
| `anims/*.ppe` (post-process effectors) | Blackout pulse, blur, fade in. |

## 2. Pieces

### 2.1 Death cause tracking
- `actor_on_before_hit` (always registered, only a few assignments): remember last hit type (`hit.*`), who id,
  time. No other work there.
- In the death event: hit less than ~2 s ago → that hit type / attacker. Otherwise status cause, checked in order:
  bleeding (`db.actor.bleeding > 0`), radiation, thirst (GAMMA `actor_status_thirst`), hunger (satiety), psy.
  **verified** the engine calls the death event with `GetWhoHitLastTimeID` (`entity_alive.cpp:226`), so whoID alone
  can be an old attacker: the timestamp decides.
- MCM cause toggles: bullets, melee/mutant bites, explosions, fire/anomalies, radiation, psy, bleeding,
  hunger/thirst, falls.

### 2.2 Catching the death
- **verified** When health reaches 0, every scheduled update calls `KillEntity` → `actor_on_before_death`
  (`Entity.cpp:263`, `entity_alive.cpp:224`); `flags.ret_value = false` cancels it
  (`bind_stalker_ext.script:285`). Azazel restores health with `set_health_ex(1)` right away (same file pattern).
- Our handler checks, in order: mod enabled → cause enabled in MCM → cause is not the emission / psi storm itself
  → not the last Ironman life (2.8) → at least one rescuer (2.4). Any "no" = do nothing, normal death.
- Emission / psi storm as the cause (**verified** in vanilla code):
  - Emission wave: `surge_manager` kills the player outside cover with `db.actor:kill(db.actor)`
    (`surge_manager.script:1300,1352`), so whoID = the actor itself and there is no fresh hit, while
    `surge_manager.is_started()`.
  - Emission psy hits and psi-storm vortex hits: `hit.telepatic` / `hit.shock` with `draftsman = db.actor`
    (`surge_manager.script:962-977`, `psi_storm_manager.script:418-452`) while an event runs.
  - Any other cause during an event → rescue allowed. Then the fight is always calculated (the wave kills every NPC
    outside cover, `kill_objects_at_pos`, so a real fight would wipe out the rescuers); an event that starts during
    a real fight switches it to calculated at once. The time skip of the carry runs past the end of the event
    (vanilla sets `time_forwarded` for this, `surge_manager.script:78`; **unknown**: confirm in game that the event
    ends cleanly). A wave hitting the knocked-down player calls the death event again; our handler cancels it
    because the sequence is running.
- "Yes" → `flags.ret_value = false`, `set_health_ex(1)` at once (so the event fires only once and no other handler
  sees a second death), start the sequence.
- If the sequence ends in a real death (rescuers lost, unlucky roll): `db.actor:kill(db.actor, true)`.
  **verified** `true` bypasses the before-death callback (`Entity.cpp:268`), so Ironman doesn't count it twice.

### 2.3 Knockdown (player on the ground)
- Input off (`level.disable_input`), HUD hidden, weapon hidden (`level.show_weapon(false)`, as Sleep Animation).
- Camera: our fall `.anm` then a cyclic lying `.anm` (slight breathing, head turned toward the fight). Generated
  with a tool like Sleep Animation's `tools\build_sleep_anim.py`. Pulsing blackout `.ppe` = drifting in and out.
- **Immune**: health is kept at 100 % (hidden, HUD is off) during the whole sequence; set to 20 % at wake-up.
  In addition our `actor_on_before_hit` sets `shit.power = 0` while knocked down. **verified** GAMMA's Actor
  Damage Balancer applies damage itself from `shit.power` in its own `actor_on_before_hit`
  (`grok_actor_damage_balancer.script:720-751`), so this only works when our handler runs first.
  **verified** base GAMMA's `axr_main` calls handlers in registration order; **verified** (2026-11-25) scripts start in
  file-name order, so `aaa_revival_system` registers before `grok_actor_damage_balancer`.
  1.3.0: only the hit handlers register early. The death decision registers late, from `zzz_revival_system.script`
  (POST tier where the engine has callback tiers, 2026.10.11+; GAMMA 0.9.5's MT-TEST_2026.5.5 has none), so every
  other mod that cancels the death has decided first; a cancelled death is left alone. Health at 100 % is the
  safety net if the order is different.
- **Enemies treat you as dead**: for every enemy in range, `npc:enable_memory_object(db.actor, false)`
  (**verified** works on stalkers and mutants, `script_game_object2.cpp:273`), plus an `on_enemy_eval` handler
  (**verified** `xr_combat_ignore.script:85`) that returns "not an enemy" for the actor. Both are undone when the
  sequence ends (also on load / level change). `on_enemy_eval` is registered only during the sequence.
- Saving blocked during the sequence (`on_before_save_input`, **verified** vanilla uses it).
- Sound drifting in/out: `level.set_snd_volume(x)` pulses the world volume down and up together with the blackout.
  **verified** it only sets the runtime factor `psSoundVFactor` (`level_script.cpp:1083`), not a console variable,
  so it is never written to the player's settings and a crash can't leave the volume low. It exists in the
  installed exes, and GAMMA itself uses it (`true_first_person_death.script`, psy antenna). The value is read
  with `get_snd_volume` first and restored at the end, on load and on level change. On top: our own 2D sounds at
  normal volume (heartbeat, ear ringing, breathing), so the world sounds muffled and far away.
  Real reverb: the engine has `snd_efx_reverb_overwrite_*` console commands, but they are saved settings and do
  nothing unless the player turned EFX on, so they are not used.

### 2.4 Rescuers and enemies
- One scan at knockdown: `level.iterate_nearest(actor_pos, radius)` (MCM radius, default 60 m).
- Rescuers: alive, not wounded stalkers. Companions (`axr_companions.companion_squads`) always; friendlies;
  neutrals after the MCM chance roll. A friendly / neutral joins only if at least one enemy is hostile to it
  (or there is no enemy at all: status death).
- Enemies: the attacker (if alive) + every alive stalker/mutant in range hostile to the actor.
- The "savior" (who talks to you later) = a companion if any, else the highest-rank rescuer.

### 2.5 Fight
- **Calculated** (MCM mode 1, and the tail of mode 2): rounds of side power vs side power, adapted from vanilla
  `sim_offline_combat.simulate_battle` / `calculate_npc_power` (**verified**: stalker power = rank, mutant power =
  class × max rank, faction multipliers from `misc\offline_combat_simulator.ltx`). Rescuer power × 2 (the secret
  boost). Losers are really killed with `npc:kill(winner)` so corpses, loot and relations are normal; winners lose
  some health. Kills are recorded (name, rank / mutant class) for the dialog and the price.
- **Real fight** (MCM mode 2, up to N s, MCM): rescuers are told to attack (`set_enemy`), and while it runs
  `npc_on_before_hit` / `monster_on_before_hit` (**verified** callbacks exist, `axr_main.script:116,131`) double the
  damage rescuers deal and halve the damage they take (= +100 % HP). Registered only during the fight.
  A throttled check (every 500 ms, only during the fight) ends it when one side is gone; at N s the calculated fight
  resolves what's left. Deaths are recorded from `npc_on_death_callback` / `monster_on_death_callback`.
- All rescuers dead → real death. Won → MCM revive mode: always / luck roll.
- **Built in 0.2.0** (differences from the plan above): no `set_enemy` (the AI fights by itself; rescuers were picked
  because they are hostile to an enemy, companions fight the player's enemies). The boost also corrects health,
  because G.A.M.M.A.'s grok_bo applies stalker damage through health. Calculated fight: every fighter hits a random
  opponent per round (not side vs side), power scaled by health, floor 1500 for stalkers. Story NPCs and
  invulnerable enemies don't fight (stay blinded). Calculated mode is settled 2 s after the fall; blackout once the
  fight is over and at least 8 s on the ground. Loss: real death under the black screen (`black_infinite.ppe`),
  Ironman's first count of the cancelled death is taken back from the save files first.

### 2.6 Carry to a base
- Base table `revival_system_bases.ltx`: one section per base: sleep zone story id, level, owning faction(s).
  Seeds: the 24 vanilla actor sleep zones (`pda.script:394`, **verified** story ids such as
  `bar_actor_sleep_zone_id`). Secret / unowned ones (`esc_secret_sleep`, `pol_secret_sleep`,
  `val_abandoned_house_sleep` ...) go to the safe-spot list instead.
- Bed spot (Expand: sleeping bag): the sleep zone's position (its server object, by story id) snapped to the
  nearest AI node, and a vanilla sleeping bag `ph_sleepbag` is spawned there for the player to lie on
  (**verified** vanilla spawns it the same way, `item_tent.script:134`); removed after the dialog. No hand-recorded
  beds. (A per-base position override in the table stays possible if one spot turns out bad in testing.)
- (Order replaced in 0.7.2, see CHANGELOG.)
- Choice: nearest base (same level first, then by level distance) whose faction is neutral or friendly to both the
  actor and the savior. None, or underground level → safe spot: the nearest safe point from the safe-spot list
  (secret sleep spots, lab exits), else the knockdown spot moved away from the fight.
- Brain Scorcher: while info `bar_deactivate_radar_done` is missing, bases and safe spots on the levels it blocks
  are skipped. **verified** its psy zones are switched off by that info on Radar, Pripyat and CNPP
  (`configs\scripts\radar\rad_psy_zone_*.ltx`, `pripyat\pri_psy_zone_1.ltx`, `stancia_1\aes1_psy_zone_1.ltx`);
  even the Pripyat sleep spot `pri_a16_sr_sleep` waits for it. **inference** levels only reachable through Radar
  (Pripyat Outskirts, Generators, CNPP 2) are skipped too. The Miracle Machine (X16, Yantar) is ignored: Yantar
  bases are always allowed (Expand).
- Teleport + time skip as vanilla fast travel (**verified** `game_backpack_travel.script:80-93`):
  `level.change_game_time` by distance (MCM walking speed), mark surge / psi storm `time_forwarded`, then
  `set_actor_position` or `ChangeLevel`. Savior squad: `TeleportSquad` (**verified** `_g.script:522`).
- Cross-level: the level change reloads scripts, so the sequence state lives in `m_data` and resumes on
  `actor_on_first_update`.
- **Built in 0.4.0** (`revival_system_carry.script`, `configs/misc/revival_system_bases.ltx`): owners per sleep spot
  in the ltx (DLTX-extendable), plus a live check: squads assigned to smart terrains within 60 m of the spot
  (SIMBOARD, once per rescue) must not be hostile to the actor or the savior, no mutant squads. Order (0.4.1, Expand): the
  player's level first (bases, then safe spots = no owner), then other levels (bases, then safe spots), nearest
  first; none = wake where you fell. Brain Scorcher: a level list in
  the ltx, skipped while `bar_deactivate_radar_done` is missing unless the player is on that level. Time skip:
  distance / MCM speed + 10 min (max 24 h), vanilla `time_forwarded` flags. Savior's squad teleported (no story NPC
  in it), companions on the same level (`companion_squad_can_teleport`). **verified** the level change is a save +
  load and every load re-inits the script engine (`restart_all`, unless `-keep_lua`). Ironman is settled before the
  level change; the new level resumes under `black_infinite.ppe` and runs the usual wake-up after 2 s. Not yet: the
  sleeping bag and the savior's standing spot (step 5).

### 2.7 Items (built in 0.3.0, `revival_system_items.script`)
- At the blackout of a successful rescue: `alife_create("inv_backpack", level.vertex_position(actor lvid), lvid, gvid)`
  + `level.map_add_object_spot_ser(id, "treasure_player", ...)` like vanilla / GAMMA (**verified**
  `item_backpack.script`). Not added to `player_created_stashes` (no free backpack when emptied); vanilla
  `actor_on_item_take_from_box` removes the empty box and its spot.
- Kept: items in slots, quest items; MCM switches: vanilla keep list (`backpack_stash.ltx`), meds, food/drink,
  ammo for the guns in slots 1-3, belt, carried mags (`magazine_binder.is_carried_mag` via `rawget`).
- Item ids collected in one pass, then moved 25 per frame (time event) once the box is online (5 s timeout, then
  nothing moves). The wake-up waits for the move, at most 15 s after the blackout start.
- Step 4 (carry) must start after the move is done (the box has to be online, so on the knockdown level).

### 2.8 Ironman
- Decide from memory, not files: `alife_storage_manager.get_state().ironman` (`death_count`, `death_limit`).
  `death_count + 1 >= death_limit` → last life → no revival.
- After the death event (next tick): "costs a life" → memory `death_count + 1` (files already have it, vanilla
  handler); "free" → rewrite the save files back to `death_count - 1` with the same method as vanilla
  (`gamemode_ironman.script:101-150`). Same for Sleeping Ironman (**verified** same death handler).

### 2.9 Wake-up
- Actor on the sleeping bag, facing the savior's standing spot; fade from black + blur `.ppe`; Sleep Animation's `wake_s_p0.anm`
  (exact file chosen in testing). Health 20 %, every Body Health System limb at half
  (`zzz_player_injuries.health.<limb> = maxhp.<limb> / 2`, **verified** module tables; base GAMMA ships the
  Voiced Actor Refined copy of that script). BHS resets limbs in its own death handler, so we set them after.
- Radiation 0: `db.actor.radiation = 0`; psy health 100 %: `db.actor.psy_health = 1` plus
  `arszi_psy.set_psy_health(1)`. **verified** in the modded exes both properties set the value (not a delta,
  `script_game_object_script2.cpp:77,80`); `arszi_psy.set_psy_health` exists in GAMMA's Psy rework and in Psy
  Stress Remake. Bleeding: `db.actor.bleeding = 1` (the setter is `ChangeBleeding`, which heals wounds; vanilla
  Azazel's `heal_everything` does the same; **inference** stops all bleeding, test).

### 2.10 Dialog, price, debt
(Draft from before step 6; what 0.7.0 does: `CLAUDE.md` step 6 and the CHANGELOG.)
- Dialog in our XML added to `gameplay\dialogs.xml` by DXML; savior gets `set_start_dialog("revival_system_talk")`
  and `db.actor:run_talk_dialog(npc, false)`; lines use `<script_text>` (**verified** engine support,
  `PhraseDialog.cpp:182-206`). Text: cause, enemies killed (names / mutant types), distance.
- Savior held in place until the dialog ends: teleported next to the bed right before wake-up and talked to within
  seconds (**unknown** whether they need an explicit hold; test).
- Price = base × relation factor × fight factor (sum of killed enemies' power) × distance factor × preset; companions
  free. Options: pay / debt task (timer by preset, 24 h–7 days) / refuse (goodwill loss). Unpaid debt at the
  deadline = bigger goodwill loss. Goodwill via vanilla faction goodwill functions.
- Debt is paid to the savior: PDA task with a map marker on him (tracked by id, he can move between levels), and a
  "pay my debt" line in our dialog that only shows for him while the debt is open. Savior dies
  (`npc_on_death_callback`, plus a check on load for an offline death) → task cancelled, no goodwill loss.

## 3. MCM (draft)
Enable; death causes (toggles); rescue radius; neutral help chance; fight mode (calculated / real + timeout);
real-fight timeout (s); revive mode (always / luck) + luck chance; Ironman revival costs a life; harshness preset
(mild / normal / harsh → price, goodwill loss, debt time); walking speed for the time skip; debug log; debug "record
spot info" key (logs the chosen base / sleeping bag position, for testing).

## 4. Performance
- Always on: `actor_on_before_hit` (a few assignments), `actor_on_before_death` (rare), save/load.
- Only during a rescue: `on_enemy_eval`, NPC/monster hit callbacks, one nearby scan, a 500 ms check during the
  real fight, item transfer once. Nothing runs every frame outside a rescue.

## 5. Questions for Expand
- Q1 Sound: answered: no saved settings touched; runtime volume factor + own sounds (2.3).
- Q2 Real fight check every 500 ms: approved.
- Q3 Debt: answered: paid to the savior (2.10).
- Q4 Bed spots: answered: automatic sleeping bag at the sleep zone (2.6).
- Q5 Miracle Machine: answered: ignored, Yantar is fine.
