"""Source of the eng / rus string files of Revival System.

Run from the mod folder:  python -I tools/strings.py
Writes src/gamedata/configs/text/{eng,rus}/*.xml (eng ASCII, rus Windows-1251, CRLF).
Edit the strings here, never the generated xml files.
"""
import os
from xml.sax.saxutils import escape

VERSION = "2.1.0-test2"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(ROOT, "src", "gamedata", "configs", "text")

M = "ui_mcm_revival_system_"

# MCM tab of every option (option string id = ui_mcm_revival_system_<tab>_<option>, MCM path revival_system/<tab>/<option>)
CAUSES = ["stalker", "mutant", "explosion", "anomaly", "fall", "radiation", "psy", "bleeding", "hunger", "other"]
TAB = {}
for _o in ("enabled", "balance", "custom_balance", "carry", "ironman_life", "debug", "debug_key", "give_up_key", "give_up_hold", "give_up_hint"):
    TAB[_o] = "main"
for _o in ("items", "keep_list", "keep_meds", "keep_food", "keep_ammo", "keep_belt", "keep_mags"):
    TAB[_o] = "items"
for _c in CAUSES:
    for _p in ("cause_", "survive_", "quick_"):
        TAB[_p + _c] = "causes"
TAB["head_death"] = TAB["cause_psy_field"] = "causes"
for _o in ("dark", "pale", "black_time", "msg_time", "news_hide", "quiet_zones", "zones_reset", "death_black", "death_reason", "hide_game_over", "hide_continue"):
    TAB[_o] = "screen"
for _o in ("pay_dialog", "talk_look", "pay_price", "pay_goodwill", "pay_hours", "pay_interest", "pay_cancel"):
    TAB[_o] = "payment"
for _o in ("decay", "decay_rate", "decay_floor", "decay_grace",
           "em_loss", "em_device", "beacon_carry_hours", "beacon_trade_chance", "beacon_hours", "theft",
           "theft_chance", "theft_grace", "theft_savior", "buy_nobeacon", "buy_greed", "buy_savior_extra",
           "buy_bargain_cut", "buy_threat_cut", "buy_threat_hostile"):
    TAB[_o] = "stash"  # 1.1.0


def o(name):
    """String id of an option name (add "_desc" for its hint)."""
    return M + TAB.get(name, "rescue") + "_" + name


# cause: (title eng, title rus, what it covers eng, rus)
CAUSE_TEXT = {
    "stalker": ("Killed by a stalker", "Убит сталкером",
                "Shot, stabbed or blown up by a stalker (also his grenades).",
                "Застрелен, зарезан или подорван сталкером (включая его гранаты)."),
    "mutant": ("Killed by a mutant", "Убит мутантом",
               "Any mutant attack, including psy attacks of controllers.",
               "Любая атака мутанта, включая пси-атаки контролёров."),
    "explosion": ("Explosions", "Взрывы",
                  "Explosions nobody threw at you: barrels, mines, your own grenade.",
                  "Взрывы, которые никто в вас не бросал: бочки, мины, ваша собственная граната."),
    "anomaly": ("Anomalies", "Аномалии",
                "Anomalies, fire, electricity and chemical burns.",
                "Аномалии, огонь, электричество и химические ожоги."),
    "fall": ("Falls", "Падения", "Falling from a height.", "Падение с высоты."),
    "radiation": ("Radiation", "Радиация", "Dying from radiation sickness.", "Смерть от лучевой болезни."),
    "psy": ("Psy damage", "Пси-урон",
            "Psy health running out (not from an emission or a psi storm).",
            "Пси-здоровье закончилось (не от Выброса и не от пси-шторма)."),
    "bleeding": ("Bleeding", "Кровотечение",
                 "Bleeding out after the fight is over.",
                 "Смерть от потери крови, когда бой уже закончился."),
    "hunger": ("Hunger and thirst", "Голод и жажда", "Starving or dying of thirst.", "Смерть от голода или жажды."),
    "other": ("Other causes", "Прочие причины", "Anything the mod can't recognise.", "Всё, что мод не может распознать."),
}

