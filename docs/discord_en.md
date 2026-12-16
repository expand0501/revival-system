Dying in the Zone no longer has to mean loading a save. When you take a fatal hit, nearby **companions, friendly stalkers and sometimes neutral stalkers** can save you. You collapse and drift in and out of consciousness while they fight off whoever put you down. Then they either patch you up on the spot or carry you to the nearest safe base. When you wake up, your rescuer tells you what happened and asks to be paid for it.

It's not a free second life: rescuers can lose the fight, enemies can come to finish you off, the carry can be ambushed, and every rescue has a survival roll. Nearly everything can be set in MCM.

## 1. Going down instead of dying
- A death from a cause you allowed is cancelled and you fall to the ground. The causes are set one by one: **killed by a stalker, killed by a mutant, explosions, anomalies, falls, radiation, psy damage, bleeding, hunger and thirst, other causes**. For each cause you can set whether it can be rescued, how fast you fall, your survival chance and whether a quick revival on the spot is allowed. All MCM configurable on the "Causes" tab.
- You lie there half-conscious and blink slowly every few seconds. The screen turns pale and goes dark with each blink, the world goes quiet and you hear your heartbeat. You can still see and hear the fight around you. As time runs out, everything gets darker and quieter and your heartbeat slows. Darkness and paleness are MCM configurable ("Knockdown darkness", "Pale screen while down").
- While you are down **you can't be hurt and enemies stop shooting at you**. The HUD is hidden and saving is blocked until you are back on your feet.
- With **"Always go down"** (on by default) you go down even when nobody is around and wait for help to come. If nobody arrives within **"Time on the ground"** (30 s by default), you die for real. Both MCM configurable.
- A destroyed head (Body Health System) can be an instant death with no rescue ("Destroyed head = death", MCM configurable).

## 2. Who comes to help
- **Companions** always help. **Friendly stalkers** help too. **Neutral stalkers** help by chance ("Neutral stalkers help", MCM configurable).
- **"Only if seen or heard"** (on by default): a stalker only helps if he actually noticed you go down, or was within the "Notice radius" (15 m). Rescuers are then looked for up to 150 m. The search range has presets (Close / Normal / Wide / Max) and a "Search radius" slider, all MCM configurable.
- If G.A.M.M.A.'s **disguise** system exposes you while you lie there, rescuers who are hostile to your real faction stop helping and turn on you.

## 3. The fight
- Your rescuers fight the enemies around you. **"Fight"** mode (MCM configurable): a **real fight** you can watch, then whatever is left is **calculated**. Or **calculated** right away. The calculation looks at stalker rank, gear and mutant type.
- While the rest of a real fight is calculated, you black out for a moment ("Black screen while calculated", MCM configurable), then come to and see what happens next.
- A fight where nobody lands a hit for a while is settled by calculation ("Settle a fight with no hits", "No hits time", MCM configurable).
- **"Rescuers boost"** (on by default, MCM configurable): rescuers secretly deal double damage and take half damage while they fight for you.
- Rescuers who are hostile to each other fight it out first. The winner rescues you.
- **If all your rescuers die, the enemy walks up and finishes you off** with one aimed shot ("Enemies finish you off", MCM configurable). If the winner is a mutant, it comes and attacks you ("Mutants attack you", MCM configurable). If nobody comes to help at all, the nearest enemy who isn't busy will come to finish you. But if help notices you before he fires, the help fights him instead.

## 4. Quick revival on the spot
- When the fight is over, your rescuer runs to you, kneels in front of you and says his "heal wounded" line.
- If **you or he has medicine for your cause of death**, you can be **revived right where you fell**. Your own inventory is checked first, a companion uses his own medicine, and other rescuers have some about half of the time. Medicine examples: medkits, stimpacks, adrenaline and Morphine for wounds, falls and explosions; antirads for radiation; bandages and Coagulant for bleeding; Psy-Block for psy; glucose for hunger. The list is in `configs\misc\revival_system_meds.ltx`.
- The chance starts at the cause's survival chance and falls to the "Lowest quick revival chance" over your time on the ground: the faster help arrives, the better. On success you stand up where you fell, **nothing is left behind**, and the medicine is used up.
- After a quick revival, the next one waits for a cooldown ("Quick revival cooldown", 24 game hours). Being carried to a base or sleeping resets it. Can be turned off per cause; all MCM configurable.

## 5. Carried to a base
- No quick revival? You black out and your rescuers **carry you to the nearest sleep place** where nobody hostile to you or to them lives right now (checked live: nearby squads and mutants). If you have medicine for the cause, a secret sleep spot is fine. Without it, they carry you to a proper base. A base is preferred if it's at most 30 % farther than a secret spot ("Base preference", MCM configurable). The way to other levels goes through the real level transitions. "Carry to a sleep place" can be turned off in MCM, and then you wake up where you fell.
- **The way is shown on a map of the Zone**: you watch your rescuers' pawn walk the roads to the base. **Hostile squads and mutants really near the way can ambush them**. They slip past unseen, or a calculated fight follows. Your rescuers' dead are really dead, and if they all die, so do you. Map, ambushes, sneaking chances, sounds and map duration are all MCM configurable ("The way to the base").
- **Game time passes** for the carry ("Carry speed", MCM configurable). The longer the carry, the lower your chance to survive, like a "golden hour" ("Survival half-life", "Lowest survival share", MCM configurable). The red **Condition** bar on the map shows how you're doing. Medicine gives a bonus ("Medicine bonus"), and waiting long for help lowers your chance ("Waiting penalty"). Both MCM configurable.
- 24 sleep places across the Zone have hand-placed wake-up points. With the separate addon **Revival System - Sleep Place Editor** you can add your own places, set exact wake-up points and share your list with other players.

