# Revival System

A mod for **S.T.A.L.K.E.R. Anomaly** and **G.A.M.M.A.** by Expand.

**[Download the latest version](https://github.com/expand0501/revival-system/releases/latest)** · [Русский](#русский)

When you would die, nearby companions, friendly stalkers and sometimes neutral stalkers can save you: you go down,
they fight off your enemies, patch you up on the spot or carry you to the nearest safe base, and then ask to be paid
for it.

## Features

- **Knockdown instead of death** for the causes you choose (stalkers, mutants, explosions, anomalies, falls,
  radiation, psy, bleeding, hunger and thirst). You lie on the ground drifting in and out of consciousness while the
  fight goes on; enemies stop shooting at you.
- **Rescuers fight for you**: companions always, friendly stalkers, neutrals by chance. Real fight first, the rest
  calculated (or calculated right away). If they all die, or the enemy comes to finish you off, you die for real.
- **Quick revival** on the spot with medicine for your cause of death (yours or the rescuer's).
- **Carried to a base**: otherwise you black out and are carried to the nearest sleep place where nobody hostile
  lives right now. A map shows the way; hostile squads near it can ambush your rescuers. Game time passes, and the
  longer the carry, the lower your survival chance.
- **Backpack**: things you don't keep stay in a backpack where you fell, marked on the map. While it lies there its
  items slowly decay (weather, ground, cover, anomalies, emissions), and stalkers may steal it.
- **Thieves and buy-back**: a friendly or neutral thief offers the backpack back for a price; bargain or threaten him
  (chances from your rank and goodwill), or kill him and take it from his body. A rescuer you didn't pay may take it
  himself.
- **Stash beacon**: a new device (traders, crafting). Left in the backpack, it marks the thief on your map.
- **The rescuer's story and price**: he tells you what happened, then you pay, take a debt (a PDA task with a
  deadline) or refuse (goodwill loss). Companions and quick revivals are free.
- **Never rescued**: deaths by emission or psi storm, the last Ironman life (when "Revival costs a life" is on), a revive artefact on your belt.
- Everything is set in MCM (7 tabs, presets); works without MCM with the defaults.
- Optional integrations, detected at runtime: Body Health System, Mags Redux / Mags Reloaded, G.A.M.M.A. disguise,
  Dynamic Dialog UI, Faction Identification UI.

## Installation (Mod Organizer 2)

1. Install the zip from [Releases](https://github.com/expand0501/revival-system/releases) as a new mod, anywhere in
   the load order. The installer offers two options: "Full limb fix for Body Health System" (not needed with the
   DOGMA limb fix) and "HD icon for HD Inventory Icons Framework" (only with that framework).
2. In game: MCM > Revival System. Can be added to a running game.

Requires Anomaly 1.5.3 with the modded exes (G.A.M.M.A. ships them). The stock 1.5.3 exes are not supported.

**Removing:** get a stolen backpack back first (it is lost with the mod), then pay your open debts, or tick MCM "Payment" > "Cancel all debts", Apply, wait for the messages,
save, then remove the mod.

The full manual and version history are in [`src/README_EN.txt`](src/README_EN.txt) (also inside the zip).
Changes per version: [`CHANGELOG.md`](CHANGELOG.md).

## Sleep places

MCM > Revival System > "Sleep places" (since 1.2.0; it was the separate addon
[Revival System - Sleep Place Editor](https://github.com/expand0501/revival-system-sleep-place-editor), remove it):
add your own sleep places, set exact wake-up points and share your list. One tab per map.

## Bug reports

Open an [issue](https://github.com/expand0501/revival-system/issues) with `Anomaly\appdata\logs\xray_*.log` (and
`appdata\logs\revival_system.log` with MCM "Debug log" on) and describe what you saw.

## Credits

- **Fenix (denis_62587)**: Sleep Animation, whose method and wake-up curve were used for the camera animations.
- **Damage_Zedd**: The Long Road Ahead, adapted for the carry map with permission (MIT License).
- **Expand**: Revival System.

## License

[CC BY-NC-SA 4.0](LICENSE): you may share and change this mod, including in modpacks, if you credit Expand, do not
use it commercially and keep the same license. The parts from The Long Road Ahead stay under the MIT License.

---

## Русский

Мод для **S.T.A.L.K.E.R. Anomaly** и **G.A.M.M.A.**, автор Expand.

**[Скачать последнюю версию](https://github.com/expand0501/revival-system/releases/latest)**

Когда вы должны погибнуть, ближайшие спутники, дружественные и иногда нейтральные сталкеры могут вас спасти: вы теряете
сознание, они отбиваются от врагов, ставят вас на ноги на месте или уносят на ближайшую безопасную базу, а потом
просят заплатить за это.

### Возможности

- **Потеря сознания вместо смерти** от выбранных причин (сталкеры, мутанты, взрывы, аномалии, падения, радиация, пси,
  кровотечение, голод и жажда). Вы лежите на земле, то теряя сознание, то приходя в себя, пока идёт бой; враги
  перестают в вас стрелять.
- **Спасатели сражаются за вас**: спутники всегда, дружественные сталкеры, нейтралы с шансом. Сначала настоящий бой,
  остаток рассчитывается (или сразу расчёт). Если все погибнут или враг подойдёт добить вас, смерть настоящая.
- **Быстрое спасение** на месте с лекарством от вашей причины смерти (вашим или спасателя).
- **Перенос на базу**: иначе вы теряете сознание и вас несут к ближайшему месту для сна, где сейчас нет враждебных.
  Путь показан на карте, враждебные отряды рядом с ним могут напасть на спасателей. Игровое время идёт, и чем дольше
  путь, тем ниже шанс выжить.
- **Рюкзак**: вещи, которые не остаются при вас, лежат в рюкзаке на месте падения, отмеченном на карте. Пока он лежит,
  вещи понемногу портятся (погода, грунт, укрытие, аномалии, выбросы), а сталкеры могут его украсть.
- **Воры и выкуп**: дружественный или нейтральный вор предлагает вернуть рюкзак за плату; можно поторговаться или
  пригрозить (шансы зависят от ранга и отношения), или убить его и забрать рюкзак с тела. Спаситель, которому вы не
  заплатили, может забрать рюкзак сам.
- **Маячок тайника**: новый прибор (торговцы, крафт). Оставленный в рюкзаке, он отмечает вора на карте.
- **Рассказ спасателя и цена**: он рассказывает, что случилось, а вы платите, берёте долг (задание в КПК со сроком)
  или отказываетесь (теряете репутацию). Спутники и быстрое спасение бесплатны.
- **Никогда не спасают**: смерть от выброса или пси-шторма, последняя жизнь в режиме Ironman (если включено «Спасение стоит жизни»), артефакт-воскреситель
  на поясе.
- Всё настраивается в MCM (7 вкладок, пресеты); без MCM работает с настройками по умолчанию.
- Необязательная поддержка модов (проверяется в игре): Body Health System, Mags Redux / Mags Reloaded, маскировка
  G.A.M.M.A., Dynamic Dialog UI, Faction Identification UI.

### Установка (Mod Organizer 2)

1. Установите zip из [Releases](https://github.com/expand0501/revival-system/releases) как новый мод, в любое место
   порядка загрузки. Установщик предлагает две опции: "Полное исправление конечностей для Body Health System" (не
   нужна с исправлением конечностей из DOGMA) и "HD icon for HD Inventory Icons Framework" (только с этим фреймворком).
2. В игре: MCM > Система спасения. Можно ставить посреди прохождения.

Нужна Anomaly 1.5.3 с modded exes (в G.A.M.M.A. они есть). Стандартные exe 1.5.3 не поддерживаются.

**Удаление:** сначала верните украденный рюкзак (вместе с модом он пропадёт), затем оплатите долги или поставьте в MCM "Оплата" галочку "Отменить все долги", примените, дождитесь
сообщений, сохранитесь и только потом удаляйте мод.

Полное описание и история версий — в [`src/README_RU.txt`](src/README_RU.txt) (он же лежит в архиве).

### Места сна

MCM > Система спасения > "Места сна" (с версии 1.2.0; раньше это был отдельный аддон
[Revival System - Sleep Place Editor](https://github.com/expand0501/revival-system-sleep-place-editor), удалите его):
свои места для сна, точные точки пробуждения и обмен списками. По вкладке на каждую карту.

### Сообщить об ошибке

Создайте [issue](https://github.com/expand0501/revival-system/issues), приложите `Anomaly\appdata\logs\xray_*.log`
(и `appdata\logs\revival_system.log` с включённым в MCM журналом отладки) и опишите, что произошло.

### Авторы

- **Fenix (denis_62587)** — Sleep Animation: по его методу и кривой пробуждения сделаны анимации камеры.
- **Damage_Zedd** — The Long Road Ahead, карта переноса сделана на её основе с разрешения автора (лицензия MIT).
- **Expand** — Revival System.

### Лицензия

[CC BY-NC-SA 4.0](LICENSE): мод можно распространять и изменять, в том числе включать в сборки, если указать автора
(Expand), не использовать его в коммерческих целях и сохранить ту же лицензию. Части из The Long Road Ahead остаются
под лицензией MIT.