# id: (english, russian)
MCM = {
    M + "tab_payment": ("Payment", "Оплата"),
    M + "desc_payment": (
        "After you wake up, your rescuer tells you what happened and asks for money. Pay, owe it (a PDA task, it costs more) or refuse (you lose goodwill with that faction). Companions and quick revivals are free: you just thank them.",
        "После пробуждения спаситель рассказывает, что произошло, и просит денег. Заплатите, останьтесь в долгу (задание в КПК, выходит дороже) или откажитесь (отношение его группировки к вам ухудшится). Спутники и быстрое спасение бесплатны: вы просто благодарите."),
    o("pay_dialog"): ("Ask for payment", "Просить плату"),
    o("pay_dialog") + "_desc": (
        "Your rescuer asks for money when he talks to you after you wake up. Off: he still tells you what happened, you just thank him; debts you already have stay.",
        "Спаситель просит денег, когда заговаривает с вами после пробуждения. Выключено: он всё равно рассказывает, что произошло, вы просто благодарите; уже взятые долги остаются."),
    o("talk_look"): ("Look at the rescuer", "Смотреть на спасителя"),
    o("talk_look") + "_desc": (
        "Your view turns smoothly to the rescuer's face while he talks to you after you wake up. Does nothing when Dynamic Dialog UI is installed: it turns the view itself.",
        "Взгляд плавно поворачивается к лицу спасителя, пока он говорит с вами после пробуждения. Ничего не делает, если установлен Dynamic Dialog UI: он сам поворачивает взгляд."),
    o("pay_price"): ("Price (%)", "Цена (%)"),
    o("pay_price") + "_desc": (
        "100 % = 3 000 RU from a friend or 6 000 RU from a neutral, plus 500 to 3 000 RU per enemy killed for you and 1 000 RU per 10 minutes of carrying. Good relations with the rescuer's faction lower it, bad ones raise it (by up to 25 %). At most 30 000 RU at 100 %.",
        "100 % = 3 000 руб. у друга или 6 000 руб. у нейтрала, плюс 500-3 000 руб. за каждого убитого ради вас врага и 1 000 руб. за каждые 10 минут переноса. Хорошие отношения с группировкой спасителя снижают цену, плохие повышают (до 25 %). Не больше 30 000 руб. при 100 %."),
    o("pay_goodwill"): ("Goodwill loss (%)", "Потеря отношения (%)"),
    o("pay_goodwill") + "_desc": (
        "Goodwill with the rescuer's faction you lose. 100 % = 200 for refusing to pay (never so much that they become your enemies), 400 for a debt not paid in time. 0 = none.",
        "Насколько ухудшается отношение группировки спасителя. 100 % = 200 за отказ платить (но не настолько, чтобы они стали вашими врагами), 400 за долг, не отданный в срок. 0 = не ухудшается."),
    o("pay_hours"): ("Time to pay a debt (h)", "Срок отдачи долга (ч)"),
    o("pay_hours") + "_desc": (
        "Game hours to find your rescuer and pay. Counts for new debts. If the rescuer dies, the debt is gone.",
        "Сколько игровых часов есть, чтобы найти спасителя и заплатить. Действует для новых долгов. Если спаситель погибнет, долг исчезает."),
    o("pay_interest"): ("Debt surcharge (%)", "Наценка за долг (%)"),
    o("pay_interest") + "_desc": (
        "How much more a debt costs than paying at once, by your goodwill with the rescuer's faction: 0 at the highest goodwill, this "
        "value at the lowest goodwill at which he is still not hostile to you. 0 = a debt costs the same.",
        "Насколько долг дороже оплаты сразу, в зависимости от отношения группировки спасителя к вам: 0 при наилучшем отношении, это "
        "значение при наихудшем, при котором он ещё не враждебен. 0 = долг стоит столько же."),
    M + "hdr_uninstall": ("Before uninstalling", "Перед удалением мода"),
    o("pay_cancel"): ("Cancel all debts", "Отменить все долги"),
    o("pay_cancel") + "_desc": (
        "Before removing the mod: tick this, press Apply, go back to the game, wait for the messages about your debts, then "
        "save. Closes every debt task without goodwill loss. While it is on, rescuers still talk to you but don't ask for payment. A stolen backpack you haven't got back is lost with the mod: get it back first.",
        "Перед удалением мода: включите, нажмите \"Применить\", вернитесь в игру, дождитесь сообщений о долгах и "
        "сохранитесь. Закрывает все задания с долгами без потери репутации. Пока включено, спасатели заговаривают с вами, но не просят плату. Украденный рюкзак, который вы не вернули, пропадёт вместе с модом: сначала верните его."),
    "ui_mcm_menu_revival_system": ("Revival System", "Система спасения"),
    M + "tab_main": ("Main", "Основное"),
    M + "tab_causes": ("Causes", "Причины"),
    M + "tab_rescue": ("Rescue", "Спасение"),
    M + "tab_screen": ("Screen", "Экран"),
    M + "tab_items": ("Items", "Вещи"),
    M + "title": ("Revival System", "Система спасения"),
    M + "credits": (
        "Revival System by Expand. Wake-up camera animation: Sleep Animation by Fenix (denis_62587). Carry map: The Long Road Ahead by Damage_Zedd.",
        "Система спасения от Expand. Анимация камеры при пробуждении: Sleep Animation от Феникс (denis_62587). Карта переноса: The Long Road Ahead от Damage_Zedd."),

    # ---------------------------------------------------------------- main
    o("enabled"): ("Enable rescues", "Включить спасение"),
    o("enabled") + "_desc": (
        "When you would die, nearby companions, friendly stalkers and sometimes neutral stalkers can rescue you instead. Off = no rescues; deaths keep the black death screen of this mod.",
        "Когда вы должны погибнуть, ближайшие спутники, дружественные и иногда нейтральные сталкеры могут вас спасти. Выкл. = спасения нет, но чёрный экран смерти этого мода остаётся."),
    o("carry"): ("Carry to a sleep place", "Нести к месту сна"),
    o("carry") + "_desc": (
        "On: after a rescue the rescuers carry you to the nearest sleep place where nobody hostile to you or to them "
        "lives right now, and game time passes for the way. Other levels are measured by the way through the level "
        "transitions. A base is preferred over a secret spot that is only a little nearer (\"Base preference\", Rescue "
        "tab). With medicine for your cause of death: any sleep place, "
        "secret spots too; without it: a base only. Off: you wake up where you fell, as you also do when no place can "
        "be used. Add places and exact wake-up points in the \"Sleep places\" tab.",
        "Вкл.: после спасения вас несут к ближайшему месту сна, где сейчас не живёт никто враждебный вам или "
        "спасателям; на дорогу уходит игровое время. Путь на другие локации считается через переходы. База "
        "предпочитается тайному месту, которое лишь немного ближе (\"Предпочтение баз\", вкладка \"Спасение\"). Если есть лекарство от причины смерти, подходит любое место, "
        "в том числе тайные; без него только база. Выкл.: вы приходите в себя там, где упали; так же будет, если ни "
        "одно место не подходит. Места и точные точки пробуждения задаются на вкладке \"Места сна\"."),
    o("ironman_life"): ("Revival costs a life", "Спасение стоит жизни"),
    o("ironman_life") + "_desc": (
        "Ironman mode only: a rescue uses up one of your spare lives. On your last life you are never rescued. "
        "Off: rescues are free and also work on your last life.",
        "Только для режима Ironman: спасение тратит одну из запасных жизней. На последней жизни спасения нет. "
        "Выкл.: спасение бесплатно и работает и на последней жизни."),
    M + "hdr_balance": ("Balance", "Баланс"),
    o("balance"): ("Balance preset", "Пресет баланса"),
    o("balance") + "_desc": (
        "Sets every balance value of the mod. Easy: help comes more often, you survive long carries, wake up healthier, pay less, and your backpack is safer. Normal: the intended experience. Hard: help is rarer and must come fast, carries are dangerous, rescues cost more, and the backpack wears out and gets stolen sooner. On/off switches are not changed.",
        "Задаёт все значения баланса мода. Лёгкий: помощь приходит чаще, вы переживаете долгий перенос, просыпаетесь здоровее, платите меньше, а рюкзак в большей сохранности. Обычный: как задумано. Сложный: помощь приходит реже и должна успеть быстро, перенос опасен, спасение дороже, а рюкзак быстрее портится и чаще пропадает. Переключатели не меняются."),
    "revival_system_main_balance_lst_easy": ("Easy", "Лёгкий"),
    "revival_system_main_balance_lst_normal": ("Normal", "Обычный"),
    "revival_system_main_balance_lst_hard": ("Hard", "Сложный"),
    o("custom_balance"): ("Custom balance", "Своя настройка баланса"),
    o("custom_balance") + "_desc": (
        "Off: the balance preset decides. On: sliders for every balance value appear on the tabs Causes, Rescue, Stash and Payment, and they decide instead. They start from the preset you picked.",
        "Выкл.: всё решает пресет баланса. Вкл.: на вкладках с причинами, спасением, тайником и оплатой появляются ползунки для всех значений баланса, и решают они. Ползунки начинают с выбранного пресета."),
    M + "hdr_give_up": ("Give up", "Сдаться"),
    o("give_up_key"): ("Revival System: give up", "Система спасения: сдаться"),
    o("give_up_key") + "_desc": (
        "While you lie knocked down, hold this key to give up: you die at once and the death screen says you gave up. Works until the screen goes black for the rescue. Costs an Ironman life like any death. Unbind it to turn this off.",
        "Пока вы лежите без сознания, удерживайте эту клавишу, чтобы сдаться: вы сразу погибаете, а на экране смерти будет сказано, что вы сдались. Работает, пока экран не потемнеет для спасения. Как и любая смерть, тратит жизнь Ironman. Чтобы отключить, снимите назначение клавиши."),
    o("give_up_hold"): ("Hold time to give up", "Время удержания, чтобы сдаться"),
    o("give_up_hold") + "_desc": (
        "Seconds you must hold the give-up key, so a stray press does not kill you. 0 = a single press is enough.",
        "Сколько секунд нужно держать клавишу, чтобы сдаться, чтобы случайное нажатие не убило вас. 0 = хватит одного нажатия."),
    o("give_up_hint"): ("Show the give-up hint", "Показывать подсказку \"Сдаться\""),
    o("give_up_hint") + "_desc": (
        "While you lie knocked down, a line at the bottom of the screen names the give-up key, e.g. \"Hold G to give up\". It appears 2 s after the fall and goes away when the screen goes black.",
        "Пока вы лежите без сознания, внизу экрана написано, какой клавишей можно сдаться, например \"Удерживайте G, чтобы сдаться\". Появляется через 2 с после падения и исчезает, когда экран темнеет."),
    M + "hdr_debug": ("Debug", "Отладка"),
    o("debug"): ("Debug log", "Журнал отладки"),
    o("debug") + "_desc": (
        "Writes what the mod decides to its own log file, appdata\\logs\\revival_system.log (errors still go to the game log too), and shows a short report after waking up. Also enables the test key.",
        "Пишет решения мода в его собственный файл appdata\\logs\\revival_system.log (ошибки по-прежнему попадают и в лог игры) и показывает короткий отчёт после пробуждения. Также включает тестовую клавишу."),
    o("debug_key"): ("Revival System: test knockdown", "Система спасения: тест падения"),
    o("debug_key") + "_desc": (
        "With the debug log on: knocks you down as if you died, without dying and without costing an Ironman life.",
        "При включённом журнале отладки: роняет вас, как будто вы погибли, но без смерти и без траты жизни Ironman."),

    # ---------------------------------------------------------------- causes (per-cause entries added below)
    M + "desc_causes": (
        "For each cause of death: whether you can be rescued and whether a quick revival on the spot is allowed. With \"Custom balance\" on (tab Main) also your survival chance. Deaths caused by an emission or a psi storm are never rescued. A test knockdown uses the cause of the last hit.",
        "Для каждой причины смерти: возможно ли спасение и разрешено ли быстрое спасение на месте. С включённой \"Своей настройкой баланса\" (вкладка \"Основное\") также шанс выжить. Гибель от Выброса или пси-шторма не спасается никогда. Тестовое падение берёт причину последнего попадания."),
    M + "hdr_head": ("Head wounds", "Ранения головы"),
    o("head_death"): ("Destroyed head = death", "Разрушенная голова = смерть"),
    o("head_death") + "_desc": (
        "With Body Health System: when your head health drops to 0 you die at once, without a rescue: the screen goes "
        "black and silent right away. Off: such a death can be rescued like any other.",
        "С Body Health System: когда здоровье головы падает до 0, вы погибаете сразу, без спасения: экран мгновенно "
        "чернеет и звук пропадает. Выключено: такую смерть можно спасти, как любую другую."),

    # ---------------------------------------------------------------- rescue
    M + "hdr_search": ("Who comes to help", "Кто приходит на помощь"),
    o("rescue_radius"): ("Rescuer distance (m)", "Дальность спасателей (м)"),
    o("rescue_radius") + "_desc": (
        "Only with \"Only if seen or heard\" off: how close a friendly or neutral stalker must be to help you. Larger = more help. With it on, stalkers up to 150 m away help if they noticed you. Companions always help, up to 150 m away.",
        "Только при выключенной опции \"Только если видели или слышали\": насколько близко должен быть дружественный или нейтральный сталкер, чтобы помочь. Больше = больше помощи. Если она включена, помогают заметившие вас сталкеры не дальше 150 м. Спутники помогают всегда, до 150 м."),
    o("radius"): (
        "Enemy distance (m)",
        "Дальность врагов (м)"),
    o("radius") + "_desc": (
        "Enemies this close to you count in the fight your rescuers must win. An enemy farther away joins once he hits a rescuer; whoever downed you always counts. Larger = more enemies to beat.",
        "Враги ближе этого расстояния от вас участвуют в бою, который должны выиграть спасатели. Враг, который дальше, вступает в бой, когда попадёт в спасателя; тот, кто вас свалил, участвует всегда. Больше = больше врагов."),
    o("down_time"): ("Time on the ground (s)", "Время на земле (с)"),
    o("down_time") + "_desc": (
        'The longest time you lie on the ground before the blackout, the same for every knockdown. Rescuers must come within it, or you die. A real fight still going at the end is settled by calculation. If the fight ends sooner, your rescuer comes at once. From the fall to the end of this time every blink leaves the screen a bit darker and paler and the sounds a bit quieter, and the heartbeat slows down. The quick revival chance falls over this time.',
        'Наибольшее время, которое вы лежите на земле до потери сознания, одинаковое при каждом падении. Спасатели должны прийти за это время, иначе вы умираете. Настоящий бой, не закончившийся к этому моменту, решает расчёт. Если бой кончился раньше, спасатель идёт к вам сразу. От падения до конца этого времени после каждого моргания экран чуть темнее и бледнее, звуки чуть тише, а сердце бьётся всё медленнее. Шанс быстрого спасения падает за это время.'),
    o("always_down"): ("Always go down", "Всегда терять сознание"),
    o("always_down") + "_desc": (
        "On: you always go down and wait for rescuers to come near enough; if nobody comes within the time on the ground, you die. Off: with nobody near who can help, you simply die.",
        "Включено: вы всегда теряете сознание и ждёте, пока спасатели подойдут достаточно близко; если никто не придёт за время на земле, вы умираете. Выключено: если рядом некому помочь, вы просто умираете."),
    o("neutral_chance"): ("Neutral stalkers help (%)", "Помощь нейтралов (%)"),
    o("neutral_chance") + "_desc": (
        "Chance for each neutral stalker nearby to help you. Companions and friendly stalkers always help. Your own faction helps more readily: most always do, while mercenaries, Freedom, bandits and renegades have their own chance, set by the balance preset and never below this one.",
        "Шанс, что каждый нейтральный сталкер рядом придёт на помощь. Спутники и дружественные сталкеры помогают всегда. Своя группировка помогает охотнее: большинство всегда, а у наёмников, «Свободы», бандитов и ренегатов свой шанс, его задаёт пресет баланса, и он не ниже этого."),
    o("seen_heard"): ("Only if seen or heard", "Только если видели или слышали"),
    o("seen_heard") + "_desc": (
        "On: a stalker up to 150 m away helps, but only if he noticed you: he saw or heard you from shortly before your fall on, or he is very close. Uses the game's own memory, checked every second, so a short glimpse counts. Off: every friendly or neutral stalker near enough can help (how near: balance preset). Companions always help, up to 150 m away.",
        "Вкл.: помогает сталкер не дальше 150 м, но только если заметил вас: видел или слышал вас начиная с момента незадолго до падения или находится совсем рядом. Используется память самой игры, проверка каждую секунду, так что короткий взгляд засчитывается. Выкл.: помочь может любой дружественный или нейтральный сталкер достаточно близко (насколько близко, решает пресет баланса). Спутники помогают всегда, до 150 м."),

    M + "hdr_fight": ("Fight", "Бой"),
    o("fight_mode"): ("Fight", "Бой"),
    o("fight_mode") + "_desc": (
        'How the rescuers fight the enemies around you. Real: they really fight while you lie on the ground, up to the time on the ground; whatever is left then is settled by calculation. Calculated: settled by calculation right away, by rank and mutant type. Rescuers can get a secret boost (below).',
        'Как спасатели сражаются с врагами вокруг вас. Настоящий: они по-настоящему дерутся, пока вы лежите, но не дольше времени на земле; всё, что осталось, решает расчёт. Расчёт: исход сразу рассчитывается по рангу и виду мутантов. Спасатели могут получить тайное усиление (ниже).'),
    "revival_system_rescue_fight_mode_lst_real": ("Real, then calculated", "Настоящий, потом расчёт"),
    "revival_system_rescue_fight_mode_lst_calc": ("Calculated", "Расчёт"),
    o("stall_calc"): ("Settle a fight with no hits", "Рассчитать бой без попаданий"),
    o("stall_calc") + "_desc": (
        'Real fight only: if rescuers and enemies trade no hits for the time below, the rest of the fight is settled by calculation instead of waiting for the end of the time on the ground.',
        'Только для настоящего боя: если спасатели и враги не попадают друг в друга в течение времени ниже, остаток боя рассчитывается сразу, без ожидания конца времени на земле.'),
    o("reopen_time"): ("Fight on the savior's way (s)", "Бой на пути спасателя (с)"),
    o("reopen_time") + "_desc": (
        'Real fight only: if your savior runs into an enemy or another rescuer on his way to you, the fight starts again once. It may go on this many seconds, even when the time on the ground is already up; whatever is left then is settled by calculation. 0 = calculated at once.',
        'Только для настоящего боя: если спасатель по пути к вам встретит врага или другого спасателя, бой начинается снова (один раз). Он может идти столько секунд, даже если время на земле уже вышло; всё, что осталось, решает расчёт. 0 = расчёт сразу.'),
    o("calc_black"): ("Black screen while calculated (s)", "Чёрный экран на время расчёта (с)"),
    o("calc_black") + "_desc": (
        "Real fight only: when the rest of the fight is calculated (time on the ground is up, or no hits), you black out for this long, so the calculated deaths aren't seen, then come to again and see what follows: your rescuer coming to you, or the winners coming to finish you off. 0 = off, the result is applied at once.",
        'Только для настоящего боя: когда остаток боя рассчитывается (время на земле вышло или нет попаданий), вы теряете сознание на это время, чтобы рассчитанные смерти не было видно, затем приходите в себя и видите, что дальше: спасатель идёт к вам или победители идут вас добить. 0 = выключено, результат применяется сразу.'),
    o("rescuers_boost"): ("Rescuers boost", "Усиление спасателей"),
    o("rescuers_boost") + "_desc": (
        "Secret help for your rescuers while they fight for you, in real and calculated fights: they deal twice the damage and take half.",
        "Тайная помощь спасателям, пока они дерутся за вас, в настоящем бою и в расчёте: они наносят вдвое больше урона и получают вдвое меньше."),
    o("finish_lost"): ("Enemies finish you off", "Враги добивают вас"),
    o("finish_lost") + "_desc": (
        'When the enemies kill all your rescuers, or nobody has come to help and an enemy near you is not fighting anyone, the nearest enemy stalker with a gun walks up to you, aims, says a line and shoots you, as stalkers finish off the wounded in the game. Help that notices you before the shot calls him off and fights for you. Off: you just black out and die.',
        'Когда враги убивают всех ваших спасателей или на помощь никто не пришёл, а враг рядом ни с кем не сражается, ближайший вражеский сталкер с оружием подходит к вам, целится, говорит фразу и стреляет, как в игре добивают раненых. Помощь, заметившая вас до выстрела, останавливает его и сражается за вас. Выключено: вы просто теряете сознание и умираете.'),
    o("finish_mutants"): ("Mutants attack you", "Мутанты нападают на вас"),
    o("finish_mutants") + "_desc": (
        'The same when the nearest such enemy is a mutant: it comes and attacks you. Off: you just black out and die.',
        'То же самое, когда ближайший такой враг мутант: он подходит и нападает на вас. Выключено: вы просто теряете сознание и умираете.'),
    M + "hdr_quick": ("Quick revival and medicine", "Быстрое спасение и лекарства"),
    o("found_radius"): ("Notice radius (m)", "Радиус обнаружения (м)"),
    o("found_radius") + "_desc": (
        "With \"Only if seen or heard\": a stalker this close to you counts as a rescuer even if he never saw or heard "
        "you. 0 = only those who saw or heard you.",
        "С опцией \"Только если видели или слышали\": сталкер ближе этого расстояния считается спасателем, даже если "
        "не видел и не слышал вас. 0 = только те, кто видел или слышал."),
    M + "desc_quick": (
        'After the fight your rescuer runs to you. If you or he has medicine for your cause of death (your inventory first; a companion uses his own, other rescuers have some half of the time), you can be revived on the spot: a roll against a chance that falls from the survival chance of the cause at your fall to the lowest quick revival chance at the end of the time on the ground, and stays there. The medicine is used up. Without medicine, or during an emission or a psi storm, there is no quick revival and you are carried to a base.',
        'После боя спасатель бежит к вам. Если у вас или у него есть лекарство от причины смерти (сначала ищется у вас; спутник использует своё, у других спасателей оно есть в половине случаев), вас могут поднять на месте: бросок против шанса, который падает от шанса выжить для этой причины в момент падения до наименьшего шанса быстрого спасения к концу времени на земле и дальше не меняется. Лекарство тратится. Без лекарства, а также во время выброса или пси-шторма быстрого спасения нет, и вас несут на базу.'),
    o("quick_min"): ("Lowest quick revival chance (%)", "Наименьший шанс быстрого спасения (%)"),
    o("quick_min") + "_desc": (
        'The quick revival chance falls in a straight line from the survival chance of the cause at your fall to this value at the end of the time on the ground. A rescuer who reaches you later gets this chance.',
        'Шанс быстрого спасения падает по прямой от шанса выжить для причины в момент падения до этого значения к концу времени на земле. Спасатель, добежавший позже, получает этот шанс.'),
    o("meds_bonus"): ("Medicine bonus (%)", "Бонус лекарства (%)"),
    o("meds_bonus") + "_desc": (
        "Added to the survival chance when you or your rescuer had medicine for the cause (it is used up). The total "
        "never goes above 100 %.",
        "Добавляется к шансу выжить, если у вас или спасателя было лекарство от причины смерти (оно тратится). Итог "
        "никогда не выше 100 %."),
    o("wait_loss"): ("Waiting penalty (%)", "Штраф за ожидание (%)"),
    o("wait_loss") + "_desc": (
        "How much of the cause's survival chance you lose if the rescuer reaches you only at the end of the time on the "
        "ground. Less waiting = less loss, in a straight line. Medicine is added after it. 0 = waiting costs nothing.",
        "Какую часть шанса выжить для причины вы теряете, если спасатель добегает только к концу времени на земле. "
        "Меньше ожидания = меньше потеря, по прямой. Лекарство добавляется после. 0 = ожидание ничего не стоит."),
    o("quick_cooldown"): ("Quick revival cooldown (h)", "Перезарядка быстрого спасения (ч)"),
    o("quick_cooldown") + "_desc": (
        "Game hours after a quick revival before the next one is possible. Being carried to a base or sleeping "
        "resets it. 0 = no cooldown.",
        "Сколько игровых часов после быстрого спасения следующее невозможно. Сбрасывается, когда вас приносят на "
        "базу или когда вы спите. 0 = без перезарядки."),

    M + "hdr_carry": ("Carry", "Перенос"),
    M + "desc_carry": (
        "Game time passes while you are carried, and the longer the carry, the lower your survival chance (the "
        "\"golden hour\").",
        "Пока вас несут, проходит игровое время, и чем дольше дорога, тем ниже шанс выжить (\"золотой час\")."),
    o("base_more"): ("Base preference (%)", "Предпочтение баз (%)"),
    o("base_more") + "_desc": (
        "You are carried to a base (somebody lives there) instead of the nearest secret sleep spot if the base is less "
        "than this much farther away. Higher = bases more often, but longer carries. 0 = always the nearest place. "
        "Without medicine you are carried to bases only.",
        "Вас несут на базу (там кто-то живёт), а не в ближайшее тайное место сна, если база дальше меньше чем на "
        "столько. Больше = чаще базы, но дольше дорога. 0 = всегда ближайшее место. Без лекарства вас несут только "
        "на базы."),
    o("carry_speed"): ("Carry speed (km/h)", "Скорость переноса (км/ч)"),
    o("carry_speed") + "_desc": (
        "How fast the rescuers carry you. Sets how much game time passes: lower = more time. 10 minutes are always "
        "added for picking you up.",
        "Как быстро вас несут. Определяет, сколько проходит игрового времени: меньше = больше времени. Всегда "
        "добавляется 10 минут на то, чтобы вас поднять."),
    o("falloff_half"): ("Survival half-life (min)", "Период полураспада шанса (мин)"),
    o("falloff_half") + "_desc": (
        "Game minutes of carrying after which the survival chance is half of its start value. Lower = long carries "
        "are more dangerous.",
        "Через сколько игровых минут переноса шанс выжить падает вдвое от начального. Меньше = долгий перенос "
        "опаснее."),
    o("falloff_floor"): ("Lowest survival share (%)", "Минимальная доля шанса (%)"),
    o("falloff_floor") + "_desc": (
        "The survival chance never drops below this share of its start value, however long the carry. 100 = no drop.",
        "Шанс выжить никогда не падает ниже этой доли от начального, как бы долго вас ни несли. 100 = без падения."),

    M + "hdr_road": ("The way to the base", "Дорога до базы"),
    M + "desc_road": (
        "While you are carried, a map shows the way. Hostile stalkers and mutants near it can attack your rescuers; the fight is calculated. If all of them die, so do you.",
        "Пока вас несут, карта показывает путь. Враждебные сталкеры и мутанты рядом с ним могут напасть на спасателей; бой рассчитывается. Если все они погибнут, умрёте и вы."),
    M + "desc_road_author": (
        "Based on The Long Road Ahead by Damage_Zedd, used with the author's permission.",
        "Основано на моде The Long Road Ahead от Damage_Zedd, использовано с разрешения автора."),
    o("road"): ("Show the way on a map", "Показывать путь на карте"),
    o("road") + "_desc": (
        "On: the carry is shown on the map of the Zone. Off: only the black screen, and no ambushes.",
        "Включено: перенос показан на карте Зоны. Выключено: только чёрный экран, и без засад."),
    o("road_roll"): ("Survival rolled on the way", "Шанс выжить проверяется в пути"),
    o("road_roll") + "_desc": (
        "On: the red bar falls while the map is shown and you die when it is empty. The lower the survival chance, the faster it falls; the odds are the same as one roll, but fights make them worse. Off: one roll before the map.",
        "Включено: красная полоса убывает, пока показана карта, и вы умираете, когда она пуста. Чем ниже шанс выжить, тем быстрее она убывает; шансы те же, что при одной проверке, но бои их снижают. Выключено: одна проверка до карты."),
    o("road_delay"): ("Time lost per fight (min)", "Потеря времени на бой (мин)"),
    o("road_delay") + "_desc": (
        "Game minutes each won fight adds to the carry. A longer carry lowers the survival chance and raises the price. 0 = fights cost no time.",
        "Сколько игровых минут каждый выигранный бой добавляет к переносу. Чем дольше перенос, тем ниже шанс выжить и выше цена. 0 = бои не отнимают времени."),
    o("road_rate"): ("Map time per game hour (s)", "Время карты за игровой час (с)"),
    o("road_rate") + "_desc": (
        "How many seconds the map is shown per game hour of the carry, at least 4. A longer way or a lower carry speed = longer. Each fight adds about 5 seconds.",
        "Сколько секунд карта показывается за каждый игровой час переноса, не меньше 4. Дольше путь или ниже скорость переноса = дольше показ. Каждый бой добавляет около 5 секунд."),
    o("road_max"): ("Longest map time (s)", "Максимальное время карты (с)"),
    o("road_max") + "_desc": (
        "The map is never shown longer than this, fights not counted.",
        "Дольше этого карта не показывается, не считая боёв."),
    o("road_volume"): ("Sounds on the way (%)", "Звуки в дороге (%)"),
    o("road_volume") + "_desc": (
        "Volume of the steps and fights while the map is shown. 0 = silent.",
        "Громкость шагов и боёв, пока показана карта. 0 = без звука."),
    o("road_ambush"): ("Ambushes", "Засады"),
    o("road_ambush") + "_desc": (
        "Squads that really are near the way can attack: mutants and enemies of your rescuer. Those killed are really dead. Nobody attacks within 100 m of the start and the place.",
        "Отряды, которые действительно находятся у дороги, могут напасть: мутанты и враги вашего спасителя. Убитые погибают по-настоящему. В пределах 100 м от начала пути и места назначения никто не нападает."),
    o("road_range"): ("Ambush distance (m)", "Дальность засады (м)"),
    o("road_range") + "_desc": (
        "How close to the way a squad must be to notice your rescuers. Higher = more ambushes.",
        "Насколько близко к дороге должен быть отряд, чтобы заметить спасателей. Больше = больше засад."),
    o("road_fights"): ("Most fights per carry", "Боёв за перенос, не больше"),
    o("road_fights") + "_desc": (
        "After this many fights the rest of the way is quiet.",
        "После стольких боёв остаток пути проходит спокойно."),
    o("road_sneak"): ("Chance to pass unseen (%)", "Шанс пройти незамеченными (%)"),
    o("road_sneak") + "_desc": (
        "Base chance to pass each squad unseen. The rescuer's rank, night and fog or rain add up to 25 % each.",
        "Базовый шанс пройти мимо каждого отряда незамеченными. Ранг спасителя, ночь и туман или дождь добавляют до 25 % каждый."),
    o("road_sneak_max"): ("Highest chance to pass unseen (%)", "Максимальный шанс пройти незамеченными (%)"),
    o("road_sneak_max") + "_desc": (
        "The chance with all bonuses never goes above this. 0 = every squad attacks.",
        "Шанс со всеми бонусами не поднимается выше этого. 0 = нападает каждый отряд."),

    M + "hdr_savior": ("Where your rescuer is", "Где находится спаситель"),
    o("kneel_dist"): ("Kneeling distance (m)", "Расстояние на коленях (м)"),
    o("kneel_dist") + "_desc": (
        "How far from your eyes your rescuer kneels when he reaches you. Lower = closer. He kneels elsewhere near you "
        "if that spot is blocked. Applies from the next rescue.",
        "На каком расстоянии от ваших глаз спаситель встаёт на колено, добежав до вас. Меньше = ближе. Если это место "
        "занято, он встаёт на колено рядом. Действует со следующего спасения."),
    o("wake_dist"): ("Waiting distance after waking (m)", "Расстояние при пробуждении (м)"),
    o("wake_dist") + "_desc": (
        "How far in front of you your rescuer stands when you wake up. Without free ground there he stands to the "
        "side. Not for a quick revival: he stays where he knelt.",
        "На каком расстоянии перед вами стоит спаситель, когда вы приходите в себя. Если там нет места, он встаёт "
        "сбоку. Не для быстрого спасения: тогда он остаётся там, где стоял на колене."),

    M + "hdr_wake": ("After waking", "После пробуждения"),
    o("wake_health"): ("Health after waking (%)", "Здоровье после пробуждения (%)"),
    o("wake_health") + "_desc": (
        "Your main health when you wake up after a rescue or a quick revival.",
        "Ваше основное здоровье, когда вы приходите в себя после спасения или быстрого спасения."),
    o("limb_health"): ("Health of hurt limbs (%)", "Здоровье раненых частей тела (%)"),
    o("limb_health") + "_desc": (
        "With Body Health System: health after waking of the body parts hurt by the hit that knocked you down (at "
        "least 1 point, rounded up). A head or torso at 0 always counts as hurt.",
        "С Body Health System: здоровье после пробуждения тех частей тела, в которые пришлось свалившее вас попадание "
        "(не меньше 1 очка, округление вверх). Голова или торс с нулевым "
        "здоровьем всегда считаются ранеными."),
    o("limb_bone"): ("Hurt limb = the bone hit", "Раненая часть = место попадания"),
    o("limb_bone") + "_desc": (
        "With Body Health System: BHS sometimes moves a hit on an arm or leg to the torso or another limb at random. "
        "On: for the hit that knocked you down, the body part really hit counts as hurt, and the part BHS damaged "
        "instead gets those points back after waking. Normal hits are not changed. "
        "No effect when the installer option \"Full limb fix\" is installed (it already stops BHS from moving any hit).",
        "С Body Health System: BHS иногда случайно переносит попадание в руку или ногу на торс или другую часть тела. "
        "Вкл.: для свалившего вас попадания ранена та часть, куда попали на самом деле, а часть, которую BHS ранила "
        "вместо неё, получает эти очки обратно после пробуждения. Обычные попадания не меняются. "
        "Не действует, если в установщике выбрана опция \"Full limb fix\" (она уже не даёт BHS переносить попадания)."),
    o("limb_other"): ("Health of other limbs (%)", "Здоровье остальных частей тела (%)"),
    o("limb_other") + "_desc": (
        "With Body Health System: how much of the health they had at the knockdown all other body parts keep (rounded up). "
        "100 = unchanged. Temporary health from medicine is always lost.",
        "С Body Health System: какую долю здоровья, которое было в момент нокаута, сохраняют остальные части тела "
        "(округление вверх). 100 = без изменений. Временное здоровье от лекарств всегда пропадает."),

    o("dark"): ("Knockdown darkness (%)", "Затемнение в нокауте (%)"),
    o("dark") + "_desc": (
        "How dark the screen gets when you slowly blink while lying on the ground, and how much it darkens while the time on the ground runs out. 100 = closed eyes are fully black, 0 = no darkening (the blur stays). Applies from the next knockdown.",
        "Насколько темнеет экран, когда вы медленно моргаете, лёжа на земле, и насколько он темнеет, пока истекает время на земле. 100 = закрытые глаза дают полную темноту, 0 = без затемнения (размытие остаётся). Действует со следующего нокаута."),
    o("pale"): ("Pale screen while down (%)", "Бледный экран без сознания (%)"),
    o("pale") + "_desc": (
        "How much the colours fade toward gray while you are down. 0 = normal colours, 100 = black and white.",
        "Насколько тускнеют цвета, пока вы без сознания. 0 = обычные цвета, 100 = чёрно-белое изображение."),
    o("black_time"): ("Black screen (s)", "Чёрный экран (с)"),
    o("black_time") + "_desc": (
        "How long the screen stays fully black after you were carried (or after the blackout, if you are not "
        "carried), before you wake up.",
        "Сколько секунд экран остаётся полностью чёрным после переноса (или после потери сознания, если вас не "
        "несут), прежде чем вы очнётесь."),
    o("msg_time"): ("Message time (s)", "Время сообщения (с)"),
    o("msg_time") + "_desc": (
        "How long the message after waking up stays on screen: where you were carried, how long it took, the medicine "
        "used and where your things are.",
        "Сколько секунд висит на экране сообщение после пробуждения: куда вас донесли, сколько это заняло, какое "
        "лекарство потрачено и где ваши вещи."),
    o("news_hide"): ("Hide news after waking (s)", "Скрыть новости после пробуждения (с)"),
    o("news_hide") + "_desc": (
        "Keeps the news and task messages hidden for this long after you wake up, so the pile of task updates from "
        "the carry runs out unseen. They stay in the PDA. 0 = off.",
        "Скрывает новости и сообщения о заданиях на это время после пробуждения, чтобы гора обновлений заданий после "
        "переноса прошла незаметно. В КПК они остаются. 0 = выкл."),
    o("quiet_zones"): ("Quiet anomalies while down", "Тихие аномалии, пока вы без сознания"),
    o("quiet_zones") + "_desc": (
        "While you lie knocked down, the anomalies within 30 m stop bursting and sparking at you (they still do no "
        "damage either way); their idle glow stays visible, their idle sound and light go off. Meanwhile they don't "
        "fire at NPCs and mutants either. Takes effect at the next knockdown. EXPERIMENTAL: off by default; enable it "
        "only if you allowed the rescue from anomalies (tab Causes, Anomalies, option 'Can be rescued').",
        "Пока вы лежите без сознания, аномалии в радиусе 30 м не срабатывают и не искрят (урона они не наносят в "
        "любом случае); их обычное свечение остаётся видно, а звук и свет пропадают. В это время они не "
        "срабатывают и на NPC и мутантов. Действует со следующего падения. ЭКСПЕРИМЕНТАЛЬНО: по умолчанию выключено; "
        "включайте, только если разрешили спасение от аномалий (вкладка Причины, Аномалии, пункт 'Возможно спасение')."),
    o("zones_reset"): ("Switch anomalies back on", "Снова включить аномалии"),
    o("zones_reset") + "_desc": (
        "Switches on again the anomalies on this level that the mod switched off while you were down, if any stayed "
        "off (normally this happens by itself). Anomalies that other mods switch off are not touched. Before removing "
        "the mod: press it on the level where you were last knocked down, save, then remove the mod. Not while you are down.",
        "Снова включает аномалии на этом уровне, которые мод выключил, пока вы были без сознания, если какие-то "
        "остались выключенными (обычно это происходит само). Аномалии, выключенные другими модами, не затрагиваются. "
        "Перед удалением мода: нажмите на уровне, где вы последний раз падали, сохранитесь, затем удалите мод. Не "
        "работает, пока вы без сознания."),
    o("death_black"): ("Black screen on death", "Чёрный экран при смерти"),
    o("death_black") + "_desc": (
        "When you die for real, the screen goes black and silent. Off: you keep seeing and hearing the world. A death "
        "after you have already blacked out (your rescuers were killed, you did not survive the carry) stays black. "
        "The game's own first-person death may still darken the screen slowly.",
        "Когда вы погибаете по-настоящему, экран становится чёрным, а звук пропадает. Выкл.: вы продолжаете видеть и "
        "слышать мир. Если вы уже потеряли сознание (спасатели погибли, вы не пережили дорогу), экран остаётся чёрным. "
        "Собственная смерть от первого лица в игре всё равно может медленно затемнять экран."),
    o("death_reason"): ("Show why you died", "Показать причину смерти"),
    o("death_reason") + "_desc": (
        "When you die for real, a line in the middle of the screen tells why there was no rescue: nobody came, your "
        "rescuers were killed, you did not survive the way, and so on.",
        "Когда вы погибаете по-настоящему, строка посреди экрана объясняет, почему спасения не было: никто не пришёл, "
        "спасатели погибли, вы не пережили дорогу и так далее."),
    o("hide_game_over"): ('Hide "GAME OVER"', 'Скрыть "GAME OVER"'),
    o("hide_game_over") + "_desc": (
        "Removes the big red title of the death screen; the reason of your death is shown in its place. Takes effect "
        "after restarting the game.",
        "Убирает большую красную надпись экрана смерти; вместо неё показывается причина смерти. Действует после "
        "перезапуска игры."),
    o("hide_continue"): ('Hide "Press Space to continue"', 'Скрыть "Нажмите пробел, чтобы продолжить"'),
    o("hide_continue") + "_desc": (
        "Removes the blinking line at the bottom of the death screen. Space still continues. Takes effect after "
        "restarting the game.",
        "Убирает мигающую строку внизу экрана смерти. Пробел по-прежнему работает. Действует после перезапуска игры."),

    # ---------------------------------------------------------------- items
    M + "desc_items": (
        "After a rescue, the things you don't keep stay in a backpack where you went down, marked on the map. Items in slots and quest items are always kept. A quick revival on the spot leaves nothing behind.",
        "После спасения вещи, которые вы не оставляете при себе, остаются в рюкзаке там, где вы упали; он отмечен на карте. Вещи в слотах и квестовые предметы всегда остаются при вас. При быстром спасении на месте ничего не остаётся."),
    o("items"): ("Leave items in a backpack", "Оставлять вещи в рюкзаке"),
    o("items") + "_desc": (
        "On: after a rescue, everything you don't keep (see below) goes into a backpack stash where you went down. Off: you keep everything.",
        "Вкл.: после спасения всё, что вы не оставляете при себе (см. ниже), попадает в рюкзак-тайник там, где вы упали. Выкл.: всё остаётся при вас."),
    o("keep_list"): ("Keep vanilla stash list items", "Оставлять предметы из списка тайника"),
    o("keep_list") + "_desc": (
        "Keep the items the game never puts into a placed backpack: PDA, flashlight, bolts, decoder and similar (the game's stash keep list, other mods can add to it).",
        "Оставлять предметы, которые игра никогда не кладёт в установленный рюкзак: КПК, фонарик, болты, декодер и подобное (список тайника игры, другие моды могут его дополнять)."),
    o("keep_meds"): ("Keep meds", "Оставлять медикаменты"),
    o("keep_meds") + "_desc": ("Keep medical items: medkits, bandages, pills, injectors.",
                               "Оставлять медицинские предметы: аптечки, бинты, таблетки, инъекторы."),
    o("keep_food"): ("Keep food and drinks", "Оставлять еду и напитки"),
    o("keep_food") + "_desc": ("Keep food, drinks and cooked mutant meat.",
                               "Оставлять еду, напитки и приготовленное мясо мутантов."),
    o("keep_ammo"): ("Keep ammo for your guns", "Оставлять патроны к оружию"),
    o("keep_ammo") + "_desc": ("Keep the ammo that fits the weapons in your weapon slots. Other ammo goes into the backpack.",
                               "Оставлять патроны, подходящие к оружию в ваших слотах. Остальные патроны попадают в рюкзак."),
    o("keep_belt"): ("Keep belt artefacts", "Оставлять артефакты на поясе"),
    o("keep_belt") + "_desc": ("Keep the artefacts and items on your belt.",
                               "Оставлять артефакты и предметы на поясе."),
    o("keep_mags"): ("Keep carried magazines", "Оставлять носимые магазины"),
    o("keep_mags") + "_desc": ("Mags Redux / Mags Reloaded only: keep the magazines in your loadout. Without such a mod this does nothing.",
                               "Только с Mags Redux / Mags Reloaded: оставлять магазины из вашей разгрузки. Без такого мода ни на что не влияет."),

    # ---------------------------------------------------------------- stash (1.1.0)
    M + "tab_stash": ("Stash", "Тайник"),
    M + "desc_stash": (
        "Items left in the backpack after a rescue wear out while it lies there: weapons, outfits, helmets, weapon and armor parts, artefacts, and devices lose charge. Food, ammo, meds and items without a condition bar never change. Wet places, water and soil under the backpack and anomalies nearby speed it up, a roof slows it down.",
        "Вещи, оставшиеся в рюкзаке после спасения, портятся, пока он лежит: оружие, броня, шлемы, детали оружия и брони, артефакты, а устройства теряют заряд. Еда, патроны, медикаменты и вещи без шкалы состояния не меняются. Сырые места, вода и земля под рюкзаком и аномалии рядом ускоряют порчу, крыша замедляет."),
    M + "hdr_decay": ("Decay", "Порча вещей"),
    o("decay"): ("Items decay in the stash", "Вещи портятся в тайнике"),
    o("decay") + "_desc": (
        "On: items in your rescue backpack lose condition over time. Worked out when you open the backpack, so it costs nothing while it lies there.",
        "Вкл.: вещи в рюкзаке после спасения со временем теряют состояние. Рассчитывается, когда вы открываете рюкзак, поэтому, пока он лежит, ничего не тратится."),
    o("decay_rate"): ("Decay per day (%)", "Порча за сутки (%)"),
    o("decay_rate") + "_desc": (
        "Condition an item loses per game day in an ordinary place. 2 % = about 14 % in a week. The place, the ground and anomalies nearby change it.",
        "Сколько состояния вещь теряет за игровые сутки в обычном месте. 2 % = около 14 % за неделю. Место, поверхность и аномалии рядом меняют это значение."),
    o("decay_floor"): ("Lowest condition (%)", "Наименьшее состояние (%)"),
    o("decay_floor") + "_desc": (
        "Decay never takes an item below this. An item that is already lower stays as it is.",
        "Порча никогда не опускает вещь ниже этого значения. Вещь, которая уже ниже, остаётся как есть."),
    o("decay_grace"): ("No decay for the first (game hours)", "Без порчи первые (игровые часы)"),
    o("decay_grace") + "_desc": (
        "Game hours after the rescue during which nothing decays, so a quick trip back costs nothing.",
        "Игровые часы после спасения, когда ничего не портится, чтобы быстрое возвращение ничего не стоило."),
    o("em_loss"): ("Loss per emission (%)", "Потеря за Выброс (%)"),
    o("em_loss") + "_desc": (
        "Condition every decaying item loses for each emission or psi storm that passes while the stash lies on the surface.",
        "Сколько состояния теряет каждая портящаяся вещь за каждый Выброс или пси-шторм, пока тайник лежит на поверхности."),
    o("em_device"): ("Extra charge loss per emission (%)", "Доп. потеря заряда за Выброс (%)"),
    o("em_device") + "_desc": (
        "Devices lose this much more charge for each emission or psi storm.",
        "Устройства теряют столько заряда дополнительно за каждый Выброс или пси-шторм."),
    M + "hdr_beacon": ("Stash beacon", "Маячок тайника"),
    o("beacon_carry_hours"): ("Beacon battery life while carried (game hours)", "Заряд маячка в рюкзаке (игровых часов)"),
    o("beacon_carry_hours") + "_desc": (
        "How long a full stash beacon lasts while you carry it. You get a PDA message when its charge falls below 50 % and "
        "below 20 %. Recharge it by dragging a battery onto it. 0 = it never drains while carried.",
        "Сколько игровых часов полный маячок тайника работает, пока вы носите его с собой. При заряде ниже 50 % и ниже 20 % "
        "приходит сообщение на КПК. Зарядите его, перетащив на него батарейку. 0 = в рюкзаке не разряжается."),
    o("beacon_trade_chance"): ("Traders stock a beacon (%)", "Торговцы продают маячок (%)"),
    o("beacon_trade_chance") + "_desc": (
        "Chance that a technician or a general trader has one stash beacon for sale after each restock. 0 = never "
        "(it can still be crafted in a workshop).",
        "Шанс, что у техника или обычного торговца после пополнения товара будет один маячок тайника. 0 = никогда "
        "(его всё равно можно собрать в мастерской)."),
    o("beacon_hours"): ("Beacon battery life when stolen (game hours)", "Заряд маячка после кражи (игровых часов)"),
    o("beacon_hours") + "_desc": (
        "How long a full beacon keeps sending after someone steals your stash. It shows the thief on your PDA map until "
        "its charge falls to 5 %. A half-charged beacon sends half as long. 0 = it never runs down.",
        "Сколько игровых часов полный маячок передаёт сигнал после кражи тайника. Он показывает вора на карте КПК, пока "
        "заряд не упадёт до 5 %. Наполовину заряженный маячок работает вдвое меньше. 0 = не разряжается."),
    M + "hdr_theft": ("Theft", "Кража"),
    o("theft"): ("Stalkers steal stashes", "Сталкеры крадут тайники"),
    o("theft") + "_desc": (
        "A backpack left where you were knocked out can be taken by a stalker who passes by while you are far away. "
        "Without a stash beacon in it there is no trace. With a charged beacon you see the thief on your PDA map. "
        "A friendly or neutral thief sells it back when you talk to him; kill him and the backpack lies at his body.",
        "Рюкзак, оставленный там, где вас вырубили, может забрать проходящий мимо сталкер, пока вы далеко. Без маячка "
        "тайника следов не останется. С заряженным маячком вы увидите вора на карте КПК. Дружественный или нейтральный "
        "вор продаст рюкзак обратно, если с ним заговорить; убейте его, и рюкзак останется у тела."),
    o("theft_chance"): ("Theft chance per day (%)", "Шанс кражи за сутки (%)"),
    o("theft_chance") + "_desc": (
        "Chance per game day that a stash lying on the ground is stolen, if a stalker squad is within 200 m of it. "
        "Checked once per game hour. 0 = never stolen.",
        "Шанс за игровые сутки, что тайник на земле украдут, если в 200 м от него есть отряд сталкеров. "
        "Проверяется раз в игровой час. 0 = не крадут."),
    o("theft_grace"): ("Safe time before theft (game hours)", "Время до первой кражи (игровых часов)"),
    o("theft_grace") + "_desc": (
        "For this many game hours after you were rescued, nobody steals the stash.",
        "Столько игровых часов после спасения тайник никто не тронет."),
    o("theft_savior"): ("Unpaid savior steals it (% per day)", "Неоплаченный спаситель крадёт (% в сутки)"),
    o("theft_savior") + "_desc": (
        "If you refused to pay your savior, or your debt to him ran out, he knows where your backpack lies and may take it "
        "as his fee, from any distance. Chance per game day, checked once per game hour while he is away from you. "
        "0 = never.",
        "Если вы отказались платить спасителю или не вернули долг вовремя, он знает, где лежит ваш рюкзак, и может "
        "забрать его в уплату, откуда угодно. Шанс за игровые сутки, проверяется раз в игровой час, пока он далеко от "
        "вас. 0 = никогда."),
    M + "hdr_buyback": ("Buying it back", "Выкуп рюкзака"),
    o("buy_nobeacon"): ("Buy back without a beacon", "Выкуп без маячка"),
    o("buy_nobeacon") + "_desc": (
        "A friendly or neutral thief offers your backpack back when you talk to him. On: also when no beacon led you to "
        "him and you met him by chance. Off: only while a beacon in the backpack is sending.",
        "Дружественный или нейтральный вор предлагает вернуть рюкзак, когда вы с ним заговорите. Вкл.: даже если вас "
        "привёл не маячок, а случай. Выкл.: только пока маячок в рюкзаке передаёт сигнал."),
    o("buy_greed"): ("Thief's price (% of the value)", "Цена вора (% от стоимости)"),
    o("buy_greed") + "_desc": (
        "What a thief asks for your backpack, as a share of what its contents are worth (worn items count by their "
        "condition). Low goodwill with his faction raises it by up to a quarter, high goodwill lowers it as much.",
        "Сколько вор просит за рюкзак, в процентах от стоимости вещей в нём (изношенные вещи считаются по состоянию). "
        "Низкое отношение его группировки поднимает цену до четверти, высокое настолько же снижает."),
    o("buy_savior_extra"): ("Savior's surcharge (%)", "Надбавка спасителя (%)"),
    o("buy_savior_extra") + "_desc": (
        "A savior who took your backpack because you did not pay asks the sum you owed him plus this much.",
        "Спаситель, забравший рюкзак за неуплату, просит сумму, которую вы ему не отдали, плюс столько процентов."),
    o("buy_bargain_cut"): ("Bargain: price cut (%)", "Торг: скидка (%)"),
    o("buy_bargain_cut") + "_desc": (
        "How much a successful bargain takes off the price. You can bargain once; it works more often the higher your "
        "rank is over his and the better his faction likes you. A failed bargain raises the price by 10 %.",
        "Насколько удачный торг снижает цену. Торговаться можно один раз; это удаётся чаще, чем выше ваш ранг по "
        "сравнению с его рангом и чем лучше к вам относится его группировка. Неудачный торг поднимает цену на 10 %."),
    o("buy_threat_cut"): ("Threat: price cut (%)", "Угроза: скидка (%)"),
    o("buy_threat_cut") + "_desc": (
        "How much a successful threat takes off the price. You can threaten once; it works more often the higher your "
        "rank is over his and the less his faction likes you. A failed threat raises the price by 25 %.",
        "Насколько удачная угроза снижает цену. Угрожать можно один раз; это удаётся чаще, чем выше ваш ранг по "
        "сравнению с его рангом и чем хуже к вам относится его группировка. Неудачная угроза поднимает цену на 25 %."),
    o("buy_threat_hostile"): ("Threat: neutral turns hostile (%)", "Угроза: нейтрал становится врагом (%)"),
    o("buy_threat_hostile") + "_desc": (
        "Chance that a neutral thief turns on you after a failed threat. Then you can only get the backpack by killing "
        "him. Friendly thieves and your savior never do.",
        "Шанс, что нейтральный вор после неудачной угрозы станет вам врагом. Тогда рюкзак можно вернуть, только убив "
        "его. Дружественные воры и ваш спаситель так не делают."),
}

