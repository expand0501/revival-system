"""Source of the eng / rus string files of Revival System.

Run from the mod folder:  python -I tools/strings.py
Writes src/gamedata/configs/text/{eng,rus}/*.xml (eng ASCII, rus Windows-1251, CRLF).
Edit the strings here, never the generated xml files.
"""
import os
from xml.sax.saxutils import escape

VERSION = "1.0.3"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(ROOT, "src", "gamedata", "configs", "text")

M = "ui_mcm_revival_system_"

# MCM tab of every option (option string id = ui_mcm_revival_system_<tab>_<option>, MCM path revival_system/<tab>/<option>)
CAUSES = ["stalker", "mutant", "explosion", "anomaly", "fall", "radiation", "psy", "bleeding", "hunger", "other"]
TAB = {}
for _o in ("enabled", "carry", "ironman_life", "debug", "debug_key", "give_up_key", "give_up_hold", "give_up_hint"):
    TAB[_o] = "main"
for _o in ("items", "keep_list", "keep_meds", "keep_food", "keep_ammo", "keep_belt", "keep_mags"):
    TAB[_o] = "items"
for _c in CAUSES:
    for _p in ("cause_", "fall_speed_", "survive_", "quick_"):
        TAB[_p + _c] = "causes"
TAB["head_death"] = "causes"
for _o in ("dark", "pale", "black_time", "msg_time", "news_hide", "death_reason", "hide_game_over", "hide_continue"):
    TAB[_o] = "screen"
