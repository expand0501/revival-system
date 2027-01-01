# Revival System: checked facts about game code

One line each: the fact | source | mirror | date. V = `reference/anomaly-1.5.3/scripts`, ENG = `src/xrGame` of `xray-monolith-baseline`, GM = gamma-main `modpack_addons`. All read 2026-12-29.

## Death and hits
- `actor:kill()` runs the death callback at once; kills of NPCs are queued, `alive()` stays true that tick | ENG/Entity.cpp:265-313 | baseline
- The final killer of the player is always himself | V/bind_stalker_ext.script:285-291 | vanilla
- The before-hit callback of the player also comes for power 0, but not in god mode; `show_indicators(false)` switches runtime god mode on | ENG/Actor.cpp:672-690, level_script.cpp:658-667 | baseline
- `set_health_ex` cuts at -0.01 to 1.0 | ENG/script_game_object4.cpp:451-457 | baseline
- `npc_on_death_callback` is sent only when the killer is a stalker or mutant | V/xr_motivator.script:396 | vanilla; no other copy in gamma-main, dev2
- GAMMA's `grok_bo` sets an NPC's health itself and leaves power 0.0001, only when the player is the shooter (line 506) | GM/G.A.M.M.A. Close Quarter Combat grok_bo.script:944-976 | gamma-main

## Psy
- Vanilla: at psy <= 0 a scene sets `psy_death_scene`, locks input and kills only when its counter is exactly 25; the flag makes every NPC ignore the player and is saved | V/arszi_psy.script:87-93, 118-124, 177-212 | vanilla
- `arszi_psy.save_state(t)` hands out the live table; `on_game_load()` resets the counter | V/arszi_psy.script:49-56, 118-120 | vanilla
- GAMMA: the scene is commented out; at psy <= 0.001 health is set to 0 on each update | GM/G.A.M.M.A. Psy rework arszi_psy.script:79-85 | gamma-main, dev2 the same
- Vanilla psy antennas set the world volume on every update once a level has one; GAMMA replaces that | V/sr_psy_antenna.script:151-157, bind_stalker.script:302 | vanilla

## Emission and psi storm
- Vanilla and "11- Preblowout Murder" send the psy hit with power 0 in cover; "265- NPCs Die in Emissions" (wins in 0.9.5.1, dev2) sends none | V/surge_manager.script:947-977; both GAMMA copies | vanilla, gamma-main
- `time_forwarded` moves the event only within 3600 s of its due time and isn't saved | V/surge_manager.script:576-581, 1531-1557 | vanilla; first part also gamma-main, dev2
- An event overdue by more than 216 s x time factor is skipped with a message | V/surge_manager.script:187, 206-209 | vanilla

## Thirst
- Vanilla: health drains above 2880 (level 2), level 3 starts at 4320 | V/actor_status_thirst.script:12-16, 173-180 | vanilla
- GAMMA: health drains above 6000 (level 3), stamina above 4000 | GM/G.A.M.M.A. Sleep Balance actor_status_thirst.script:12-16, 174-196 | gamma-main

## Items and tasks
- `IsItem("quest")` = `quest_item` or `kind = i_quest` | V/_g.script:3290 | vanilla
- A delivery task without its package goes back to stage 0; it fails only when the item no longer exists | V/tasks_delivery.script:239-263 | vanilla
- "Can switch online" is saved with the object | ENG/../xrServerEntities/xrServer_Objects_ALife.cpp:433, 605 | baseline

## Level change, zones, files
- `ChangeLevel` saves inside the call; without `anim` it sends no `on_before_level_changing` | ENG/alife_update_manager.cpp:204, 232; V/_g.script:428-436 | baseline, vanilla
- `enable_anomaly` / `disable_anomaly` take effect a frame later | ENG/CustomZone.cpp:1313, Level_network_messages.cpp:104 | baseline
- The ini reader drops whitespace outside quotes; an open quote reads on over line ends until an assert | xrCore/Xr_ini.cpp:38-68, 823-850 | baseline
- MCM refills an emptied input box | ui_mcm.script:1669-1674 | `reference/repos/mcm`

## Sound, keys, other mods
- The deafening after an explosion lasts as long as its hit sound (vanilla 6.0 s) | ENG/ActorEffector.h:58, ActorEffector.cpp:318-355 | baseline
- Quick save and quick load keys never reach `on_before_key_press` | V/level_input.script:12-15 | vanilla
- FDDA Redone replaces `enhanced_animations.script` with a stub; its item animations don't lock input | GM/447- FDDA Redone | gamma-main, dev2 the same
- `level.is_input_captured()` (baseline modded exes: true while input is off or a window holds it) does not exist on Quark; `level.disable_input()` also releases every held key | xray-monolith-baseline `level_script.cpp:787`, Quark 1.5.5 `level_script.cpp:706`
- With `g_god on` the player's condition update stops: health changes are stored until god mode ends | ENG/ActorCondition.cpp:214-219 | baseline
- `general_goodwill` (what makes an NPC hostile) includes rank and reputation; `get_general_goodwill_between` leaves them out | see `status` in `revival_system_dialog.script` | baseline