MCM[o("cause_psy_field")] = ("Can be rescued: psychic fields", "Возможно спасение: пси-поля")
MCM[o("cause_psy_field") + "_desc"] = (
    "Losing your mind inside a psychic field. This switch alone decides for the fields; the survival chance and the quick "
    "revival are those of psy damage. Off = such a death is always final.",
    "Разум не выдержал внутри пси-поля. Для полей решает только этот переключатель; шанс выжить и быстрое спасение те же, "
    "что у пси-урона. Выкл. = такая смерть всегда окончательна.")

for _c in CAUSES:
    t_en, t_ru, w_en, w_ru = CAUSE_TEXT[_c]
    MCM[M + "hdr_cause_" + _c] = (t_en, t_ru)
    MCM[o("cause_" + _c)] = ("Can be rescued", "Возможно спасение")
    MCM[o("cause_" + _c) + "_desc"] = (w_en + " Off = a death from this cause is always final.",
                                       w_ru + " Выкл. = смерть от этой причины всегда окончательна.")
    MCM[o("survive_" + _c)] = ("Survival chance (%)", "Шанс выжить (%)")
    MCM[o("survive_" + _c) + "_desc"] = (
        "Chance to survive a rescue from this cause. Rolled when it is known where you are carried: medicine for the "
        "cause adds its bonus (max 100 %), a long carry lowers it (Rescue tab). A failed roll is a real death.",
        "Шанс пережить спасение при этой причине. Бросок делается, когда известно, куда вас несут: лекарство от "
        "причины добавляет бонус (не выше 100 %), долгая дорога снижает шанс (вкладка \"Спасение\"). Неудачный бросок "
        "означает настоящую смерть.")
    MCM[o("quick_" + _c)] = ("Quick revival on the spot", "Быстрое спасение на месте")
    MCM[o("quick_" + _c) + "_desc"] = (
        "Allows a quick revival where you fell (no carry, no backpack) if you or your rescuer has medicine for this "
        "cause. Rolled against the survival chance, lower the later the rescuer reaches you (Rescue tab).",
        "Разрешает быстрое спасение там, где вы упали (без переноса и без рюкзака), если у вас или спасателя есть "
        "лекарство от этой причины. Бросок против шанса выжить, тем ниже, чем позже спасатель до вас добежал "
        "(вкладка \"Спасение\").")


