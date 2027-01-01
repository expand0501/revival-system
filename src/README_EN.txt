Revival System 2.1.0-test2 by Expand
==============================

When you would die, nearby companions, friendly stalkers, your own faction and sometimes other neutral stalkers can rescue you.

What it does:
- A death from a cause enabled in MCM, with at least one possible rescuer nearby, is cancelled.
  With "Always go down" (MCM, on by default) you go down even with nobody near and wait for rescuers to come
  ("Time on the ground", MCM, 30 s); if nobody comes in time, you die for real.
- You collapse to the ground (how fast depends on the cause of death), your eyes close as your head hits it, then you lie there slowly blinking
  every 6-10 s: the screen turns pale ("Pale screen while down", MCM), the screen goes dark with each blink ("Knockdown darkness", MCM) and the world sound fades out and back in, you hear your heartbeat. You can't be hurt, and enemies forget you.
  From the fall to the end of the time on the ground every blink leaves the screen a bit darker and paler and the
  world sound a bit quieter, and the heartbeat slows down smoothly.
- Your rescuers fight the enemies around you: a real fight up to the time on the ground, then the rest is
  calculated, or calculated right away (MCM). Rescuers get a secret boost ("Rescuers boost", MCM).
  While the rest of a real fight is calculated you black out ("Black screen while calculated", MCM), then come to
  again and see what follows. If your savior runs into an enemy or another rescuer on his way to you, the fight
  starts again once and may go on for "Fight on the savior's way" (MCM, 20 s) before the rest is calculated.
- With "Only if seen or heard" (MCM) a stalker helps only if he noticed you (saw or heard you, or came within
  "Notice radius", 15 m); rescuers are then looked for up to 150 m. If G.A.M.M.A.'s disguise system exposes you while you lie there,
  rescuers who are hostile to your real faction stop helping and become enemies; if nobody is left to protect
  you, the nearest of them with a gun walks up and finishes you off like the game's wounded-stalker
  execution (aim, a line, one shot). The same happens when the enemies kill all your rescuers ("Enemies finish
  you off", MCM); if the nearest of them is a mutant, it comes and attacks you ("Mutants attack you", MCM).
  With nobody to help, the nearest enemy that isn't fighting anyone comes to finish you off the same way as soon as
  your screen clears. Help that notices you before his shot calls him off and fights for you.
- When the fight is over, your rescuer runs to you, kneels close in front of you and says the game's "heal wounded" line
  (combat always comes first; if he gets stuck or takes too long, the rescue goes on without him).
  Once he reached you, only an enemy, a grenade or a wound takes him away from you.
- Medicine for your cause of death (yours first; a companion's own; other rescuers have some half of the time;
  list: gamedata\configs\misc\revival_system_meds.ltx) allows a quick revival on the spot (MCM, per cause): a roll
  against a chance that falls from the survival chance of the cause to "Lowest quick revival chance" over the
  time on the ground, measured when the rescuer reaches you. On
  success you get up where you fell, nothing is left behind, the medicine is used up, and the next quick revival
  waits for a cooldown (game hours; being carried to a base or sleeping resets it).
- Otherwise you black out. If all rescuers died or lie wounded, you die for real: the screen goes fully black and the sound fades
  out. Otherwise your survival chance (MCM, per cause) is rolled once it is known where you are carried: medicine
  adds "Medicine bonus" (used up), and the longer the carry, the lower the chance (half-life and lowest share, MCM).
  A failed roll is a real death under the black screen. Surviving, you wake up with 20% health, Body Health
  System limbs hurt by the knockdown at half, the others as they were (MCM "After waking"), radiation 0 and psy health 100%.
- After a rescue, the things you don't keep go into a backpack where you went down, marked on the map.
  Always kept: items in slots and quest items. Kept by default (MCM "Items" switches): the game's stash keep list
  (PDA, flashlight, bolts ...), meds, food and drinks, ammo for your guns, belt artefacts, carried magazines
  (Mags Redux / Mags Reloaded).
- Balance: MCM "Balance preset" (tab Main), Easy / Normal / Hard, sets every chance, time, price and distance of the mod. The
  numbers in this readme are Normal. "Custom balance" shows the sliders on the other tabs, and they decide instead.
- Then your rescuers carry you to the nearest sleep place (with medicine for the cause: a base or a secret sleep
  spot; without it: a base only) where nobody hostile
  to you or to them lives right now (checked at the time: the squads living within 60 m; no mutants either). The way
  to another level is measured through the level transitions; a base less than 30 % (MCM "Base preference") farther than the nearest secret
  spot is preferred. Game time passes for the way (MCM "Carry to a base",
  "Carry speed"). The savior's squad comes along. No usable place, or the option off: you wake up where you fell.
  When you open your eyes your rescuer stands 1.8 m (MCM "Waiting distance after waking") in front of you and looks at you.
  Sleep places: the game's 24 sleep spots (gamedata\configs\misc\revival_system_bases.ltx), lists shared by other
  players (installed as small mods) and your own list (<appdata>\revival_system\places.ltx, wins over the others).
  Add places, set exact wake-up points and share your list in MCM, tab "Sleep places" (below).
- Then he talks to you: what happened, whom they killed, where they carried you, and what he wants for it. Companions and
  quick revivals are free: you only thank him (after a quick revival he stays where he knelt, in front of you, and tells you
  what happened). Pay, owe it or refuse. Friends ask 3 000 RU, neutrals 6 000 RU, plus 500 to 3 000 RU per enemy
  killed and 1 000 RU per 10 minutes of carrying; good relations with his faction make it up to 25 % cheaper, bad ones
  up to 25 % dearer; at most 30 000 RU (MCM "Payment": ask for payment or not; the sums follow the balance preset).
  A debt costs more, by your goodwill with his faction: nothing extra at the highest goodwill, up to 50 % more at the lowest
  goodwill at which he is still not hostile to you; he says how much when he names the price.
  Refusing costs 200 goodwill with his faction, but never makes it your enemy. A debt is a PDA task with a marker on him: pay him within 3 days
  (talk to him) or lose 400 goodwill; cancelling the task counts as not paying. If he dies or becomes your enemy, nothing is owed.
  Saving is blocked until the talk is over.
- Before you remove the mod: pay your open debts or let them run out, so that no debt task is left in the save. If your backpack was stolen, get it back first: it is lost with the mod.
- Never rescued: deaths caused by an emission or a psi storm, deaths while you sleep, deaths in a fight in the Bar arena, your last Ironman life (when MCM "Revival costs a life" is on),
  or when another mod has already saved you (for example the Seraphim artefact of Perk-Based Artefacts).
- Anomalies within 30 m of the spot where you fall stop bursting and sparking while you are down; their idle glow stays (MCM "Quiet anomalies while down": experimental, off by default; turn it on only if you allowed the rescue from anomalies).
  If one ever stays off, MCM Screen "Switch anomalies back on" switches the mod's ones on again (other mods' anomalies are not touched).
