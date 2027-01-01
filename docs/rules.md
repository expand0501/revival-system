# Revival System: rules that must always hold

One line each: the rule | who keeps it | source. Numbers = findings of `reviews/2026-12-29-full-review-2.0.1.md`, fixed; tests in `tests/unit/review_201_full_test.lua`.

- A death caused by an emission or psi storm is never rescued | `detect_cause` | design; finding (4, 5)
- Other causes while an emission or storm runs are rescued as usual | `detect_cause`, `actor_on_before_hit` | design; finding (6)
- Only a hit that can hurt is a cause | `actor_on_before_hit` | finding (6)
- Nothing set up for a cancelled death (by the game or another mod) is still active after the wake-up | core `start_sequence`, HUD `show_extras` | finding (1, 18)
- Input is off from the fall to the end of the wake-up | core `tick`, ended only by `ui_back` | finding (1)
- The cause that put the player down no longer drains his health when he wakes | `apply_wake_conditions` | finding (7)
- A rescue is lost only when no rescuer or carrier lives any more; an offline one is alive | `rescuers_lost`, `road_savior`, road `carriers` | 2.0.0; `carriers` (2)
- A rescuer the calculation has just killed never counts as alive (the kill is queued) | `F.lost` in `pick_savior`, `free_obj`, `rescuers_alive` | `rescuers_alive` (13)
- The rescue goes on only while the savior next to the player is neither wounded nor fighting | `update_help`, `kneel_over` | finding (10)
- The mod never kills an NPC the game made invulnerable | `can_fight_in`, `resolve`, road `fight` | `resolve` (9)
- The savior tells and charges only what the rescuers killed | `make_bill` | finding (11)
- No item the game treats as a quest item leaves the player | items `collect` | design; finding (8)
- Items move only into a box that is online; whatever doesn't fit stays on the player | items `step` | design
- A player who returns to the spot of a stolen backpack learns that it is gone | theft `drop`, `check_gone` | finding (17)
- Every text written into a file the engine reads comes back unchanged | places `clean_text`, `list_text` | finding (3)
- A place id means the same place for every player | places `add` | finding (15)
- A hand-edited list that still has its footer is never replaced by the backup | places `complete_user_list` | finding (16)
- An anomaly we switched off leaves our list only once the engine reports it on | zones `restore` | finding (14)
- A script error after a successful rescue ends awake, before that in the real death | core `tick_failed` | 2.0.1

## Findings of `reviews/2027-01-01-full-review.md`, fixed after 2.0.1; tests in `tests/unit/full_review_0101_test.lua`
- Only a hit that can take health itself is a cause of death (never radiation) | core `actor_on_before_hit` | finding (1)
- Every dialog phrase with followers has an available one in every state | `dialogs_revival_system.xml` | finding (2)
- A record of a hidden box is never dropped while the box stays hidden | stash `valid`, `prune` | finding (3)
- While the savior is held for the player, danger other than a grenade doesn't take him away | help `set_target` | finding (4)
- While the engine's explosion deafening runs, the world volume is the engine's | fx `set_world_volume` | finding (5)
- Only one heartbeat plays at a time | core `road_begin` | finding (6)
- Every game hour counts once, whatever loads or level changes lie between | theft and beacon `save_state` | finding (7)
- Both ammo lists of a gun with a launcher stay with the player | items `gun_ammo`, `collect` (no `IsAmmo`) | finding (8)
- A rescuer who is only offline is not forgotten and doesn't lose the rescue before the time on the ground is up | `nobody_left`, `keep_savior`, `settle` | finding (9)
- No goodwill loss of the mod makes anyone hostile | dialog `lose_goodwill` | finding (10), decision 1
- A psy death in a psychic field is psy damage; its MCM switch `cause_psy_field` alone decides if it is rescued | `detect_cause`, `try_revive` | Expand 2027-01-01
- A wounded enemy is out of the fight: nobody waits for him, rescuers leave him alone, the calculation skips him | fight `status`, `in_contact`, `ignore_wounded` | Expand 2027-01-01

Findings 1 and 2 of `reviews/2027-01-01-review-2.0.1-changes.md` (lost ambush; the boost never makes a rescuer unkillable): fixed in the
code after 2.0.1, not released yet; tests in `tests/unit/review_202_test.lua`.

## Own faction and refusal (2.1.0), tests in `tests/unit/refusal_test.lua`
- The player's own faction is the one he wears; its neutrals never have a lower chance than strangers | rescue `rescue_opts`, fight `faction` | Expand 2027-01-01
- Own faction or not, nobody but a companion joins against somebody who isn't his enemy | `pick_sides` | Expand 2027-01-01
- Every friend or neutral in reach who doesn't help is in `refused`; one of them speaks, once per knockdown, only while nobody helps | `pick_sides`, `wait_scan`, `seq.refused` | Expand 2027-01-01
- A death because nobody came names the one who refused (`death_refused`); finished off, given up or nobody spoke: the old texts | `seq.refused`, hud `reason` | Expand 2027-01-01
- A recording is played only if its length is the one its text was written for; else the text alone | refuse `installed`, `play` | design
- The line's window is gone before the blackout and at level change | hud `hide_line` | design

## States of a knockdown (`seq.stage`, core)
| Stage | Starts | Ends |
|---|---|---|
| knock | `start_sequence` (death cancelled) | blackout, quick revival, or finisher and real death |
| black | `start_blackout` (items move into the stash) | items done and place chosen |
| road | `road_begin` (carry map, ambushes) | arrival, or lost: real death |
| carried | arrival on this level, or `resume_carry` from `pending` after a level change | `start_wake` |
| wake | `start_wake` (health, limbs, effects back) | `finish`: `cleanup`, then the talk |

Every way out goes through `cleanup` / `stop_parts`; `seq` is nil afterwards.