# 1.2.0: Sleep Place Editor (was the separate addon "Revival System - Sleep Place Editor" 1.0.0), MCM tab "Sleep
# places" with its own row of tabs, paths revival_system/places/<tab>/<option> (revival_system_editor.script).
# Option strings: ui_mcm_revival_system_places_<page>_<option>, or ui_mcm_<hint> for the per-map rows.
P = "ui_mcm_revival_system_places_"
PS = "st_revival_system_places_"
PLST = "revival_system_places_new_faction_lst_"

FACTIONS = {
    "auto": ("Auto: whoever lives there", "Авто: кто там живёт"),
    "none": ("Nobody: a safe spot", "Никто: безопасное место"),
    "stalker": ("Loners", "Одиночки"),
    "dolg": ("Duty", "Долг"),
    "freedom": ("Freedom", "Свобода"),
    "csky": ("Clear Sky", "Чистое Небо"),
    "ecolog": ("Ecologists", "Экологи"),
    "killer": ("Mercenaries", "Наёмники"),
    "army": ("Military", "Военные"),
    "bandit": ("Bandits", "Бандиты"),
    "monolith": ("Monolith", "Монолит"),
    "renegade": ("Renegades", "Ренегаты"),
    "greh": ("Sin", "Грех"),
    "isg": ("UNISG", "УНИСГ"),
}

