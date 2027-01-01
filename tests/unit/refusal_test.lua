-- 2.1.0: the player's own faction helps more often, and who doesn't help says so (handoff of 2027-01-01, Expand).
local T = require("harness")
local here = debug.getinfo(1, "S").source:match("^@(.*[\\/])") or ""
local S = dofile(here .. "setup_mod.lua")
local ENEMY = 2

-- files: { [file] = length } present in the game; voice: the NPC's folder
local function world(mcm, files)
	local w = S.new{ mcm = mcm }
	local function full(f) return (files or {})[f] end
	w.G.getFS = function() return { exist = function(_, _, f) return full(f:gsub("%.ogg$", "")) and true or nil end } end
	w.G.sound_object = function(f) return { length = function() return full(f) end } end
	w.shown = {}
	w.G.revival_system_hud.show_line = function(text, ms) w.shown[#w.shown + 1] = { text = text, ms = ms } end
	return w
end
local function man(w, comm, x, voice)
	local n = w:stalker{ at = { x, 0, 0 }, community = comm }
	local e = w:e(n)
	e.played = {}
	local f = e.fake
	f.sound_prefix = function() return "characters_voice\\human\\" .. (voice or "none") .. "\\" end
	f.add_sound = function(_, base) e.base = base return e.count or 1 end
	f.play_sound = function(_, _, _, _, _, _, at) e.played[#e.played + 1] = e.base .. at end
	f.set_sound_mask = function() end
	f.remove_sound = function() end
	return n, e
end
local function opts(w, comm, neutral, preset, custom)
	w:actor().character_community = nil
	w:e(0).fake.character_community = function() return "actor_" .. comm end
	local cfg = w:core("cfg")
	cfg.neutral_chance, cfg.balance, cfg.custom_balance = neutral, preset, custom or false
	return w.G.revival_system_rescue.rescue_opts(0)
end

T.test("own chance: preset values, everyone else always, never below strangers", function()
	local w = world()
	local function c(comm, n, p) return opts(w, comm, n, p).own_chance end
	T.eq(c("bandit", 50, "normal"), 55) T.eq(c("bandit", 35, "hard"), 40) T.eq(c("renegade", 75, "easy"), 75)
	T.eq(c("killer", 50, "normal"), 85) T.eq(c("freedom", 35, "hard"), 85)
	T.eq(c("stalker", 35, "hard"), 100) T.eq(c("army", 35, "hard"), 100) T.eq(c("greh", 0, "easy"), 100)
	T.eq(c("renegade", 90, "hard"), 90)
end)

T.test("pick_sides: own faction by its chance, strangers by theirs; who stays out is in refused", function()
	local w = world()
	local own = man(w, "army_npc", 5)
	local other = man(w, "dolg", 6)
	local o = opts(w, "army", 0, "normal")
	local s = w.G.revival_system_fight.pick_sides(w:actor():position(), 60, 0, nil, {}, true, o)
	T.eq(#s.rescuers, 1) T.eq(s.rescuers[1], own:id())
	T.eq(#s.refused, 1) T.eq(s.refused[1], other:id())
end)

T.test("pick_sides: own faction stays out when the attacker is no enemy of his", function()
	local w = world()
	local own = man(w, "stalker", 5)
	local foe, fe = man(w, "csky", 8)
	fe.rel = { [0] = ENEMY }
	local s = w.G.revival_system_fight.pick_sides(w:actor():position(), 60, 100, nil, {}, true, opts(w, "stalker", 100, "normal"))
	T.eq(#s.rescuers, 0) T.eq(#s.refused, 1) T.eq(s.refused[1], own:id())
end)

T.test("speak: the nearest free one, his recording by its place, a replaced file is never played", function()
	local p = "characters_voice\\human\\csky_1\\help\\wounded\\kill_wounded_"
	local w = world(nil, { [p .. "1"] = 1338, [p .. "2"] = 2178, [p .. "3"] = 2262 })
	local busy, be = man(w, "csky", 3, "csky_1")
	local a, ae = man(w, "csky", 6, "csky_1")
	local far = man(w, "csky", 20, "csky_1")
	be.enemy, ae.count = far:id(), 3
	T.eq(w.G.revival_system_refuse.speak({ far:id(), busy:id(), a:id() }), a:character_name())
	T.eq(#w.shown, 1) T.eq(#ae.played, 1) T.eq(ae.played[1], "help\\wounded\\kill_wounded_1")  -- second file = place 1 from 0
	T.ok(w.shown[1].text:find("refuse_7", 1, true) or w.shown[1].text:find("relax", 1, true), w.shown[1].text)
	T.ok(w.shown[1].ms >= 4000)

	w = world(nil, { [p .. "2"] = 3000 })
	local b, e = man(w, "csky", 6, "csky_1")
	T.eq(w.G.revival_system_refuse.speak({ b:id() }), b:character_name())
	T.eq(#e.played, 0) T.eq(#w.shown, 1)
	T.ok(w.shown[1].text:find("refuse_none", 1, true) or w.shown[1].text:find("staying out", 1, true), w.shown[1].text)
end)

T.test("speak: everybody is fighting: nobody speaks yet", function()
	local w = world()
	local a, e = man(w, "csky", 6)
	e.enemy = 0
	T.eq(w.G.revival_system_refuse.speak({ a:id() }), nil) T.eq(w.G.revival_system_refuse.speak({}), nil) T.eq(#w.shown, 0)
end)

T.test("speak: own faction takes the soft line", function()
	local p = "characters_voice\\human\\freedom_1\\states\\loot\\loot_begin_"
	for _ = 1, 10 do
		local w = world(nil, { [p .. "1"] = 1953, [p .. "2"] = 3776, [p .. "3"] = 2931 })
		local a, e = man(w, "freedom", 6, "freedom_1")
		e.count = 3
		opts(w, "freedom", 0, "normal")
		w.G.revival_system_refuse.speak({ a:id() })
		T.eq(e.played[1], "states\\loot\\loot_begin_2")
	end
end)

T.test("a whole knockdown: refused once, 1.5 s after the fall, not repeated by later scans", function()
	local w = world({ ["revival_system/rescue/neutral_chance"] = 0 })
	man(w, "dolg", 6)
	w:core("cfg").neutral_chance = 0
	w:e(0).health = 0
	w:actor():kill(w:actor())
	w:run(1000) T.eq(#w.shown, 0)
	w:run(2000) T.eq(#w.shown, 1)
	w:run(6000) T.eq(#w.shown, 1)
end)
T.test("giving up while the line is up: it goes away with the death", function()
	local w = world({ ["revival_system/rescue/neutral_chance"] = 0 })
	local hidden = 0
	local hide = w.G.revival_system_hud.hide_line
	w.G.revival_system_hud.hide_line = function() hidden = hidden + 1 return hide() end
	man(w, "dolg", 6)
	w:core("cfg").neutral_chance, w:core("cfg").give_up_hold = 0, 0
	w:e(0).health = 0
	w:actor():kill(w:actor())
	w:run(3000)
	T.eq(#w.shown, 1) T.eq(hidden, 0)
	w.G.SendScriptCallback("on_before_key_press", w:core("cfg").give_up_key, 0, false, { ret_value = true })
	w:run(500)
	T.eq(w:e(0).alive, false) T.ok(hidden > 0, "hide_line not called")
end)
-- who: a stranger in reach; returns the text given to the black death screen
local function death_text(who, clear)
	local w = world({ ["revival_system/rescue/neutral_chance"] = 0, ["revival_system/screen/death_black"] = not clear })
	local xml = io.open(here .. "../../src/gamedata/configs/text/eng/st_revival_system.xml", "rb"):read("*a")
	w.G.game.translate_string = function(id)
		return xml:match('id="' .. id .. '">%s*<text>(.-)</text>') or id
	end
	local text
	local tc = { SetText = function(_, t) text = t end, SetTextColor = function() end }
	w.G.revival_system_fx.black_reason = function() return not clear and tc or nil end
	w.G.modxml_revival_system = { ready = function() return true end }
	local get_hud = w.G.get_hud
	w.G.get_hud = function()
		local hud = get_hud()
		return setmetatable({ AddCustomStatic = function() return { wnd = function() return { TextControl = function() return tc end } end } end,
			GetCustomStatic = function() end, RemoveCustomStatic = function() end }, { __index = hud })
	end
	if who then
		local n, e = man(w, "dolg", 6)
		e.fake.character_name = function() return "Danya Carp" end
	end
	local cfg = w:core("cfg")
	cfg.neutral_chance, cfg.down_time, cfg.death_black = 0, 5, not clear
	w:e(0).health = 0
	w:actor():kill(w:actor())
	w:run(15000)
	T.eq(w:e(0).alive, false)
	return text
end
T.test("the death screen names the one who refused; nobody near: the old text", function()
	for _, clear in ipairs{ false, true } do
		T.eq(death_text(true, clear), "Danya Carp left you to die.")
		T.eq(death_text(false, clear), "Nobody found you in time.")
	end
end)
return T.run()