## 6. Waking up
- You wake up with a fade-in and a wake-up camera animation. Your rescuer stands in front of you (1.8 m, "Waiting distance after waking", MCM configurable). You can't be carried to levels the Brain Scorcher still blocks.
- After waking: **20 % health**, radiation cleared, psy health full, bleeding stopped. With Body Health System, the limbs hurt by the knockdown are at half health and the others stay as they were. "Health after waking", "Health of hurt limbs" and "Health of other limbs" are MCM configurable.
- "Hurt limb = the bone hit" (on by default): the body part that was really hit is the one that's hurt, not a random one picked by BHS. The optional installer part **"Full limb fix for Body Health System"** does that for every hit in the whole game (not needed with the DOGMA limb fix).

## 7. Your stuff
- The things you don't keep go into a **backpack where you went down, marked on your map**. Go back and get them.
- Always kept: items in slots and quest items. Also kept by default: PDA, flashlight, bolts and the rest of the game's keep list, meds, food and drinks, ammo for your guns, belt artefacts and carried magazines (Mags Redux / Mags Reloaded). Every "Keep ..." switch is MCM configurable on the "Items" tab.
- A quick revival on the spot leaves nothing behind.

## 8. The rescuer's story and his price
- He talks to you: **what happened, what knocked you down, whom they killed, where they carried you**. During his talk your view turns to his face ("Look at the rescuer", MCM configurable; Dynamic Dialog UI does that itself if you have it).
- **Companions and quick revivals are free**: you just thank him.
- Everyone else wants money. Friends ask 3,000 RU, neutrals 6,000 RU, plus 500–3,000 RU per enemy killed and 1,000 RU per 10 minutes of carrying. Good relations with his faction make it up to 25 % cheaper, bad ones up to 25 % dearer, and the price never goes above 30,000 RU. You can:
  - **pay** right away;
  - **owe it**: a PDA task with a marker on him, pay him within 3 days by talking to him. A debt costs more the lower your goodwill with his faction ("Debt surcharge", up to 50 %), and he tells you how much. If you don't pay, you lose 400 goodwill with his faction. If he dies, you owe nothing;
  - **refuse**: you lose 200 goodwill with his faction.
- Presets **Mild / Normal / Harsh** set price, goodwill loss, time to pay and debt surcharge together, or tune each one yourself. "Ask for payment" off makes every rescue free. All MCM configurable on the "Payment" tab.

## 9. Never rescued
- Deaths caused by an **emission or psi storm**, your **last Ironman life**, or when you wear an artefact that revives you by itself (Seraphim).
- Ironman: whether a revival costs one of your lives is up to you ("Revival costs a life", MCM configurable).

## 10. Death screen
- Every real death fades to full black and silence and shows **why there was no rescue** (nobody came, rescuers lost, finished off, didn't survive the carry ...). "GAME OVER" and "Press Space to continue" are hidden. "Black screen on death", "Show why you died", "Hide 'GAME OVER'" and "Hide 'Press Space to continue'" are MCM configurable on the "Screen" tab.

## Install / remove
- **Requires** Anomaly 1.5.3 with the modded exes, which G.A.M.M.A. includes. MCM is optional; without it the defaults are used. Install with Mod Organizer 2, anywhere in the load order.
- Optional support, detected automatically: Body Health System, Mags Redux / Mags Reloaded, G.A.M.M.A. disguise, Dynamic Dialog UI, Faction Identification UI.
- **Safe to install mid-playthrough**: just load your save.
- **Before removing it mid-playthrough**: pay your open debts, or tick "Cancel all debts" in the MCM "Payment" tab, Apply, wait for the messages in game, save, and only then remove the mod. Otherwise an unfinished debt task stays in your save.

## Bug reports
Post them here, with:
- your `xray_*.log` from `Anomaly\appdata\logs\` (for a crash also the `.mdmp` dump if there is one). With "Debug log" on in MCM, also `appdata\logs\revival_system.log`;
- mod version, GAMMA version and engine (default GAMMA modded exes or another build);
- what happened vs. what you expected, and how to make it happen again;
- your Revival System MCM settings if you changed them, and other mods that touch death, companions or the HUD;
- a screenshot or short video if it's visual.

## Links
Download: https://github.com/expand0501/revival-system/releases/latest
GitHub: https://github.com/expand0501/revival-system

Credits: wake-up camera made with the method of **Sleep Animation** by Fenix (denis_62587). The carry map is adapted from **The Long Road Ahead** by Damage_Zedd, with the author's permission.