## Combat state, talk, storm (read 2027-01-01)
- `property_enemy` of stalkers is true with any `best_enemy`, wounded or not | V/post_combat_idle.script:24-43, 218-222 | vanilla
- A bullet on a wounded stalker gets power 1000 before the script callback | ENG/ai/stalker/ai_stalker_fire.cpp:292-295 | baseline
- After the hit callback an NPC dies only at health 0 or below; the killer is the shooter | ENG/Entity.cpp:131-134 | baseline
- `run_talk_dialog` opens at once; refused only when talk is disabled or the man is dead | ENG/actor_communication.cpp:123-135, InventoryOwner.cpp:262-275 | baseline
- The emission's second wave tries its kill once | V/surge_manager.script:1051-1066 | vanilla, gamma-main
- Psi storm: the last vortex hits at 248 s at the latest, the storm ends at 254 s | V/psi_storm_manager.script:63, 299, 335-361 | vanilla
- The game's `printf` fills in only `%s` | V/_g.script:629 | vanilla

## Full review of 2027-01-01
- A radiation hit takes no health, it only adds radiation | ENG/EntityCondition.cpp:530-545 | baseline
- Radiation and psychic fields are class `ZS_RADIO`, which `IsAnomaly` knows; the field is the sender, every 0.1 s | V/_g.script:2911-2912, ENG/RadioactiveZone.cpp:32-76 | vanilla, gamma-main, dev2
- Psy antennas hit with the player as the sender | V/sr_psy_antenna.script:98 | vanilla
- Hits between NPCs never change their relation, only the player's do | ENG/relation_registry_actions.cpp:117 | baseline
- World and music volume go back to 1 on every load | `true_first_person_death.script:50-70` | baseline, gamma-main, dev2
- Custom statics are drawn with the HUD hidden too | ENG/UIGameCustom.cpp:87 | baseline
- The emission's hits end at 210 s, the emission at 222 s, its time factor is 10 | V/surge_manager.script:33, 153, 934-937 | vanilla
- NPCs go offline past 750 m (vanilla) or 450 m (GAMMA) | `alife.ltx:11` | vanilla, gamma-main
- A dialog phrase whose followers are all unavailable stops the game | ENG/PhraseDialog.cpp:141-144 | baseline, newest
- Use and Esc close a talk unless its "break" is disabled; `stop_talk()` closes the window on its next update | ENG/ui/UITalkWnd.cpp:203-209, 370-377 | baseline
- The engine can change node and game vertex of any object on the level, offline ones too, and keeps the position; an online NPC's server position is newer than his vertices | ENG/alife_dynamic_object.cpp:93-131, alife_switch_manager.cpp:128-156 | baseline
- `AmmoTypeForEach` reads only the active ammo list; launcher mode swaps the two | ENG/Weapon.cpp:3318, WeaponMagazinedWGrenade.cpp:236 | baseline
- Every completed task counts towards the toolkit reward | V/task_manager.script:230-235 | vanilla
- `smarts[].squads` lists squads by their assigned target | V/sim_board.script:242-258 | vanilla
- The explosion deafening keeps the world volume, sets x 0.1, raises it every frame in the second half and writes the kept one back at the end; it lasts as long as the hit sound | ENG/ActorEffector.cpp:309-367, Actor.cpp:616-628, 1277-1288 | baseline
- A gun's two ammo lists are swapped in launcher mode; `AmmoTypeForEach` reads the current one, `AmmoTypeForEach2` the other | ENG/WeaponMagazinedWGrenade.cpp:277 | baseline
- The player's community is "actor_<faction>", also in a disguise; NPCs may have "army_npc", "greh_npc" | V/gameplay_disguise.script:176, 186; script_sound.ltx `avail_communities` | vanilla
- The engine numbers the sounds of one name by the files that exist, not by their numbers | `corpse-dragging/cdr_lines:place_of` | game
- `show_indicators(false)` makes `main_hud_shown()` false, NPC Subtitles then draws nothing | V/_g.script:292-313, npcsub.script `texts_allowed` | vanilla
- `IsAmmo` is false for launcher grenades (classes S_VOG25, S_OG7B, S_M209) | _g.script:3125, weapon_ammo.ltx `[ammo_vog-25]` | vanilla, gamma-main; seen in run 20270101-171641