- Saving is blocked and the HUD is hidden while you are down (also on the black screen of a real death).
  In the game's debug mode the debug menu key works while you are down.
- Give up: while you lie on the ground, hold G for 2 s to die at once; the death screen says "You gave up."
  A line at the bottom of the screen shows the key. Key, hold time and the hint are in MCM (Main tab).
- The carry is shown on a map of the Zone with the way your rescuers take ("Show the way on a map", MCM). Hostile squads and mutants that
  really are near the way can notice them ("Ambushes", MCM): they slip past, or a calculated fight follows. The dead are really dead; if all
  rescuers die, so do you. While the map is shown you can't be hurt.
- The backpack left after a rescue (MCM tab "Stash"):
  Decay: while it lies there, items with a condition lose it: 2 % per game day after 12 game hours, never below 15 %;
  faster on wet levels and near anomalies, slower underground or under a roof (checked once when the backpack is
  left). Each emission or psi storm costs 3 % more (devices 10 % more charge). The loss is applied when you open it.
  Theft: stalkers of that level may steal it while you are away (10 % per game day). Without a beacon in it the
  backpack is simply gone, and you learn it when you come back to the spot. A friendly or neutral thief offers it back
  when you meet him: pay his price (half its value by default), bargain once, or threaten him once (chances from your
  rank and your goodwill with his faction; a failed threat can make him hostile). Kill him and the backpack lies at
  his body. A rescuer you refused to pay, or whose debt ran out, may take it himself and asks what you owed plus 25 %.
- Stash beacon: a new device, sold by technicians and general traders or crafted (basic tools: a walkie-talkie, a
  dead battery, 2 transistors, 2 copper parts). Carried, it slowly runs down (a full charge lasts 7 game days;
  messages at 50 % and 20 %); recharge it with a battery like other devices. In the rescue backpack it waits; if the
  backpack is stolen it starts sending and the thief is marked on your map (a full charge sends for 48 game hours).

Sleep places (MCM > Revival System > "Sleep places"; load a save first). It has its own row of tabs:
- "Add and share":
  - New sleep place: stand where a rescued player should wake up, look the way they should face, type a name,
    choose the owner and press "Add sleep place here".
    Owner "Auto: whoever lives there" = checked at the time of the rescue: the factions of the squads living
    within 60 m own the place; nobody living there = a safe spot. Or a fixed faction, or "Nobody" (a safe spot).
    Revival System never uses a place where someone hostile to you or to your rescuer lives, or mutants.
  - Share your list: "Export my list" writes your list as a small mod to <appdata>\revival_system\export\<name>.
    Zip that folder and share it; other players install it with Mod Organizer like any mod (they only need
    Revival System). A player's own list always wins over installed lists.
  - "Reload lists from files": reads your list file again (after editing or replacing it by hand).