for _o in ("pay_dialog", "talk_look", "pay_preset", "pay_price", "pay_goodwill", "pay_hours", "pay_interest", "pay_cancel"):
    TAB[_o] = "payment"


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
    o("pay_preset"): ("Payment preset", "Готовые настройки оплаты"),
    o("pay_preset") + "_desc": (
        "Fills the sliders below. Mild: half price, half goodwill loss, 7 days, debt surcharge up to 25 %. Normal: 100 %, 3 days, up to 50 %. Harsh: double price, double goodwill loss, 1 day, up to 100 %. Custom: changes nothing, set the sliders yourself.",
        "Заполняет ползунки ниже. Мягко: половина цены и потери отношения, 7 дней, наценка за долг до 25 %. Обычно: 100 %, 3 дня, до 50 %. Жёстко: двойная цена и потеря отношения, 1 день, до 100 %. Свои: ничего не меняет, задайте ползунки сами."),
    "revival_system_payment_pay_preset_lst_mild": ("Mild", "Мягко"),
    "revival_system_payment_pay_preset_lst_normal": ("Normal", "Обычно"),
    "revival_system_payment_pay_preset_lst_harsh": ("Harsh", "Жёстко"),
    "revival_system_payment_pay_preset_lst_custom": ("Custom", "Свои"),
    o("pay_price"): ("Price (%)", "Цена (%)"),
    o("pay_price") + "_desc": (
        "100 % = 3 000 RU from a friend or 6 000 RU from a neutral, plus 500 to 3 000 RU per enemy killed for you and 1 000 RU per 10 minutes of carrying. Good relations with the rescuer's faction lower it, bad ones raise it (by up to 25 %). At most 30 000 RU at 100 %.",
        "100 % = 3 000 руб. у друга или 6 000 руб. у нейтрала, плюс 500-3 000 руб. за каждого убитого ради вас врага и 1 000 руб. за каждые 10 минут переноса. Хорошие отношения с группировкой спасителя снижают цену, плохие повышают (до 25 %). Не больше 30 000 руб. при 100 %."),
    o("pay_goodwill"): ("Goodwill loss (%)", "Потеря отношения (%)"),
    o("pay_goodwill") + "_desc": (
        "Goodwill with the rescuer's faction you lose. 100 % = 200 for refusing to pay, 400 for a debt not paid in time. 0 = none.",
        "Насколько ухудшается отношение группировки спасителя. 100 % = 200 за отказ платить, 400 за долг, не отданный в срок. 0 = не ухудшается."),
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
        "save. Closes every debt task without goodwill loss. While it is on, rescuers still talk to you but don't ask for payment.",
        "Перед удалением мода: включите, нажмите \"Применить\", вернитесь в игру, дождитесь сообщений о долгах и "
        "сохранитесь. Закрывает все задания с долгами без потери репутации. Пока включено, спасатели заговаривают с вами, но не просят плату."),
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
        "be used. Add places and exact wake-up points with the Sleep Place Editor addon.",
        "Вкл.: после спасения вас несут к ближайшему месту сна, где сейчас не живёт никто враждебный вам или "
        "спасателям; на дорогу уходит игровое время. Путь на другие локации считается через переходы. База "
        "предпочитается тайному месту, которое лишь немного ближе (\"Предпочтение баз\", вкладка \"Спасение\"). Если есть лекарство от причины смерти, подходит любое место, "
        "в том числе тайные; без него только база. Выкл.: вы приходите в себя там, где упали; так же будет, если ни "
        "одно место не подходит. Места и точные точки пробуждения задаются аддоном Sleep Place Editor."),
    o("ironman_life"): ("Revival costs a life", "Спасение стоит жизни"),
    o("ironman_life") + "_desc": (
        "Ironman mode only: a rescue uses up one of your spare lives. On your last life you are never rescued.",
        "Только для режима Ironman: спасение тратит одну из запасных жизней. На последней жизни спасения нет."),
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
        "For each cause of death: whether you can be rescued, how fast you fall, your survival chance and whether a "
        "quick revival on the spot is allowed. Deaths caused by an emission or a psi storm are never rescued. A test "
        "knockdown uses the cause of the last hit.",
        "Для каждой причины смерти: возможно ли спасение, как быстро вы падаете, шанс выжить и разрешено ли быстрое "
        "спасение на месте. Гибель от Выброса или пси-шторма не спасается никогда. Тестовое падение берёт причину "
        "последнего попадания."),
    M + "hdr_head": ("Head wounds", "Ранения головы"),
    o("head_death"): ("Destroyed head = death", "Разрушенная голова = смерть"),
    o("head_death") + "_desc": (
        "With Body Health System: when your head health drops to 0 you die at once, without a rescue: the screen goes "
        "black and silent right away. Off: such a death can be rescued like any other.",
        "С Body Health System: когда здоровье головы падает до 0, вы погибаете сразу, без спасения: экран мгновенно "
        "чернеет и звук пропадает. Выключено: такую смерть можно спасти, как любую другую."),

    # ---------------------------------------------------------------- rescue
    M + "hdr_search": ("Who comes to help", "Кто приходит на помощь"),
    o("search_preset"): ("Search preset", "Готовые настройки поиска"),
    o("search_preset") + "_desc": (
        'Fills the search radius below. Close: 40 m. Normal: 60 m. Wide: 100 m. Max: 150 m. Custom: changes nothing, set the slider yourself.',
        'Заполняет радиус поиска ниже. Близко: 40 м. Обычно: 60 м. Широко: 100 м. Максимум: 150 м. Свои: ничего не меняет, задайте ползунок сами.'),
    "revival_system_rescue_search_preset_lst_close": ("Close", "Близко"),
    "revival_system_rescue_search_preset_lst_normal": ("Normal", "Обычно"),
    "revival_system_rescue_search_preset_lst_wide": ("Wide", "Широко"),
    "revival_system_rescue_search_preset_lst_max": ("Max", "Максимум"),
    "revival_system_rescue_search_preset_lst_custom": ("Custom", "Свои"),
    o("radius"): ("Search radius (m)", "Радиус поиска (м)"),
    o("radius") + "_desc": (
        "How far from you, in metres, rescuers and enemies are looked for while you are down. Larger = more help, but "
        "also more enemies. With \"Only if seen or heard\" rescuers are looked for up to 150 m and this radius counts "
        "for enemies only.",
        "На каком расстоянии от вас (в метрах) ищутся спасатели и враги, пока вы без сознания. Больше = больше помощи, "
        "но и больше врагов. При \"Только если видели или слышали\" спасатели ищутся до 150 м, а этот радиус "
        "действует только для врагов."),
    o("down_time"): ("Time on the ground (s)", "Время на земле (с)"),
    o("down_time") + "_desc": (
        'The longest time you lie on the ground before the blackout, the same for every knockdown. Rescuers must come within it, or you die. A real fight still going at the end is settled by calculation. If the fight ends sooner, your rescuer comes at once. From the fall to the end of this time every blink leaves the screen a bit darker and paler and the sounds a bit quieter, and the heartbeat slows down. The quick revival chance falls over this time.',
        'Наибольшее время, которое вы лежите на земле до потери сознания, одинаковое при каждом падении. Спасатели должны прийти за это время, иначе вы умираете. Настоящий бой, не закончившийся к этому моменту, решает расчёт. Если бой кончился раньше, спасатель идёт к вам сразу. От падения до конца этого времени после каждого моргания экран чуть темнее и бледнее, звуки чуть тише, а сердце бьётся всё медленнее. Шанс быстрого спасения падает за это время.'),
    o("always_down"): ("Always go down", "Всегда терять сознание"),
    o("always_down") + "_desc": (
        'On: you always go down and wait for rescuers to come into the search radius (with "Only if seen or heard": up to 150 m); if nobody comes within the time on the ground, you die. Off: with nobody near who can help, you simply die.',
        'Включено: вы всегда теряете сознание и ждёте, пока спасатели войдут в радиус поиска (с опцией "Только если видели или слышали": до 150 м); если никто не придёт за время на земле, вы умираете. Выключено: если рядом некому помочь, вы просто умираете.'),
    o("neutral_chance"): ("Neutral stalkers help (%)", "Помощь нейтралов (%)"),
    o("neutral_chance") + "_desc": (
        "Chance for each neutral stalker nearby to help you. Companions and friendly stalkers always help.",
        "Шанс, что каждый нейтральный сталкер рядом придёт на помощь. Спутники и дружественные сталкеры помогают всегда."),
    o("seen_heard"): ("Only if seen or heard", "Только если видели или слышали"),
    o("seen_heard") + "_desc": (
        "On: a stalker helps only if he noticed you: he saw or heard you from shortly before your fall on, or he comes "
        "within the notice radius. Uses the game's own memory, checked every second, so a short glimpse counts. Rescuers are "
        "then looked for up to 150 m. Companions always help.",
        "Вкл.: сталкер помогает, только если заметил вас: видел или слышал вас начиная с момента незадолго до падения, "
        "или подошёл ближе радиуса обнаружения. Используется память самой игры, проверка каждую секунду, так что короткий взгляд "
        "засчитывается. Спасатели тогда ищутся до 150 м. Спутники помогают всегда."),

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
    o("stall_time"): ("No hits time (s)", "Время без попаданий (с)"),
    o("stall_time") + "_desc": (
        'With "Settle a fight with no hits": how many seconds without a hit between rescuers and enemies end the real fight. Lower = shorter stand-offs, but a fight may be calculated while they are still looking for each other.',
        'При "Рассчитать бой без попаданий": сколько секунд без попаданий между спасателями и врагами завершают настоящий бой. Меньше = короче затишья, но бой может быть рассчитан, пока они ещё ищут друг друга.'),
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
        'After the fight your rescuer runs to you. If you or he has medicine for your cause of death (your inventory first; a companion uses his own, other rescuers have some half of the time), you can be revived on the spot: a roll against a chance that falls from the survival chance of the cause at your fall to the lowest quick revival chance at the end of the time on the ground, and stays there. The medicine is used up. Without medicine there is no quick revival and you are carried to a base.',
        'После боя спасатель бежит к вам. Если у вас или у него есть лекарство от причины смерти (сначала ищется у вас; спутник использует своё, у других спасателей оно есть в половине случаев), вас могут поднять на месте: бросок против шанса, который падает от шанса выжить для этой причины в момент падения до наименьшего шанса быстрого спасения к концу времени на земле и дальше не меняется. Лекарство тратится. Без лекарства быстрого спасения нет, и вас несут на базу.'),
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
        "instead gets those points back after waking. Normal hits are not changed.",
        "С Body Health System: BHS иногда случайно переносит попадание в руку или ногу на торс или другую часть тела. "
        "Вкл.: для свалившего вас попадания ранена та часть, куда попали на самом деле, а часть, которую BHS ранила "
        "вместо неё, получает эти очки обратно после пробуждения. Обычные попадания не меняются."),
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
}