PLACES = {
    M + "tab_places": ("Sleep places", "Места сна"),
    P + "new_tab": ("Add and share", "Добавить и поделиться"),
    P + "new_hdr": ("New sleep place", "Новое место сна"),
    P + "new_desc": (
        "Stand where the rescued player should wake up, look the way they should face, type a name, choose who owns "
        "the place and press the button. Each map with sleep places has its own tab here, where you can go to a "
        "place, set its wake-up point or remove it. Places are saved at once, for all your playthroughs.",
        "Встаньте там, где спасённый игрок должен очнуться, посмотрите туда, куда он должен смотреть, введите название, "
        "выберите, чьё это место, и нажмите кнопку. У каждой карты с местами сна здесь своя вкладка: там можно перейти "
        "к месту, задать его точку пробуждения или убрать его. Места сохраняются сразу, для всех ваших прохождений."),
    P + "new_name": ("Name", "Название"),
    P + "new_name_desc": (
        "Shown in this menu and in the message after waking up. Empty: \"Sleep place\" with a number.",
        "Показывается в этом меню и в сообщении после пробуждения. Пусто: \"Место сна\" с номером."),
    P + "new_faction": ("Owner", "Владелец"),
    P + "new_faction_desc": (
        "Auto: checked at the time of the rescue, the factions of the squads living within 60 m own the place; if "
        "nobody lives there it counts as a safe spot. A fixed faction: the place is used only while that faction is "
        "not hostile to you and to your rescuer. In every case nobody hostile and no mutants may live there.",
        "Авто: при спасении место принадлежит группировкам отрядов, живущих в радиусе 60 м; если там никто не живёт, "
        "это безопасное место. Конкретная группировка: место используется, только пока она не враждебна вам и вашему "
        "спасателю. В любом случае там не должны жить враги и мутанты."),
    P + "new_add": ("Add sleep place here", "Добавить место сна здесь"),
    P + "new_add_desc": (
        "Adds a sleep place at your position, facing where you look, on this map.",
        "Добавляет место сна в вашей позиции на этой карте, с направлением вашего взгляда."),
    P + "share_hdr": ("Share your list", "Поделиться списком"),
    P + "share_desc": (
        "Your list: %s. Export writes it as a small mod to %s<name>. Zip that folder and share it: others install it "
        "with Mod Organizer like any mod (they only need Revival System). A player's own list always wins over "
        "installed lists.",
        "Ваш список: %s. Экспорт записывает его как небольшой мод в %s<имя>. Запакуйте эту папку и поделитесь: "
        "другие ставят её через Mod Organizer как обычный мод (нужна только Система спасения). Собственный список "
        "игрока всегда важнее установленных."),
    P + "new_export_name": ("Export name", "Имя для экспорта"),
    P + "new_export_name_desc": (
        "Name of the exported mod folder and file. Letters, digits and _ only.",
        "Имя папки и файла экспортированного мода. Только латинские буквы, цифры и _."),
    P + "new_export": ("Export my list", "Экспортировать мой список"),
    P + "new_export_desc": (
        "Writes your sleep places (added, changed, switched off) and your map tab names as a small mod.",
        "Записывает ваши места сна (добавленные, изменённые, выключенные) и ваши названия вкладок карт как небольшой мод."),
    P + "new_reload": ("Reload lists from files", "Перечитать списки из файлов"),
    P + "new_reload_desc": (
        "Reads your list file again, after you edited it by hand or replaced it with someone else's.",
        "Заново читает файл вашего списка, если вы изменили его вручную или заменили чужим."),

    P + "tab_name": ("Tab name", "Название вкладки"),
    P + "tab_name_desc": (
        "How this map's tab is named in this menu. Type the name and press \"Rename tab\". Clear it to get the game's "
        "own name back.",
        "Как вкладка этой карты называется в этом меню. Введите название и нажмите \"Переименовать вкладку\". Сотрите, "
        "чтобы вернуть название из игры."),
    P + "rename": ("Rename tab", "Переименовать вкладку"),
    P + "rename_desc": ("Saves the tab name typed above.", "Сохраняет введённое выше название вкладки."),
    P + "btn_go": ("Go there", "Перейти туда"),
    P + "btn_go_desc": (
        "Closes the menu and teleports you to this place (to its wake-up point if it has one), changing map if needed.",
        "Закрывает меню и переносит вас к этому месту (в его точку пробуждения, если она есть), со сменой карты, если нужно."),
    P + "btn_set": ("Set wake-up point here", "Точка пробуждения здесь"),
    P + "btn_set_desc": (
        "Makes the spot where you stand, and the way you look, this place's wake-up point. You must be on its map.",
        "Делает место, где вы стоите, и направление взгляда точкой пробуждения этого места. Нужно быть на его карте."),
    P + "btn_off": ("Don't use this place", "Не использовать это место"),
    P + "btn_off_desc": ("Rescuers no longer carry anyone here. You can switch it back on.",
                         "Спасатели больше не несут сюда. Можно включить обратно."),
    P + "btn_on": ("Use this place again", "Снова использовать это место"),
    P + "btn_on_desc": ("Rescuers can carry you here again.", "Спасатели снова могут нести вас сюда."),
    P + "btn_delete": ("Delete this place", "Удалить это место"),
    P + "btn_delete_desc": ("Deletes the place you added, at once and without asking.",
                            "Удаляет добавленное вами место, сразу и без вопроса."),
    P + "btn_reset": ("Back to default", "Вернуть по умолчанию"),
    P + "btn_reset_desc": ("Forgets your changes to this built-in place (wake-up point, switched off).",
                           "Забывает ваши изменения этого встроенного места (точка пробуждения, выключение)."),

    PS + "missing": ("The sleep place list could not be loaded (see the game log, tag [RevivalSystem]).",
                     "Не удалось загрузить список мест сна (см. лог игры, метка [RevivalSystem])."),
    PS + "need_game": ("Load a save to add places or to go to them.",
                       "Загрузите сохранение, чтобы добавлять места или переходить к ним."),
    PS + "busy": ("Not now: a rescue is running.", "Не сейчас: идёт спасение."),
    PS + "default_name": ("Sleep place %d", "Место сна %d"),
    PS + "added": ("Sleep place \"%s\" added on %s.", "Место сна \"%s\" добавлено: %s."),
    PS + "point_set": ("Wake-up point set: %.1f, %.1f, %.1f.", "Точка пробуждения задана: %.1f, %.1f, %.1f."),
    PS + "wrong_map": ("Go to %s first: the wake-up point must be on the place's map.",
                       "Сначала перейдите на карту %s: точка пробуждения должна быть на карте этого места."),
    PS + "not_here": ("This place is not in your game.", "Этого места нет в вашей игре."),
    PS + "write_fail": ("Could not write %s.", "Не удалось записать %s."),
    PS + "exported": ("Exported to %s", "Экспортировано в %s"),
    PS + "saved": ("Saved.", "Сохранено."),
    PS + "reloaded": ("Lists read again.", "Списки прочитаны заново."),
    PS + "empty": ("No sleep places on this map any more.", "На этой карте больше нет мест сна."),
    PS + "map_need_game": ("Load a save to see and edit the sleep places of this map.",
                           "Загрузите сохранение, чтобы увидеть и изменить места сна этой карты."),
    PS + "state_off": ("(not used)", "(не используется)"),
    PS + "state_changed": ("(changed by you)", "(изменено вами)"),
    PS + "row": ("Map: %s.  Owner: %s.  %s", "Карта: %s.  Владелец: %s.  %s"),
    PS + "point_exact": ("Wake-up point: %.1f, %.1f, %.1f.", "Точка пробуждения: %.1f, %.1f, %.1f."),
    PS + "point_zone": ("No wake-up point yet (sleep zone at %.1f, %.1f, %.1f).",
                        "Точки пробуждения ещё нет (зона сна в %.1f, %.1f, %.1f)."),
}
for _k, _v in FACTIONS.items():
    PLACES[PLST + _k] = _v
    PLACES[PS + "f_" + _k] = _v