- One tab per map that has sleep places (the game's 24 sleep spots, installed lists and your own places; maps
  that are not in your game are hidden). New maps from map mods get a tab as soon as a place is added there.
  - "Tab name" + "Rename tab": your own name for the tab (clear it to get the game's name back).
  - For each place: name, map, owner and wake-up point, and the buttons
    "Go there" (closes the menu and teleports you, changing map if needed),
    "Set wake-up point here" (your position and view direction; you must be on the place's map),
    "Don't use this place" / "Use this place again" (built-in places) or "Delete this place" (yours, no question),
    "Back to default" (forget your changes to a built-in place).
Everything is saved at once to <appdata>\revival_system\places.ltx, the same for all your playthroughs.
With Mod Organizer the file can end up in MO2's "overwrite" folder.
This tab replaces the old addon "Revival System - Sleep Place Editor": remove that addon (your list file stays).

Settings: MCM > Revival System. Debug: turn on "Debug log" and bind "Revival System: test knockdown"
to knock yourself down without dying. The debug lines go to their own file, appdata\logs\revival_system.log
in the game folder (written at once, readable while the game runs; errors also go to the game's xray log).

Requirements: Anomaly 1.5.3 + modded exes (G.A.M.M.A. works too). MCM optional (defaults are used without it).
Install with Mod Organizer 2, anywhere in the load order. Can be added to a running game.
The installer offers two options. The first is "Full limb fix for Body Health System" (every hit on an arm, leg, torso or head hurts
that body part in the whole game; BHS sometimes moves such hits elsewhere at random). Without it only the hit that
knocks you down is fixed (MCM "Hurt limb = the bone hit"). Not needed with the DOGMA limb fix.

The second option, "HD icon for HD Inventory Icons Framework", gives the stash beacon a sharper icon. Only with that
framework installed; without it the beacon would take 2x2 inventory slots.

For modders: the script callback "revival_system_on_revived" is sent once each time a revival ends with the player up
again (not for a give-up, a death or a test knockdown). Register it with
RegisterScriptCallback("revival_system_on_revived", f) when aaa_revival_system exists. f gets a table: kind ("base" =
carried to a base, "safe" = carried to another safe place, "spot" = woke where he fell), cause, savior (id), savior_name,
level and place (after a carry), count (revivals in this save). aaa_revival_system.revivals() returns the saved totals
{ total, base, safe, spot }.
HUD mods: "revival_system_on_down" is sent once when the HUD is hidden for a knockdown, "revival_system_on_up" when it
is back (also after loading a save made while down). No arguments; register them the same way. on_up follows every
on_down except when the player really dies. aaa_revival_system.is_active() tells whether a knockdown is running.

Credits:
- Camera animations: made with the method and the wake-up curve of Sleep Animation by Fenix (denis_62587),
  who also made the wake-up eyelid curve.
- Map of the carry: adapted from The Long Road Ahead by Damage_Zedd (with permission; MIT License,
  LICENSE_The_Long_Road_Ahead.txt): idea, pawn and bootprint art, level bounds, ambush and sneaking rules.

Uninstalling: on the level where you were last knocked down press MCM Screen "Switch anomalies back on" and save (only needed if an anomaly stayed off).

Uninstalling with open debts: MCM "Payment" - tick "Cancel all debts", Apply, wait for the messages in game, save, then remove the mod.

Uninstalling with a stolen backpack: get it back first, it is lost with the mod.

History:
2.1.0 - Your own faction helps you more often. Loners, military, Duty, Clear Sky, ecologists, Monolith, Sin and ISG who aren't hostile to you always help their own; mercenaries 95 / 85 / 75 %, Freedom 95 / 90 / 85 %, bandits 80 / 55 / 40 %, renegades 75 / 50 / 35 % (Easy / Normal / Hard). In a disguise, the faction you wear counts. They still stay out of a fight with somebody who isn't their enemy.
  A stalker who noticed you and doesn't help says so, in his own voice and as text at the bottom of the screen: the nearest one, once per fall, only while nobody else helps. If nobody comes, the death screen names him.
  New MCM switch "Can be rescued: psychic fields" (tab Causes, on by default): losing your mind inside a psychic field can be rescued. Chance and medicine are those of psy damage.
  Dying of radiation while you still stand in the radiation is rescued again, as set in MCM.
  A fight is over as soon as only wounded enemies are left: your savior comes at once. Rescuers leave wounded enemies alone while you are down.
  A rescuer who is only far away no longer loses you the rescue before your time on the ground is up. If all carriers fall in an ambush on the way, the next living rescuer goes on.
  Threats and unpaid debts no longer make a faction your enemy either. A level change during your savior's talk makes it a debt instead of a free rescue.
  Fixed a rare crash in the talk with a thief you threatened, and a rare case in which a stolen backpack was lost for good. Saving and loading no longer changes how often a theft is checked or how fast beacons lose charge.
  The savior no longer walks off during your wake-up. After an explosion the game's own deafening is no longer cut short, and only one heartbeat plays.
  Weapons with a grenade launcher: the launcher's grenades stay with you too.
  Balance preset Hard: a neutral stalker helps 35 % of the time (was 25 %).
2.0.1 - An emission or psi storm that is running when you are carried away now ends with the carry. Before, a short carry only brought its deadly wave closer.
  When a disguise is seen through and the last rescuer near you turns hostile, a rescuer who is only far away still counts while the fight lasts.
  The game log (xray_*.log) now shows when a rescue starts and how it ends. With "Debug" on, revival_system.log also shows for 60 s after a rescue who treats you as an enemy.
  Hits on the fingers of the right hand now count for the right arm. An emission wave that hits while you are waking up no longer leaves you at full health.
  The "pay the debt" talk and a thief's offer to sell your backpack back no longer go missing after loading a save. A thief who turns hostile after your threat now does so even if you close the talk early.
  A script error after a successful rescue no longer kills you: you wake up at once. MCM: "Reset" after picking a balance preset now also takes back the sliders on the other tabs.
  More rescues that should not end in death: other rescuers or companions take over when the carrier dies on the way. A stalker who is wounded or has to fight while helping you is replaced by another one.
  A savior who has to go around something to reach you is no longer given up on the way, and one who kneels 3 to 4 m away now counts: more quick revivals on the spot.
  A savior who is sitting gets up at once when you need him.
  Your savior's talk after the rescue: a hidden HUD no longer blocks it, and the time to open it stops while a window or a scope is open or he fights (2 minutes at most). Before, it became a debt after 15 seconds.
  Refusing to pay no longer makes his faction your enemy. A debt is void when the man you owe becomes your enemy.
  No quick revival on the spot during an emission or a psi storm: you are carried away, which ends it. No rescue in a fight in the Bar arena.
  Waking up: enemies no longer ignore you after a rescue from psy damage (plain Anomaly), severe thirst or hunger no longer knocks you down again right away, a compass or weapon sway switched off by your "death" comes back.
  A psi storm death and the deadly wave of an emission are never rescued, as described. In cover during an emission, deaths from other causes are rescued.
  Quest packages stay with you. You no longer pay for enemies killed by strangers. Characters the game protects can't die in the calculated fight. If a thief dies with your backpack, you find out at its old spot.
  Sleep places: quotes and slashes in a name no longer break a shared list, places of different players no longer hide each other, a list edited by hand is kept. "Quiet anomalies" (experimental) come back on after a carry to another level.
2.0.0 - Balance overhaul: one "Balance preset" (MCM tab Main: Easy / Normal / Hard) sets every chance, time, price and distance of the mod. Easy / Normal / Hard:
  a neutral stalker helps 75 / 50 / 25 %; time on the ground 45 / 30 / 20 s; quick revival cooldown 12 / 24 / 48 h; a carry of 120 / 60 / 30 min halves your survival chance; at most 1 / 2 / 3 ambushes per carry; health after waking 35 / 20 / 10 %;
  rescue price 50 / 100 / 150 %; 7 / 3 / 2 days to pay a debt; backpack items decay 1 / 2 / 4 % per day; backpack theft 5 / 10 / 20 % per day. What changed on Normal: see 1.10.0 below.
  Fixes: when the last rescuer near you went too far away while enemies were still there, the fight no longer counts as won. Enemies who join the fight later can now finish you off too.
1.10.0 - One "Balance preset" (Easy / Normal / Hard, MCM tab Main) sets all balance values; it replaces the search and payment presets. The sliders are hidden until you turn on "Custom balance".
  Sliders you changed earlier don't count until then, and "Mild" / "Harsh" payment starts on Normal.
  Normal changed: a long carry is more dangerous (survival halves every 60 min, was 120), devices and stash beacons in the backpack lose less charge per emission (10 % extra, was 25 %), with "Only if seen or heard" off friendly and neutral rescuers come from up to 80 m (was 60 m).
  Companions always come from up to 150 m. An enemy from farther away joins the fight once he hits one of your rescuers. Fall speeds and the item, place and ground factors of the decay are fixed now.
1.9.7 - MCM "Quiet anomalies while down" is now off by default and marked experimental: enable it only together with the rescue from anomalies (Causes). Saved settings are kept.
1.9.6 - D.O.G.M.A's compass is hidden while you are down and comes back after the wake-up.
1.9.5 - Small fixes: a payment dialog whose player is dead now ends cleanly. No other change in play.
1.9.4 - New MCM option "Fight on the savior's way" (tab Rescue, 20 s): a fight that starts again on the savior's way to
you really plays out for that long (it was calculated at once). A thief's asking price and beacon now count what was in
the backpack when you last closed it (an emptied backpack no longer costs its full value); a backpack a thief dropped
elsewhere decays by its new place; a debt that grew keeps every backpack for the savior's grudge; a lost stolen backpack
no longer leaves its map mark on the thief. Small speed-ups: Body Health System HUD lookups only with that mod
installed; the way on foot search has an upper limit.
1.9.3 - A rare script error while you are down no longer leaves you stuck on the ground: the rescue ends as a failed one.
1.9.2 - Fixes from a second code review: when only rescuers out of sight (offline) are left against the enemies, the fight is lost
once the time runs out (it counted as a rescue); a backpack whose packing was cut short keeps its value when a thief sells it back.
1.9.1 - Fixes from a code review: a rescuer who only went out of sight (offline) no longer counts as dead in the fight; the backpack
is no longer deleted with items in it when it vanishes during packing; anomalies that were out of reach when you woke up are
switched back on later; the carry time and the map's way end where you wake up; a rare error at the knockdown gives the controls back.
1.9.0 - New MCM option "Quiet anomalies while down" (tab Screen, on by default): anomalies within 30 m no longer burst and spark
while you lie in or next to them; their idle glow stays, idle sound and light go off. They work again when you wake up, are carried away or die. MCM button "Switch anomalies back on" for anomalies that stayed off.
1.8.0 - New MCM option "Black screen on death" (tab Screen, on by default). Off: you keep seeing and hearing the world when you die.
A death after you have already blacked out stays black.
1.7.9 - Fixed a crash when paying the rescuer or paying back a debt ("No such operator [__eq]", dialogs.script).
1.7.8 - An enemy who comes to finish you off sets off at once instead of walking away calmly for a few seconds
(he still waits for your eyes to open before he shoots), and he aims his gun at you, not over your head.
1.7.7 - No rescue for a death while you sleep (the sleep animation and the knockdown fought over camera, sound
and saving, for example with SleepAnimationImSleep).
1.7.6 - Fixes from a code review: a stash box that never appears is removed (no empty stash for thieves or
buy-backs), news come back after loading a save right after waking, a stolen stash dropped on another level keeps
the right level.
1.7.5 - No gameplay change: source comments point to the new place of the design notes.
1.7.4 - Severe thirst takes priority over hunger and rescue drinks lower thirst. Recovered stashes track the beacon
that transmitted and check for charged spares. The Sleep Place Editor backs up the previous list as places.ltx.bak.
The Fall speed hint explains the normal-speed fallback.

1.7.3 - Energy Drink, UCC Cold Brew Coffee and Tea "The Beak" now help with thirst knockdowns alongside Beard's Tea and water.
1.7.2 - Fixed extra protection after Seraphim, carries without a living rescuer, and successful rolls at 0% survival. Buy-back stays tied to the quoted backpack and charges only after it is returned.
1.7.1 - The status icons, the Minimalist HUD radiation bar and the Identification UI are hidden again while you are down (as before 1.5.0). The death reason on the black screen appears a little later and fades in.
1.7.0 - "Destroyed head = death" works again (since 1.3.0 a destroyed head was rescued like any death). Code cleanup: one set of default settings, one calculated fight for the rescue and the road, shared price code. Ironman: with MCM "Revival costs a life" off you are rescued on your last life too (the revival is free); with it on there is no rescue on the last life, as before. The survival bar on the map now falls in a straight line (same odds). The old separate "Sleep Place Editor" addon is no longer recognised: remove it if you still have it.
1.6.0 - Ironman: the mod no longer rewrites your save files. It takes over the game's own death count, so a death is counted only when it really happens or when a revival costs a life (MCM).
1.5.0 - HUD mods are no longer hidden by name while you are down (status icons, Minimalist HUD radiation bar, Identification UI may now stay on screen); Revival System hides the game's HUD, the Body Health System HUD and the news, and tells other mods through two new script callbacks so they can hide their own HUD.
1.4.0 - code only, no gameplay change: the main script is split into six smaller files (effects, HUD, Body Health System limbs, saves, finishing, rescue). Update over the old version as usual.
1.3.1 - fix: with the Seraphim artefact (Perk-Based Artefacts) on the belt, the artefact revives you again instead of Revival System.
1.3.0 - works better with other mods that save you from death: Revival System now decides after them (for example the Seraphim artefact); the timed autosave is held back without replacing the game's autosave script. New file zzz_revival_system.script: install both script files.
1.2.0 - the Sleep Place Editor addon is now part of the mod: MCM tab "Sleep places", with one tab per map; remove the old addon.
1.1.0 - the backpack left after a rescue decays, can be stolen and bought back from the thief; new stash beacon device (marks the thief on the map); the world sound no longer stays muffled after being knocked down by an explosion; event "revival_system_on_revived" for other mods.
1.0.3 - the 1.0.2 crash fix now also covers the case where the talk window is already closed but the rescuer is still talking.
1.0.2 - crash fix: loading a save or quitting while the rescuer's talk after the wake-up is open.
1.0.1 - "Give up" key while you are down (MCM, default: hold G for 2 s) with an on-screen hint; crash fix at the end of the wake-up animation (seen on the ZoneBench engine).
1.0.0 - first public release; nothing changed in the game.
0.9.16 - Anomaly 1.5.3 with the modded exes is enough (G.A.M.M.A. not required); Survival Kit, Coagulant and Morphine count as medicine.
0.9.15 - your view turns to the rescuer's face while he talks to you (MCM "Look at the rescuer"; skipped when Dynamic Dialog UI is installed).
0.9.14 - your rescuer always talks to you after you wake up; with payment off (MCM "Ask for payment") he only tells you what happened and you thank him.
0.9.13 - Dark Valley wagon off by default (the rescuer could not stand in your view there; turn it on in the Sleep Place Editor).
0.9.12 - the payment presets also set the debt surcharge: Mild 25 %, Normal 50 %, Harsh 100 %.
0.9.11 - after a quick revival your rescuer stays in front of you and tells you what happened; you thank him, he asks for nothing; a debt costs up to 50 % more the lower your goodwill with his faction (MCM "Debt surcharge"), and he says so.
0.9.10 - waiting for the rescuer lowers the survival chance (MCM "Waiting penalty", up to 30 %); the red bar starts at your real chance; you face your rescuer when you wake up; Dark Valley wagon point moved; Radar shelter off by default; the hit that knocks you down hurts the body part really hit (MCM); optional installer part "Full limb fix".
0.9.9 - carry map: longest map time 120 s by default (was 60).
0.9.8 - carry map shown 60 s per game hour by default (was 30); the red bar is called "Condition".
0.9.7 - carry map: the red bar always falls and you die exactly when it is empty; icons and names for both bars; 1 s fade to black.
0.9.6 - carry map: the survival roll is made on the way (condition bar), each fight costs game time and lowers your chance.
0.9.5 - carry map: the camera follows the pawn.
0.9.4 - carry map: no black strip at the left and right edge of the Zone.
0.9.3 - carry map shown 30 s per game hour by default (was 20).
0.9.2 - carry: the roads of The Long Road Ahead were moved onto the ground of each map; the way on foot now counts for the choice of the base, the game time, the survival chance and the price.
0.9.1 - carry map: roads of The Long Road Ahead, sounds, time shown depends on distance and carry speed, out of a lab it starts at the exit.
0.9.0 - the carry is shown on a map of the Zone; hostile squads near the way can ambush your rescuers (calculated fight; all of them dead = you die). MCM Rescue: "The way to the base". The Long Road Ahead itself is not needed.
0.8.5 - rescuer's story: no names of the stalkers who put you down; new line with the mutant's name.
0.8.4 - fixed: health lost while down (bleeding, thirst) could knock you down again right after waking up.
0.8.3 - carrying out of a lab: only the way from its exit counts (+50 m); MCM "Cancel all debts"; the hurt limb is recorded exactly.
0.8.2 - MCM: health of other limbs; limbs lose temporary health after a rescue; limb health is rounded up.
0.8.1 - MCM: health after waking, health of hurt limbs (limbs the knockdown did not hurt keep their health); new tab "Screen" (its 8 settings go back to their defaults once).
0.8.0 - new MCM sliders: base preference, kneeling distance, waiting distance after waking; corrected hints.
0.7.3 - a base less than 30 % farther than a secret spot is preferred (was 15 %).
0.7.2 - you are carried to the really nearest sleep place (the way to other levels goes through the level transitions); a base less than 15 % farther than a secret spot is preferred.
0.7.1 - your rescuer says what really knocked you down (who shot you, which mutant, which kind of anomaly), stands 1.8 m away when you wake up and kneels 0.05 m closer to you.
0.7.0 - your rescuer talks to you after you wake up and asks for money: pay, owe it (PDA task) or refuse (MCM "Payment").
0.6.60 - when you wake up your rescuer stands about 2 m in front of you, in view, instead of anywhere within 4 m.
0.6.59 - a rescuer who is still coming closer is no longer given up when his time runs out (up to 30 s more); he kneels exactly 1.2 m from your eyes; with AlifeTactics installed, a rescuer no longer switches his weapon back and forth instead of running to you.
0.6.58 - if every rescuer left lies wounded after the fight, the rescue fails (own death reason); a rescuer who reached you stays with you until the blackout instead of reacting to danger nearby and kneels closer to you, in view; every death now has the mod's black death screen, whatever the settings, and with rescues off it names the real cause.
0.6.56 - the phantoms you see at low psy health no longer count as enemies: they don't fight your rescuers, can't finish you off and are never the cause of death.
0.6.55 - dying of hunger is recognised as hunger (its own MCM settings and death reason); it counted as "other" before.
0.6.54 - a rescuer who is still in an animation (looting, reacting to danger) when he should run to you ends it first.
0.6.53 - the debug log names the animation that holds a rescuer who stands still; the attempt of 0.6.52 is gone.
0.6.52 - an attempt to make a rescuer who stands still after a fight run again (it did not help); the workarounds of 0.6.50 and 0.6.51 are gone.
0.6.51 - a rescuer who stands still instead of running keeps his weapon drawn for the rest of his run.
0.6.50 - a rescuer who gets no closer for 2 s is sent to you again.
0.6.49 - a rescuer who survives the calculated fight keeps at least 35 % health, so he can come to you.
0.6.48 - line endings of one script (0.6.47 had Unix ones), no other change.
0.6.47 - your rescuer ignores danger (except grenades) while he runs to you after the fight; a rescuer killed in the
         calculated fight is no longer chosen to come.
0.6.46 - a rescuer no longer stays with a wounded rival instead of coming to you; if your rescuer meets an enemy on the
         way, that fight is settled first and the winner comes; mutants that attack while running past you (boars,
         dogs, cats, snorks, bloodsuckers) can finish you off now.
0.6.45 - rescuers hostile to each other fight it out (the calculation settles it too), the winner rescues you;
         a rescuer who is wounded or can't get to you is replaced by another one.
0.6.44 - your rescuer finishes his line before the rescue goes on (8 seconds at most).
0.6.43 - the enemy who finishes you off says his line to the end before he shoots.
0.6.42 - if every rescuer dies on the way to you after the fight, you are no longer carried to a base.
0.6.41 - the message after a rescue names your rescuer, who is next to you when you get up.
0.6.40 - test version: with "Debug" on, the log also shows who shoots while you are down and at what.
0.6.39 - bullets no longer show over the other black screens of a rescue either; the one while the fight is calculated gets fully black faster.
0.6.38 - bullets are no longer seen flying over the black death screen.
0.6.36 - when a mutant finishes you off, its attack is heard as the screen goes black.
0.6.35 - when an enemy finishes you off, the screen goes black together with the sound of the shot.
0.6.33 - the debug log lists every companion at the fall and any of them who dies.
0.6.32 - rescuers are no longer killed by a calculated fight against enemies they never met; debug log of rescuer deaths.
0.6.31 - the red reason on the death screen (and the message after waking) shows properly again after loading a save of the same map; before, the game's bottom message line was used. The retry of 0.6.29 is removed.
0.6.29 - if the red "why you died" line on the death screen is not available, the mod retries once after 0.5 s and writes what was missing to its log, instead of silently using the game's bottom message line.
0.6.28 - an enemy sent to finish you off, or a rescuer right after a fight, no longer stands around for 20-25 s first (the game's after-combat wait): he comes at once.
0.6.27 - blinks while down are twice as slow and come twice as rarely (every 6-10 s).
0.6.26 - slow blinks every 3-5 s while you lie on the ground: each one leaves the screen a bit darker and paler and the world sound a bit quieter; the heartbeat slows down smoothly and no longer gets quieter when the eyes close; finished off by an enemy, the screen goes black in 0.2 s and the reason appears 0.2 s later.
0.6.25 - the options that hide GAME OVER and Press Space now really hide them (restart the game after installing).
0.6.24 - an enemy coming to finish you off no longer stops and holsters his gun in front of you; if his gun won't fire, you still hear the shot; the shot is heard before the screen goes silent; knockdown darkness default 50 % (was 80 %), the slider now also sets the slow darkening at the end.
0.6.23 - a destroyed head from a bullet says "You got shot in the head."; other head wounds keep "You took a fatal wound to the head."
0.6.22 - hunger and thirst deaths have their own lines ("You starved to death." / "You died of thirst.").
0.6.21 - a death from anomalies, fire or electricity with the cause switched off says "You died of burns."
0.6.20 - a death from a cause switched off in MCM names the cause ("You died in an anomaly." ...); new head wound text.
0.6.19 - new death reason texts; a psi storm death has its own line.
0.6.18 - the death screen shows only why you died: "GAME OVER" (MCM "Hide 'GAME OVER'") and "Press Space to continue" are gone; deaths the mod did not try to rescue say "You died."
0.6.17 - test: console "run_string aaa_revival_system.test_head()" (debug mode) destroys your head through Body Health System.
0.6.16 - enemies stop shooting about 0.5 s after you go down; MCM "Destroyed head = death" (Body Health System head at 0: no rescue, instant black and silence); MCM "Hide 'Press Space to continue'" on the death screen.
0.6.15 - the enemy who finishes you off aims at your eyes (the camera), not at a point above your feet.
0.6.14 - enemies stop shooting at you the moment you go down.
0.6.13 - with nobody to help, a free enemy comes to finish you at once; help that notices you before the shot calls him off ("Finish delay" option removed).
0.6.12 - with nobody to help, enemies nearby finish you off after a short delay (MCM "Finish delay with nobody to help").
0.6.11 - rescuers kneel also with xAGNA; a real death tells why there was no rescue (MCM "Show why you died"); PDA sounds silent while the news is hidden; no red hit marks while down; "Max" search preset (150 m); no more empty backpack.
0.6.10 - the message after waking wraps onto more lines instead of running off the screen; after being carried to another map the wake-up waits until the health HUD has finished building under the black screen.
0.6.9 - debug lines go to their own file, appdata\logs\revival_system.log.
0.6.8 - MCM "No hits time" for "Settle a fight with no hits"; the run-out effects build up from the fall on.
0.6.7 - one "Time on the ground" (30 s) for every knockdown replaces the wait times, the real fight time limit and the minimum time on the ground; the screen, sound and heartbeat show it running out.
0.6.6 - the quick revival chance falls over this knockdown's own time limit (fight limit or rolled wait time) to "Lowest quick revival chance".
0.6.5 - quick revival possible the whole time you are down (chance halves every 60 s); Expand's fall speeds as defaults (anomaly deaths off); "Notice radius" slider; you see the rescuer or finisher come (they start after the first dark moment); the rescuer kneels reliably; smoother fade into the blackout; a thump when you hit the ground; news that came while you were down no longer pops up after waking.
0.6.4 - black screen while the rest of a real fight is calculated, then you come to and see your rescuer come or the winners finish you; the rescuer kneels and says his "heal wounded" line before the blackout.
0.6.3 - enemies who killed all your rescuers finish you off; mutants come and attack you (both MCM); wake-up points for the last six built-in sleep places.
0.6.2 - exposed with nobody left to protect you: an enemy walks up and finishes you off with the game's kill-wounded behavior.
0.6.1 - exposed by the disguise system with nobody left to protect you: real death; "Only if seen or heard" on by default.
0.6.0 - the rescuer runs to you; medicine per cause of death; quick revival on the spot with a cooldown; survival chance per cause, lower the longer the carry; "Only if seen or heard"; G.A.M.M.A. disguise exposure respected; MCM in tabs (Main / Causes / Rescue / Items) with a search preset; minimum time on the ground, fights without hits settled by calculation, black screen time, news hidden after waking. Fixes: the message after waking showed "%d" and vanished after 3 s; Body Health System bars on the black screen; places skipped because of squads that had already left; the lying camera clipped into slopes.
0.5.5 - new wake-up point for the Bar (Rostok) sleep place.
0.5.4 - the Pripyat room 27 sleep place is off by default.
0.5.3 - Expand's wake-up points for 17 built-in sleep places; the Radar sleep place has a name.
0.5.2 - fix: a possible crash during the carry (comparing two positions), seen first in the editor.
0.5.1 - your sleep place list can no longer be left empty by an error while it is saved.
0.5.0 - sleep places from shared lists and your own list (Sleep Place Editor addon), owners checked by who lives there now; the debug keys of the previous version are gone.
0.4.3 - exact wake-up points per sleep place, set in game with two debug keys (MCM > Debug).
0.4.2 - fix: carried to an unreachable spot; a base now puts you at its camp, on a checked spot. MCM "Message time" for the message after waking.
0.4.1 - the carry looks for a place on your own level first, secret sleep spots included.
0.4.0 - carried to the nearest usable base or safe spot after a rescue (MCM "Carry to a base").
0.3.1 - "Fall speed" MCM section: how fast you collapse, one slider per cause of death.
0.3.0 - items you don't keep go into a backpack stash where you went down (MCM "Items").
0.2.8 - "Knockdown darkness" MCM slider for the dark pulses while down (default 80 %, a bit lighter than before).
0.2.7 - Identification UI hidden while down (fixed), random wait for rescuers (shortest / longest), pale screen while down (MCM).
0.2.6 - "Always go down" on by default, "Rescuers boost" is an on/off switch, debug menu while down, no HUD on the death screen.
0.2.5 - "Always go down" and "Wait for rescuers" MCM options; a real death fades to full black and silence.
0.2.4 - the timed autosave waits until you are back on your feet.
0.2.3 - shorter dark phase right after the fall.
0.2.2 - bleeding fully stopped on waking, Identification UI and disguise meter hidden while down, smoother fading.
0.2.1 - "Rescuers boost" MCM option (0-300 %, default 100 % = twice the damage, half the damage taken).
0.2.0 - the fight: rescuers fight your enemies (real or calculated), real death when they lose; fall 1 s, getting up 10 s.
0.1.5 - slower fall and getting up, Minimalist HUD radiation bar hidden while down.
0.1.4 - new fall camera (fast collapse, as in the game's death camera), status icons hidden while down, sound logging.
0.1.3 - Body Health System HUD and news hidden while down (0.1.2 did not work), camera no longer in the ground.
0.1.2 - whole HUD hidden while down (Body Health System HUD stayed on screen).
0.1.1 - lighter knockdown screen, heartbeat and ringing sounds, limb fix, emission and test key fixes.
0.1.0 - first test build: death catch, knockdown, wake-up in place.