for _c in CAUSES:
    t_en, t_ru, w_en, w_ru = CAUSE_TEXT[_c]
    MCM[M + "hdr_cause_" + _c] = (t_en, t_ru)
    MCM[o("cause_" + _c)] = ("Can be rescued", "Возможно спасение")
    MCM[o("cause_" + _c) + "_desc"] = (w_en + " Off = a death from this cause is always final.",
                                       w_ru + " Выкл. = смерть от этой причины всегда окончательна.")
    MCM[o("fall_speed_" + _c)] = ("Fall speed (%)", "Скорость падения (%)")
    MCM[o("fall_speed_" + _c) + "_desc"] = (
        "How fast you collapse to the ground. 100 % = normal speed, lower = slower, higher = faster.",
        "Как быстро вы падаете на землю. 100 % = обычная скорость, меньше = медленнее, больше = быстрее.")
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
    # why a real death had no rescue (MCM "Show why you died", 0.6.11)
    "st_revival_system_death_alone": ("Nobody found you in time.", "Никто не нашёл вас вовремя."),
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
    "st_revival_system_death_cause_bleeding": ("You bled to death.", "Вы истекли кровью."),
    "st_revival_system_death_cause_hunger": ("You starved to death.", "Вы умерли от голода."),
    "st_revival_system_death_cause_thirst": ("You died of thirst.", "Вы умерли от жажды."),
    "st_revival_system_death_cause_other": ("You died, and nobody could rescue you.",
                                            "Вы погибли, и никто не смог вас спасти."),
    "st_revival_system_death_event": ("You died in an emission.", "Вы погибли во время Выброса."),
    "st_revival_system_death_event_psi": ("You died in a psi storm.", "Вы погибли во время пси-шторма."),
    "st_revival_system_death_life": ("Your luck ran out.", "Удача от вас отвернулась."),
    "st_revival_system_death_head": ("You took a fatal wound to the head.", "Вы получили смертельное ранение в голову."),
    "st_revival_system_death_head_shot": ("You got shot in the head.", "Вы получили пулю в голову."),  # bullet, 0.6.23
    # a death the mod didn't try to rescue (rescues off in MCM, revive artefact on the belt), 0.6.18
    "st_revival_system_death_other": ("You died.", "Вы погибли."),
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