for _k, _v in PLACES.items():
    assert _k not in MCM, _k
    MCM[_k] = _v

GAME = {
    # what exactly put the player down (0.7.1, aft.why of the core); %s = the killer
    # the mutant's name starts the Russian line (capital letter in the names below); _f = feminine names
    "st_revival_system_talk_why_mutant": ("A %s tore you up, there wasn't much left to save.", "%s тебя подрал, ещё немного, и спасать было бы некого."),
    "st_revival_system_talk_why_mutant_f": ("A %s tore you up, there wasn't much left to save.", "%s тебя подрала, ещё немного, и спасать было бы некого."),
    "st_revival_system_talk_why_burn": ("You walked into a fire anomaly. Burns all over.", "Тебя накрыла огненная аномалия. Ожоги по всему телу."),
    "st_revival_system_talk_why_shock": ("You walked into an electric anomaly. Your heart had almost stopped.", "Тебя ударило электрической аномалией. Сердце почти встало."),
    "st_revival_system_talk_why_acid": ("An acid anomaly caught you. Chemical burns all over.", "Тебя зацепила химическая аномалия. Ожоги по всему телу."),
    "st_revival_system_talk_why_gravity": ("A gravity anomaly threw you around. A wonder your bones are whole.", "Тебя помяло гравитационной аномалией. Чудо, что кости целы."),
    "st_revival_system_talk_why_psy": ("A psy anomaly got into your head.", "Пси-аномалия ударила тебе по голове."),
    "st_revival_system_talk_why_thirst": ("You collapsed from thirst. Pack more water.", "Тебя свалило от жажды. Бери с собой больше воды."),
    "st_revival_system_mutant_psysucker": ("psysucker", "Псисос"),
    "st_revival_system_mutant_bloodsucker": ("bloodsucker", "Кровосос"),
    "st_revival_system_mutant_pseudodog": ("pseudodog", "Псевдособака"),
    "st_revival_system_mutant_psy_dog": ("psy dog", "Пси-собака"),
    "st_revival_system_mutant_dog": ("blind dog", "Слепой пёс"),
    "st_revival_system_mutant_rat": ("rat", "Крыса"),
    "st_revival_system_mutant_tushkano": ("tushkano", "Тушкан"),
    "st_revival_system_mutant_zombie": ("zombie", "Зомби"),
    "st_revival_system_mutant_cat": ("cat", "Кот"),
    "st_revival_system_mutant_flesh": ("flesh", "Плоть"),
    "st_revival_system_mutant_boar": ("boar", "Кабан"),
    "st_revival_system_mutant_fracture": ("fracture", "Излом"),
    "st_revival_system_mutant_snork": ("snork", "Снорк"),
    "st_revival_system_mutant_poltergeist": ("poltergeist", "Полтергейст"),
    "st_revival_system_mutant_burer": ("burer", "Бюрер"),
    "st_revival_system_mutant_controller": ("controller", "Контролёр"),
    "st_revival_system_mutant_chimera": ("chimera", "Химера"),
    "st_revival_system_mutant_gigant": ("pseudogiant", "Псевдогигант"),
    "st_revival_system_mutant_karlik": ("dwarf", "Карлик"),
    "st_revival_system_mutant_lurker": ("lurker", "Луркер"),
    "st_revival_system_no_save_talk": ("You can't save until your rescuer has talked to you.",
                                       "Нельзя сохраниться, пока спаситель с вами не поговорил."),
    # the savior's dialog (revival_system_dialog.script, 0.7.0); no word that depends on the player's or NPC's gender
    "st_revival_system_talk_hello": ("Awake at last.", "Наконец-то в сознании."),
    "st_revival_system_talk_cause_stalker": ("Somebody put you down hard, I thought you were done for.",
                                             "Уложили тебя крепко, казалось, уже всё."),
    "st_revival_system_talk_cause_mutant": ("A mutant tore you up, there wasn't much left to save.",
                                            "Мутант тебя подрал, ещё немного, и спасать было бы некого."),
    "st_revival_system_talk_cause_explosion": ("The blast knocked you flat, it's a wonder you still have your legs.",
                                               "Взрывом тебя уложило, чудо, что ноги на месте."),
    "st_revival_system_talk_cause_anomaly": ("An anomaly caught you. Few get a second chance after that.",
                                             "Тебя зацепило аномалией. После такого мало кто встаёт."),
    "st_revival_system_talk_cause_fall": ("You fell badly. Watch your step next time.",
                                          "Падение вышло скверное. В следующий раз смотри под ноги."),
    "st_revival_system_talk_cause_radiation": ("You had soaked up more rads than a man can take.",
                                               "Радиации в тебе было больше, чем человек выдержит."),
    "st_revival_system_talk_cause_psy": ("Your head was gone, you just lay there staring.",
                                         "С головой у тебя было совсем плохо: лежишь и смотришь в никуда."),
    "st_revival_system_talk_cause_bleeding": ("You were bleeding out, there was blood everywhere.",
                                              "Ещё минута, и конец: кровь была повсюду."),
    "st_revival_system_talk_cause_hunger": ("You collapsed from hunger. Pack more food.",
                                            "Тебя свалило от голода. Бери с собой больше еды."),
    "st_revival_system_talk_cause_other": ("No idea what happened to you, but you were barely breathing.",
                                           "Не знаю, что с тобой было, но дыхания уже почти не было."),
    "st_revival_system_talk_killed": ("We had to deal with some people on the way to you: %s.",
                                      "По пути к тебе пришлось кое с кем разобраться: %s."),
    "st_revival_system_talk_more": ("%s and %s more", "%s и ещё %s"),
    "st_revival_system_talk_mutants": ("Mutants killed: %s.", "Мутантов положили: %s."),
    "st_revival_system_talk_carried": ("Then we carried you here: %s. It took %s h %s min.",
                                       "Потом донесли тебя сюда: %s. В пути были %s ч %s мин."),
    "st_revival_system_talk_thanks": ("Thank you. I won't forget it.", "Спасибо. Я этого не забуду."),
    "st_revival_system_talk_ask": ("Thank you. What do you want for it?", "Спасибо. Что с меня?"),
    "st_revival_system_talk_price": ("Nothing is free in the Zone. %s RU and we are even.",
                                     "В Зоне ничего не бывает даром. %s руб., и мы в расчёте."),
    "st_revival_system_talk_price_friend": ("We are friends, so I'm not asking for much. %s RU for the medicine, the ammo and the trouble.",
                                            "Мы друзья, лишнего не прошу. %s руб. за лекарства, патроны и хлопоты."),
    "st_revival_system_talk_pay": ("Here you are. [Pay %s RU]", "Вот, держи. [Заплатить %s руб.]"),
    # quick revival (0.9.11, Expand): story and thanks, no payment
    "st_revival_system_talk_quick": ("We got you back on your feet right here. You were lucky.",
                                     "На ноги тебя поставили прямо здесь. Повезло тебе."),
    "st_revival_system_talk_quick_meds": ("We got you back on your feet right here, it took this: %s. You were lucky.",
                                          "На ноги тебя поставили прямо здесь, ушло вот это: %s. Повезло тебе."),
    # the debt costs more by goodwill with his faction (0.9.11, Expand); %s = debt sum, surcharge in %
    "st_revival_system_talk_price_debt": ("If you want to pay later, it's %s RU, %s % more: your word doesn't count for much with my people.",
                                          "Если в долг, то %s руб., на %s % больше: твоё слово у наших пока мало стоит."),
    "st_revival_system_talk_price_debt_none": ("If you are short, pay later, same sum: your word is good with my people.",
                                               "Если сейчас нечем, отдашь потом столько же: твоему слову у наших верят."),
    "st_revival_system_talk_debt_sum": ("I'll pay you later. [Take on the debt: %s RU]", "Заплачу позже. [Остаться в долгу: %s руб.]"),
    "st_revival_system_talk_deadline_more": ("Fine, %s RU then. You have %s d %s h to find me. After that everyone will know what your word is worth.",
                                             "Ладно, значит, %s руб. У тебя %s дн. %s ч, чтобы меня найти. Потом все узнают, чего стоит твоё слово."),
    "st_revival_system_talk_refuse": ("I won't pay. [Refuse, goodwill drops]", "Платить не буду. [Отказаться, отношение ухудшится]"),
    "st_revival_system_talk_paid": ("All correct. Nice doing business with you.", "Всё верно. Приятно иметь с тобой дело."),
    "st_revival_system_talk_deadline": ("Fine, your word is enough. You have %s d %s h to find me. After that everyone will know what your word is worth.",
                                        "Ладно, верю на слово. У тебя %s дн. %s ч, чтобы меня найти. Потом все узнают, чего стоит твоё слово."),
    "st_revival_system_talk_angry": ("So that's your thanks. Next time lie there and wait for someone else. My people will hear about this.",
                                     "Вот, значит, твоя благодарность. В следующий раз жди кого-нибудь другого. Наши об этом узнают."),
    "st_revival_system_talk_bye": ("Take care.", "Бывай."),
    "st_revival_system_debt": ("Debt for your rescue", "Долг за спасение"),
    "st_revival_system_debt_title": ("Debt: %s RU to %s", "Долг: %s руб., кому: %s"),
    "st_revival_system_debt_descr": ("You owe your rescuer. Find %s and pay %s RU. Time left: %s d %s h. If you don't pay in time, you lose goodwill with the faction.",
                                     "Вы в долгу за спасение. Кому: %s. Найдите спасителя и заплатите %s руб. Осталось: %s дн. %s ч. Если не заплатить в срок, отношение группировки к вам ухудшится."),
    "st_revival_system_debt_cancelled": ("Your debt to %s is cancelled.", "Ваш долг отменён (%s)."),
    "st_revival_system_debt_void": ("%s is gone. You don't owe anything any more.", "%s: погиб или исчез. Вы больше ничего не должны."),
    "st_revival_system_debt_enemy": ("%s is your enemy now. You don't owe anything any more.", "%s: теперь это ваш враг. Вы больше ничего не должны."),
    "st_revival_system_debt_late": ("The time to pay your debt is over: %s.", "Срок отдачи долга вышел: %s."),
    "st_revival_system_debt_auto": ("You left without settling up. You owe %s: %s RU.", "Вы не рассчитались за спасение. Ваш долг, %s: %s руб."),
    "st_revival_system_debt_text": ("There you are. You still owe me %s RU. You have %s d %s h left.",
                                    "А, это ты. За тобой ещё %s руб. Осталось %s дн. %s ч."),
    "st_revival_system_debt_later": ("I don't have it yet.", "Пока нечем."),
    "st_revival_system_debt_paid": ("Good. We are even.", "Вот и хорошо. Мы в расчёте."),
    "st_revival_system_debt_wait": ("Then don't take too long.", "Тогда не затягивай."),
    "st_revival_system_place_rad_sleep_room": ("Radar. Shelter", "Радар. Укрытие"),
    "st_revival_system_no_save": ("You can't save while you are unconscious.",
                                  "Нельзя сохраниться, пока вы без сознания."),
    "st_revival_system_debug_fail_nobody": ("Revival System test: nobody nearby can rescue you.",
                                            "Тест Системы спасения: рядом нет никого, кто мог бы вас спасти."),
    "st_revival_system_debug_fail_disabled": ("Revival System test: rescues are switched off in MCM.",
                                              "Тест Системы спасения: спасение выключено в MCM."),
    "st_revival_system_debug_fail_artefact": ("Revival System test: you wear an artefact that revives you itself.",
                                              "Тест Системы спасения: на вас артефакт, который воскрешает сам."),
    "st_revival_system_debug_fail_event": ("Revival System test: death by an emission or a psi storm is never rescued.",
                                           "Тест Системы спасения: гибель от Выброса или пси-шторма не спасается."),
    "st_revival_system_debug_fail_cause": ("Revival System test: this cause of death is switched off in MCM.",
                                           "Тест Системы спасения: эта причина смерти выключена в MCM."),
    "st_revival_system_debug_fail_life": ("Revival System test: last Ironman life, no rescue.",
                                          "Тест Системы спасения: последняя жизнь Ironman, спасения нет."),
    "st_revival_system_debug_fail_error": ("Revival System test: the knockdown failed to start (see the log).",
                                           "Тест Системы спасения: падение не удалось начать (см. лог)."),
    "st_revival_system_debug_lives": ("Spare Ironman lives: %s.", "Запасных жизней Ironman: %s."),
    "st_revival_system_debug_report": ("Cause: %s. Rescuers: %s, enemies: %s. Savior: %s.",
                                       "Причина: %s. Спасателей: %s, врагов: %s. Спаситель: %s."),
    "st_revival_system_debug_fight": ("Fight: %s. Enemies killed: %s, rescuers lost: %s.",
                                      "Бой: %s. Убито врагов: %s, погибло спасателей: %s."),
    "st_revival_system_debug_lost": ("Revival System test: the rescue failed (%s). You would be dead now; the test lets you live.",
                                     "Тест Системы спасения: спасение не удалось (%s). Сейчас вы были бы мертвы; тест оставляет вас в живых."),
    "st_revival_system_fight_none": ("no enemies", "врагов нет"),
    "st_revival_system_fight_won": ("won", "выигран"),
    "st_revival_system_fight_lost": ("lost, all rescuers dead", "проигран, все спасатели погибли"),
    "st_revival_system_fight_wounded": ("won, but every rescuer left is wounded", "выигран, но все уцелевшие спасатели ранены"),
    "st_revival_system_fight_luck": ("won, but you did not survive the way (survival roll)",
                                     "выигран, но вы не пережили дорогу (бросок выживания)"),
    "st_revival_system_fight_alone": ("nobody came", "никто не пришёл"),
    "st_revival_system_fight_exposed": ("your disguise was seen through and nobody was left to protect you",
                                        "вашу маскировку раскрыли, и защитить вас было некому"),
    # what a stalker who doesn't help says (2.1.0, revival_system_refuse.script): the words of the recordings, from NPC Subtitles
    "st_revival_system_refuse_1": ('Whoa, whoa, what have we got here?', 'Опа-опа, и чё у нас тут?'),
    "st_revival_system_refuse_2": ("Let's have a feel, it's no use to stiffs anymore.", 'Ща пощупаем, жмурам-то оно уже всё без мазы.'),
    "st_revival_system_refuse_3": ("The stiff's a kind man. The stiff's going to share with me now, right?", 'А жмур он добрый. Жмур сейчас со мной поделится, да?'),
    "st_revival_system_refuse_4": ("Let's have a feel. It's no use to stiffs anymore.", 'Ща пощупаем. Жмурикам-то оно всё уже без мазы.'),
    "st_revival_system_refuse_5": ('Well, rest in peace.', 'Ну покойся с миром.'),
    "st_revival_system_refuse_6": ('May you rest easy, dude.', 'Земля тебе пухом, чувак.'),
    "st_revival_system_refuse_7": ("Just relax, we'll all end up there.", 'Ты расслабься, все там будем.'),
    "st_revival_system_refuse_8": ("Here's squat for you.", 'А вот тебе шиш.'),
    "st_revival_system_refuse_9": ('Anyone order the last rites?', 'Отходную не заказывали?'),
    "st_revival_system_refuse_10": ("You really want to live, don't you?", 'Жить-то как охота, верно?'),
    "st_revival_system_refuse_11": ("Let's see what riches you've got.", 'Поглядим, чем ты богатый.'),
    "st_revival_system_refuse_12": ("Let's check what you've got there.", 'Проверим, что там у тебя.'),
    "st_revival_system_refuse_13": ('What, had a rough time, eh?', 'Что, не сладко пришлось, да?'),
    "st_revival_system_refuse_14": ("Right, let's have a look.", 'Так, сейчас поглядим.'),
    "st_revival_system_refuse_15": ("Don't be upset, dude. I'll just see what you've got in your pockets.", 'Не расстраивайся, чувак. Гляну вот только, что там у тебя по карманам.'),
    "st_revival_system_refuse_16": ('No hard feelings, man. May the Zone rest lightly on you.', 'Не обессудь, мэн. Зона тебе пухом.'),
    "st_revival_system_refuse_17": ("Nah, you've got bad karma. That's for sure.", 'Не, плохая у тебя карма. Это точно.'),
    "st_revival_system_refuse_18": ("Yeah, too bad, that's fate.", 'Да, беда, такая уж судьба.'),
    "st_revival_system_refuse_19": ('And there goes another one.', 'Вот ещё одного нет.'),
    "st_revival_system_refuse_20": ("Let's see what we've got here.", 'Посмотрим, что тут у нас.'),
    "st_revival_system_refuse_21": ("Maybe there's something useful.", 'Может, найдётся что полезное.'),
    "st_revival_system_refuse_22": ("Let's see what the zone gives us.", 'Посмотрим, что нам даст Зона.'),
    "st_revival_system_refuse_23": ("Your luck's run out, boy!", 'Допрыгался ты, парень!'),
    "st_revival_system_refuse_24": ("Let's see what you are carrying.", 'Посмотрим, что ты носишь.'),
    "st_revival_system_refuse_25": ('Alright, time to dig through this.', 'Так, пора в этом порыться.'),
    "st_revival_system_refuse_26": ("Let's see if this was worth the trouble.", 'Посмотрим, стоило ли возиться.'),
    "st_revival_system_refuse_27": ("Let's have a look!", 'А ну-ка глянем!'),
    "st_revival_system_refuse_28": ('Right, stiff, time for your inspection!', 'Так, жмурик, к осмотру!'),
    "st_revival_system_refuse_29": ('So, my good man, what riches have we got here?', 'Так, уважаемый, чем мы там богаты?'),
    "st_revival_system_refuse_30": ('What the hell do I need you for?', 'На кой хрен ты мне сдался?'),
    "st_revival_system_refuse_31": ("What does he have? Let's see.", 'Что у него есть? Глянем.'),
    "st_revival_system_refuse_32": ("I hope I'll get some good stuff.", 'Надеюсь, попадётся что-то стоящее.'),
    "st_revival_system_refuse_33": ('Hehehe, too bad. His stuff is mine now.', 'Хе-хе-хе, не повезло. Теперь его добро моё.'),
    "st_revival_system_refuse_34": ("Let's see what's in his backpack.", 'Посмотрим, что у него в рюкзаке.'),
    "st_revival_system_refuse_35": ("Let's check what he was carrying.", 'Проверим, что он тащил.'),
    "st_revival_system_refuse_36": ('Heh, only the strongest survive, pal.', 'Хе, выживает сильнейший, приятель.'),
    "st_revival_system_refuse_37": ("Let's see what's inside!", 'Посмотрим, что внутри!'),
    "st_revival_system_refuse_38": ('Time to check his inventory!', 'Пора проверить его карманы!'),
    "st_revival_system_refuse_39": ("Let's see what we got.", 'Посмотрим, что у нас.'),
    "st_revival_system_refuse_40": ("Time to see if it's worth it.", 'Посмотрим, стоит ли того.'),
    "st_revival_system_refuse_41": ("Let's see what's useful.", 'Посмотрим, что пригодится.'),
    "st_revival_system_refuse_42": ('Time to loot.', 'Время мародёрить.'),
    "st_revival_system_refuse_43": ("I'm checking for anything valuable.", 'Ищу что-нибудь ценное.'),
    "st_revival_system_refuse_44": ("Let's see about trophies.", 'Сейчас глянем насчет трофеев.'),
    "st_revival_system_refuse_45": ("I wonder what this one's got under his coat.", 'Интересно, что у этого за пазухой.'),
    "st_revival_system_refuse_46": ("Well, well, let's see.", 'Так-так, сейчас глянем.'),
    "st_revival_system_refuse_47": ('What, your luck ran out?', 'Что, допрыгался?'),
    "st_revival_system_refuse_48": ("I can't help you.", 'Ничем помочь не могу.'),
    "st_revival_system_refuse_49": ('Gear. For the living servants of the Monolith.', 'Снаряжение. Живым слугам Монолита.'),
    "st_revival_system_refuse_50": ('The departed have no need of it, he who remains shall take it.', 'Ушедшим непотребно, возьмет остающийся.'),
    "st_revival_system_refuse_51": ('"Not every thing\'s limit is near," said the Monolith.', '«Предел не всякой вещи близок», — сказал Монолит.'),
    "st_revival_system_refuse_52": ('No sense letting good stuff go to waste, I reckon.', 'Нечего добру пропадать, я так мыслю.'),
    "st_revival_system_refuse_53": ('All right, man, what you got there?', 'Так, мужик, чего ж там у тебя?'),
    "st_revival_system_refuse_54": ("Sorry, but it's no use to you anymore.", 'Извиняй, конечно, но тебе оно всё уже без пользы.'),
    "st_revival_system_refuse_55": ("I'm sorry, but it's no use to you anymore.", 'Извиняй, конечно, но тебе оно уже без пользы.'),
    "st_revival_system_refuse_none": ("No. I'm staying out of this.", "Нет. Я в это не полезу."),
    # why a real death had no rescue (MCM "Show why you died", 0.6.11)
    "st_revival_system_death_alone": ("Nobody found you in time.", "Никто не нашёл вас вовремя."),
    "st_revival_system_death_refused": ("%s left you to die.", "%s бросил вас умирать."),
    "st_revival_system_death_lost": ("Your rescuers were killed.", "Ваши спасатели погибли."),
    "st_revival_system_death_wounded": ("Your rescuers were too badly wounded to help.", "Ваши спасатели были слишком тяжело ранены, чтобы помочь."),
    "st_revival_system_death_finished": ("Your rescuers were killed, and the enemy finished you off.",
                                         "Ваши спасатели погибли, и враг вас добил."),
    "st_revival_system_death_mutant": ("Your rescuers were killed, and a mutant got to you.",
                                       "Ваши спасатели погибли, и до вас добрался мутант."),
    "st_revival_system_death_alone_finished": ("Nobody came to help, and the enemy finished you off.",
                                               "На помощь никто не пришёл, и враг вас добил."),
    "st_revival_system_death_alone_mutant": ("Nobody came to help, and a mutant got to you.",
                                             "На помощь никто не пришёл, и до вас добрался мутант."),
    "st_revival_system_zones_no_game": ("Load a game first.", "Сначала загрузите игру."),
    "st_revival_system_zones_busy": ("Not while you are down.", "Не сейчас: вы без сознания."),
    "st_revival_system_zones_done": (
        "Anomalies switched back on: %d. Still waiting (other levels, or too far away): %d.",
        "Снова включено аномалий: %d. Ещё ждут (на других уровнях или слишком далеко): %d."),
    "st_revival_system_road_title": ("%s is carrying you: %s", "%s несёт вас: %s"),
    "st_revival_system_road_title_none": ("You are being carried: %s", "Вас несут: %s"),
    "st_revival_system_road_start": ("You are lifted and carried away.", "Вас поднимают и несут прочь."),
    "st_revival_system_road_sneak": ("Enemies nearby. The rescuers slip past unseen.", "Рядом враги. Спасатели проходят незамеченными."),
    "st_revival_system_road_sneak_mutants": ("Mutants nearby. The rescuers slip past unseen.", "Рядом мутанты. Спасатели проходят незамеченными."),
    "st_revival_system_road_ambush": ("Ambush! Enemies open fire.", "Засада! Враги открывают огонь."),
    "st_revival_system_road_ambush_mutants": ("Mutants attack!", "Нападают мутанты!"),
    "st_revival_system_road_won": ("The attack is beaten off.", "Нападение отбито."),
    "st_revival_system_road_won_loss": ("The attack is beaten off, but not everyone survived it.", "Нападение отбито, но пережили его не все."),
    "st_revival_system_road_gone": ("The attackers are gone.", "Нападавшие ушли."),
    "st_revival_system_road_lost": ("Your rescuers are dead.", "Ваши спасатели погибли."),
    "st_revival_system_road_note_1": ("The rescuers stop to catch their breath.", "Спасатели останавливаются перевести дух."),
    "st_revival_system_road_note_2": ("Dogs bark somewhere far off.", "Где-то вдалеке лают собаки."),
    "st_revival_system_road_note_3": ("A detector crackles. They go around.", "Трещит детектор. Они идут в обход."),
    "st_revival_system_road_note_4": ("Shots in the distance, then silence.", "Выстрелы вдали, потом тишина."),
    "st_revival_system_road_note_5": ("Someone checks that you are still breathing.", "Кто-то проверяет, дышите ли вы."),
    "st_revival_system_road_note_6": ("The bandage holds.", "Повязка держится."),
    "st_revival_system_road_note_7": ("The wind rises. They pick up the pace.", "Поднимается ветер. Они ускоряют шаг."),
    "st_revival_system_road_note_8": ("A bolt flies ahead. The way is clear.", "Вперёд летит болт. Путь свободен."),
    "st_revival_system_road_bar_way": ("Distance covered", "Пройденный путь"),
    "st_revival_system_road_bar_life": ("Condition", "Состояние"),
    "st_revival_system_road_cond_1": ("Your pulse is getting weaker.", "Пульс слабеет."),
    "st_revival_system_road_cond_2": ("You are losing a lot of blood. They hurry.", "Вы теряете много крови. Они спешат."),
    "st_revival_system_road_cond_3": ("You barely breathe.", "Вы едва дышите."),
    "st_revival_system_road_cond_fade": ("Someone cannot find your pulse.", "Кто-то не может нащупать ваш пульс."),
    "st_revival_system_road_cond_dead": ("Your heart has stopped. They could not save you.", "Ваше сердце остановилось. Вас не смогли спасти."),
    "st_revival_system_fight_road": ("won, but the rescuers were killed in an ambush on the way", "выигран, но спасатели погибли в засаде по дороге"),
    "st_revival_system_death_road": ("Your rescuers were killed in an ambush on the way.", "Ваши спасатели погибли в засаде по дороге."),
    "st_revival_system_death_luck": ("You died while being carried to a safe place.",
                                     "Вы умерли, пока вас несли в безопасное место."),
    "st_revival_system_fight_gave_up": ("you gave up", "вы сдались"),
    "st_revival_system_give_up_hold": ("Hold %s to give up", "Удерживайте %s, чтобы сдаться"),
    "st_revival_system_give_up_press": ("Press %s to give up", "Нажмите %s, чтобы сдаться"),
    "st_revival_system_give_up_mcm": ("Hold the give-up key (Revival System MCM) to give up",
                                      "Удерживайте клавишу \"Сдаться\" (MCM Системы спасения), чтобы сдаться"),
    "st_revival_system_death_gave_up": ("You gave up.", "Вы сдались."),
    "st_revival_system_death_exposed": ("Your disguise was seen through, and nobody was left to protect you.",
                                        "Вашу маскировку раскрыли, и защитить вас было некому."),
    "st_revival_system_death_nobody": ("Nobody came to rescue you.", "Никто не пришёл вам на помощь."),
    "st_revival_system_death_cause": ("Your injuries were too severe to be rescued.",
                                      "Ваши раны были слишком тяжёлыми, чтобы вас спасти."),
    # cause switched off in MCM, one line per cause (0.6.20, Expand; thirst 0.6.22); the line above stays as the fallback
    "st_revival_system_death_cause_stalker": ("You were killed by a stalker.", "Вас убил сталкер."),
    "st_revival_system_death_cause_mutant": ("You were killed by a mutant.", "Вас убил мутант."),
    "st_revival_system_death_cause_explosion": ("You died in an explosion.", "Вы погибли от взрыва."),
    "st_revival_system_death_cause_anomaly": ("You died of burns.", "Вы погибли от ожогов."),
    "st_revival_system_death_cause_fall": ("You died from a fall.", "Вы разбились при падении."),
    "st_revival_system_death_cause_radiation": ("You died of radiation sickness.", "Вы погибли от лучевой болезни."),
    "st_revival_system_death_cause_psy": ("Your mind gave out.", "Ваш разум не выдержал."),
    "st_revival_system_death_cause_psy_field": ("Your mind gave out.", "Ваш разум не выдержал."),
    "st_revival_system_death_cause_bleeding": ("You bled to death.", "Вы истекли кровью."),
    "st_revival_system_death_cause_hunger": ("You starved to death.", "Вы умерли от голода."),
    "st_revival_system_death_cause_thirst": ("You died of thirst.", "Вы умерли от жажды."),
    "st_revival_system_death_cause_other": ("You died, and nobody could rescue you.",
                                            "Вы погибли, и никто не смог вас спасти."),
    "st_revival_system_death_event": ("You died in an emission.", "Вы погибли во время Выброса."),
    "st_revival_system_death_event_psi": ("You died in a psi storm.", "Вы погибли во время пси-шторма."),
    "st_revival_system_death_sleep": ("You died in your sleep.", "Вы погибли во сне."),  # 1.7.7
    "st_revival_system_death_life": ("Your luck ran out.", "Удача от вас отвернулась."),
    "st_revival_system_death_head": ("You took a fatal wound to the head.", "Вы получили смертельное ранение в голову."),
    "st_revival_system_death_head_shot": ("You got shot in the head.", "Вы получили пулю в голову."),  # bullet, 0.6.23
    # a death the mod didn't try to rescue (rescues off in MCM, revive artefact on the belt), 0.6.18
    "st_revival_system_death_other": ("You died.", "Вы погибли."),
    # stash beacon (1.1.0, revival_system_beacon.script, items_revival_system.ltx)
    "st_revival_system_beacon": ("Stash beacon", "Маячок тайника"),
    "st_revival_system_beacon_descr": (
        "A small radio transmitter in a rugged case. If you are knocked out and rescued while carrying it, it stays in the "
        "backpack with your things. Should someone steal that backpack, the beacon shows where he is on your PDA map, as long "
        "as it has charge. It slowly drains while you carry it. Drag a battery onto it to recharge it.",
        "Небольшой радиопередатчик в прочном корпусе. Если вас вырубят и спасут, пока он у вас, он останется в рюкзаке вместе "
        "с вашими вещами. Если кто-то украдёт этот рюкзак, маячок покажет на карте КПК, где вор, пока у маячка есть заряд. "
        "Пока вы носите его с собой, он медленно разряжается. Перетащите на него батарейку, чтобы зарядить."),
    "st_revival_system_beacon_low50": ("Stash beacon: battery below 50 %.", "Маячок тайника: заряд ниже 50 %."),
    "st_revival_system_beacon_low20": ("Stash beacon: battery below 20 %. Recharge it soon.",
                                       "Маячок тайника: заряд ниже 20 %. Скоро нужно зарядить."),
    # theft (1.1.0, revival_system_theft.script)
    "st_revival_system_beacon_moving": (
        "The beacon in your stash is moving: someone took your backpack. The thief is marked on your PDA map.",
        "Маячок в вашем тайнике движется: кто-то забрал рюкзак. Вор отмечен на карте КПК."),
    "st_revival_system_beacon_lost": ("The beacon in your stolen backpack has gone silent: its battery is empty.",
                                      "Маячок в украденном рюкзаке замолчал: батарея села."),
    "st_revival_system_beacon_stopped": ("The beacon in your backpack has stopped moving. It is marked on your PDA map.",
                                         "Маячок в вашем рюкзаке больше не движется. Он отмечен на карте КПК."),
    "st_revival_system_stash_stolen": ("Your stolen backpack (beacon signal)", "Ваш украденный рюкзак (сигнал маячка)"),
    "st_revival_system_stash_gone_title": ("Backpack", "Рюкзак"),
    "st_revival_system_stash_gone": ("Your backpack is gone. Someone must have taken it.",
                                     "Вашего рюкзака здесь нет. Похоже, его кто-то забрал."),
    # buy-back (1.1.0, revival_system_buyback.script); %s = price in RU
    "st_revival_system_buy_open": ("What are you staring at? Found myself a backpack, finders keepers.",
                                   "Чего уставился? Нашёл себе рюкзачок, что упало, то пропало."),
    "st_revival_system_buy_open_savior": (
        "Well, look who it is. You didn't pay for your life, so I took my fee myself: your backpack.",
        "Гляди-ка, кто пришёл. За свою жизнь ты не заплатил, так что плату я взял сам: твой рюкзак."),
    "st_revival_system_buy_mine": ("That backpack is mine. I want it back.", "Этот рюкзак мой. Верни его."),
    "st_revival_system_buy_price": ("Yours, huh? Fine, you can have it back for %s RU. Not a coupon less.",
                                    "Твой, значит? Ладно, получишь обратно за %s RU. Ни купоном меньше."),
    "st_revival_system_buy_price_savior": ("Pay what you owe and a bit for my trouble: %s RU, and it's yours again.",
                                           "Отдай долг и немного сверху за беспокойство: %s RU, и рюкзак снова твой."),
    "st_revival_system_buy_pay": ("Here, %s RU. Give it back.", "Держи, %s RU. Возвращай."),
    "st_revival_system_buy_bargain": ("That's too much. Let's talk about the price. [Bargain]",
                                      "Многовато. Давай обсудим цену. [Торговаться]"),
    "st_revival_system_buy_bargain_ok": ("Alright, alright. %s RU, and that's my last word.",
                                         "Ладно, ладно. %s RU, и это моё последнее слово."),
    "st_revival_system_buy_bargain_fail": ("Haggling over your own stuff? Now it's %s RU.",
                                           "Торгуешься за своё же барахло? Теперь %s RU."),
    "st_revival_system_buy_threat": ("Give it back, or you'll regret ever touching it. [Threaten, goodwill drops]",
                                     "Верни по-хорошему, иначе пожалеешь, что тронул. [Угрожать, отношение ухудшится]"),
    "st_revival_system_buy_threat_ok": ("Easy, easy... %s RU, just so I don't walk off empty-handed.",
                                        "Тихо, тихо... %s RU, чтобы я хоть не с пустыми руками ушёл."),
    "st_revival_system_buy_threat_fail": ("You don't scare me. For that it's %s RU now.",
                                          "Ты меня не пугай. За такое теперь %s RU."),
    "st_revival_system_buy_threat_hostile": ("You're threatening me? Big mistake.",
                                             "Ты мне угрожаешь? Большая ошибка."),
    "st_revival_system_buy_fight": ("Then we'll settle it the hard way.", "Тогда решим по-плохому."),
    "st_revival_system_buy_later": ("Not now.", "Не сейчас."),
    "st_revival_system_buy_wait": ("Come back when you have the money. I won't hold it forever.",
                                   "Приходи, когда будут деньги. Вечно держать не стану."),
    "st_revival_system_buy_unavailable": ("I can't hand over the backpack. We have no deal.",
                                          "Не могу отдать рюкзак. Сделка отменяется."),
    "st_revival_system_buy_done": ("Pleasure doing business. It's on the ground, take it.",
                                   "Приятно иметь дело. Рюкзак на земле, забирай."),
    "st_revival_system_stash": ("Backpack: left where you were knocked out", "Рюкзак: оставлен там, где вы упали"),
    "st_revival_system_items_left": ("Some of your things are in a backpack where you went down. It is marked on the map.",
                                     "Часть ваших вещей осталась в рюкзаке там, где вы упали. Он отмечен на карте."),
    # strformat (_g.script) only fills %s: numbers go in as %s too
    "st_revival_system_carried": ("Your rescuers carried you to %s (%s h %s min).",
                                  "Спасатели донесли вас: %s (%s ч %s мин)."),
    "st_revival_system_carried_by": ("%s rescued you and carried you to %s (%s h %s min).",
                                     "Ваш спаситель: %s. Вас донесли: %s (%s ч %s мин)."),
    "st_revival_system_rescuer": ("You were rescued by %s.", "Ваш спаситель: %s."),
    "st_revival_system_quick": ("Patched up on the spot by %s (%s).",
                                "Вам оказали помощь на месте: %s (%s)."),
    "st_revival_system_meds_used": ("Medicine used: %s.", "Использовано лекарство: %s."),
    "st_revival_system_cause_stalker": ("killed by a stalker", "убит сталкером"),
    "st_revival_system_cause_mutant": ("killed by a mutant", "убит мутантом"),
    "st_revival_system_cause_explosion": ("explosion", "взрыв"),
    "st_revival_system_cause_anomaly": ("anomaly", "аномалия"),
    "st_revival_system_cause_fall": ("fall", "падение"),
    "st_revival_system_cause_radiation": ("radiation", "радиация"),
    "st_revival_system_cause_psy": ("psy damage", "пси-урон"),
    "st_revival_system_cause_bleeding": ("bleeding", "кровотечение"),
    "st_revival_system_cause_hunger": ("hunger or thirst", "голод или жажда"),
    "st_revival_system_cause_other": ("unknown", "неизвестно"),
}


def write(lang, name, table):
    idx = 0 if lang == "eng" else 1
    lines = ['<?xml version="1.0" encoding="windows-1251"?>',
             "<!-- Revival System %s by Expand. Generated by tools/strings.py, do not edit by hand. -->" % VERSION,
             "<string_table>"]
    for sid, texts in table.items():
        lines.append('\t<string id="%s">' % sid)
        lines.append("\t\t<text>%s</text>" % escape(texts[idx]))
        lines.append("\t</string>")
    lines.append("</string_table>")
    data = "\r\n".join(lines) + "\r\n"
    path = os.path.join(TEXT, lang, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data.encode("ascii" if lang == "eng" else "cp1251"))
    print(os.path.relpath(path, ROOT), len(table))


if __name__ == "__main__":
    for lang in ("eng", "rus"):
        write(lang, "ui_st_revival_system_mcm.xml", MCM)
        write(lang, "st_revival_system.xml", GAME)
