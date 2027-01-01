-- Offline tests for the 18 findings of docs\reviews\2026-12-29-full-review-2.0.1.md (tools\lua-test.ps1 -Mod revival-system).
-- The number in each name is the finding. All of them fail on 2.0.1.
local T, S, world = require("harness"), require("setup_mod"), require("world")
local find, up = S.find, S.up

local function base(o)
	o = o or {}
	o.mcm = o.mcm or {}
	o.mcm["revival_system/main/debug"] = true
	local w = S.new(o)
	w:e(0).side = "us"
	w.G.IsWounded = function(u) return w:e(u).wounded or false end
	return w
end
local function man(w, x, side, rank)
	local n = w:stalker{ at = { x, 0, 0 }, name = "man" .. x }
	w:e(n).side, w:e(n).rank = side, rank or 5000
	return n
end
local function down(w, e)
	if e then w:hit(w:actor(), e, { power = 1 }) end
	w:e(0).health = 0
	w:actor():kill(e or w:actor())
end
local function run_until(w, f, ms)
	for _ = 1, (ms or 30000) / 100 do
		if f() then return true end
		w:run(100)
	end
	return f()
end
-- death by the vanilla psy scene, with the real arszi_psy.script
local function psy_world()
	local w = base()
	w:e(0).side = "us"
	local n = man(w, 5, "us")
	local psy = w.G.arszi_psy
	psy.on_game_start()
	psy.on_game_load()
	w:run(1000)
	return w, n, psy
end
local function ignored(w, n)
	local fl = {}
	w.G.SendScriptCallback("on_enemy_eval", n, w:actor(), fl)
	return fl.override == true and fl.result == false
end

T.test("1 psy death: one death, input off while down, nobody ignores the player afterwards, a second one works", function()
	local w, n, psy = psy_world()
	for _ = 1, 2 do
		local kills = w.kills or 0
		psy.set_psy_health(-0.5)
		T.ok(run_until(w, function() return w:seq() end), "knocked down")
		w:run(3000)
		T.ok(w:seq(), "still down")
		T.eq(w.input, false)
		T.eq(w.pp[5606], nil)
		T.ok(run_until(w, function() return not w:seq() end, 90000), "awake")
		w:run(3000)
		T.eq(w.kills - kills, 1)
		T.eq(w.input, true)
		T.eq(ignored(w, n), false)
	end
end)

T.test("1 shot during the psy death scene: the scene ends", function()
	local w, n, psy = psy_world()
	local e = man(w, 10, "them")
	psy.set_psy_health(-0.5)
	w:run(2000)
	T.ok(ignored(w, n), "the scene runs")
	down(w, e)
	w:run(500)
	local t = {}
	psy.save_state(t)
	T.eq(t.psy_table.psy_death_scene, nil)
	T.eq(w.input, false)
end)

T.test("1 input switched on by another script while down goes off again; an old save loses the flag", function()
	local w = base()
	local n = man(w, 5, "us")
	w:run(500)
	down(w)
	w:run(1000)
	w.G.level.enable_input()
	w:run(1000)
	T.eq(w.input, false)

	w = base()
	n = man(w, 5, "us")
	w.G.arszi_psy.on_game_start()
	w.G.arszi_psy.load_state{ psy_table = { actor_psy_health = 1, psy_death_scene = true } }
	w.G.arszi_psy.on_game_load()
	w.G.SendScriptCallback("actor_on_first_update")
	T.eq(ignored(w, n), false)
end)

-- an ambush on the way: savior, another rescuer, a weak enemy squad far away
local function ambush(case)
	local w = base()
	for k, v in pairs{ in_smart_cover = false, invulnerable = false, is_body_turning = false } do w.go_class[k] = function() return v end end
	w.go_class.set_health_ex = function() end
	local sav = w:npc{ at = { 2, 0, 0 }, squad = true, rank = 5000 }
	local other = w:npc{ at = { 3, 0, 0 }, squad = true, rank = 20000 }
	local sid, oid = sav:id(), other:id()
	w:npc{ at = { 400, 0, 0 }, community = "bandit", section = "sim_default_bandit_1", online = false, rank = 100 }
	local foe = w.next_id - 1
	local sq = w:entity{ section = "bandit_sim_squad_novice", community = "bandit", online = false }
	sq.class, sq.members = "cse_alife_online_offline_group", { foe }
	w.ids[foe].squad = sq.id
	w:server(foe)
	w.ids[foe].so.fake = { on_death = function() w.ids[foe].alive = false end }
	local J = { savior = sid, rescuers = { sid, oid }, dead = {}, boost = 200, kills = {}, lost = 0 }
	local fight = up(w.G.revival_system_road.update, "fight")
	up(fight, "J", J)
	if case == "dead" or case == "all dead" then w:kill(sav, other) end
	if case == "all dead" then w:kill(other, other) end
	if case == "offline" then w:offline(sav) w:offline(other) end
	return fight({ id = sq.id }), J, sid, oid
end
T.test("2 the savior died on the way: another rescuer fights", function()
	local won, J, sid, oid = ambush("alive")
	T.eq(won, true)
	T.eq(J.savior, sid)
	won, J, sid, oid = ambush("dead")
	T.eq(won, true)
	T.eq(J.savior, oid)
	won, J, sid = ambush("offline")
	T.eq(won, true)
	T.eq(J.savior, sid)
	T.eq(ambush("all dead"), false)
end)

------------------------------------------------------------------------------------------------------------------
-- sleep places: a shared list read as the engine does (Xr_ini.cpp _parse)
------------------------------------------------------------------------------------------------------------------
local function eparse(s)
	local o, q = {}, false
	for c in s:gmatch(".") do
		if c == '"' then q = not q end
		if q or not c:match("%s") then o[#o + 1] = c end
	end
	return table.concat(o), q
end
local function places(w, installed)
	local P = w.G.revival_system_places
	local secs, cur = { revival_system_places = {}, revival_system_map_names = {} }, nil
	for l in (installed or ""):gmatch("[^\r\n]+") do
		local c = l:find(";", 1, true)
		local s = l:find("//", 1, true)
		if s and (not c or s < c) then c = s end
		if c then l = l:sub(1, c - 1) end
		local s2 = l:match("^!%[(.-)%]")
		if s2 then
			cur = secs[s2]
		elseif l:find("=") then
			local k, v = l:match("^%s*(.-)%s*=(.*)$")
			local p, open = eparse(v)
			T.eq(open, false)  -- the engine: "Odd number of quotes"
			cur[#cur + 1] = { k, p }
		end
	end
	P.ini_file = function()
		return { section_exist = function(_, s) return secs[s] ~= nil end, line_count = function(_, s) return #secs[s] end,
			r_line = function(_, s, i) local e = secs[s][i + 1] return true, e[1], e[2] end }
	end
	P.lfs = { mkdir = function() end, attributes = function() end }
	local io0 = w.G.io
	P.io = { open = function(p, m)
		local f, e = io0.open(p, m)
		if f then local c = f.close f.close = function(...) c(...) return true end end
		return f, e
	end }
	P.reload()
	return P
end
local function exported(w) for k, v in pairs(w.files) do if k:find("export") then return v end end end
local function pos(w, x) return w.G.vector():set(x, 0, 0) end

T.test("3 a shared list keeps spaces; quotes and // are harmless", function()
	local w = world.new{}
	local P = places(w)
	local id = P.add("Old mill near the road", "none", "l01_escape", pos(w, 1), 0)
	local id2 = P.add('Bunker 5" A//B', "dolg", "l01_escape", pos(w, 2), 0)
	P.remove_or_toggle(id2)
	id2 = P.add('Bunker 5" A//B', "dolg", "l01_escape", pos(w, 2), 0)
	P.set_map_name("l01_escape", "My Cordon map")
	P.export("mine")
	local Q = places(world.new{}, exported(w))
	T.eq(Q.record(id).name, "Old mill near the road")
	T.eq(Q.record(id).x, 1)
	T.eq(Q.record(id2).name, "Bunker 5' A/B")
	T.eq(Q.record(id2).owners[1], "dolg")
	T.eq(Q.map_name("l01_escape"), "My Cordon map")
	T.eq(P.record(id).name, "Old mill near the road")
	-- a name stored by 2.0.1 with a quote in it
	w = world.new{}
	P = places(w)
	id = P.add("x", "none", "l01_escape", pos(w, 1), 0)
	w.files[P.user_file()] = w.files[P.user_file()]:gsub("| x |", '| Pit 3" // deep |')
	P.reload()
	P.export("old")
	T.eq(places(world.new{}, exported(w)).record(id).name, "Pit 3 / deep")
end)

T.test("15 two players' first places have different ids", function()
	local w, w2 = world.new{}, world.new{}
	local a = places(w).add("one", "none", "l01_escape", pos(w, 1), 0)
	local b = places(w2).add("two", "none", "l01_escape", pos(w2, 500), 0)
	T.ok(a ~= b)
	local c = w.G.revival_system_places.add("three", "none", "l01_escape", pos(w, 1), 0)
	T.ok(c ~= a)
	T.ok(w.G.revival_system_places.record(a) and w.G.revival_system_places.record(c))
end)

T.test("16 a list edited by hand is kept; one without its footer still isn't", function()
	local w = world.new{}
	local P = places(w)
	local a = P.add("one", "none", "l01_escape", pos(w, 1), 0)
	P.add("two", "none", "l01_escape", pos(w, 2), 0)
	local f = P.user_file()
	local edit = w.files[f]:gsub("one", "edited")
	for _, tail in ipairs{ "\r\n", "p_x = l01_escape | 5,0,0 | 0 | none | new |\r\n" } do
		w.files[f] = edit .. tail
		P.reload()
		T.eq(P.record(a).name, "edited")
		T.eq(P.record("p_x") ~= nil, tail:find("p_x") ~= nil)
	end
	w.files[f] = edit:sub(1, -40)
	P.reload()
	T.eq(P.record(a).name, "one")
end)

------------------------------------------------------------------------------------------------------------------
-- cause of death
------------------------------------------------------------------------------------------------------------------
T.test("4 5 a kill by an emission or psi storm is never rescued", function()
	for _, m in ipairs{ "surge_manager", "psi_storm_manager" } do
		for _, shot in ipairs{ false, true } do
			local w = base()
			w:run(300)
			man(w, 5, "us")
			local e = man(w, 10, "them")
			w.G[m].is_started = function() return true end
			if m == "psi_storm_manager" then w:hit(w:actor(), w:actor(), { type = w.G.hit.telepatic, power = 0.5 }) end  -- it kills only after its own hit
			if shot then w:hit(w:actor(), e, { power = 0.1 }) end
			w:run(500)
			w:e(0).health = 0.8
			w:actor():kill(w:actor())
			T.eq(w:seq(), nil)
			T.eq(w:actor():alive(), false)
		end
	end
end)

T.test("6 in cover, a hit of power 0 is no cause: a bleeding death is rescued, also during the emission", function()
	local w = base()
	w:run(3000)
	man(w, 5, "us")
	w.G.surge_manager.is_started = function() return true end
	w.G.SendScriptCallback("actor_on_before_hit", { type = w.G.hit.telepatic, power = 0, draftsman = w:actor(), direction = w.G.vector(), impulse = 0 }, 1, { ret_value = true })
	w:run(500)
	w:e(0).stats.Bleeding = 0.5
	down(w)
	T.eq(w:seq() and w:seq().cause, "bleeding")
end)

T.test("7 after a revival thirst and hunger cost no health", function()
	for _, gamma in ipairs{ false, true } do
		local limit = gamma and 6000 or 2880
		local w = base{ dirs = gamma and { "reference/repos/gamma-main/G.A.M.M.A/modpack_addons/G.A.M.M.A. Sleep Balance/gamedata/scripts" } or nil }
		w:run(3000)
		man(w, 5, "us")
		w.G.actor_status.add_indicator = function() end
		local th = w.G.actor_status_thirst
		th.load_state{ drink = { last_drink = limit + 1500 } }
		th.create()
		w:e(0).stats.Satiety = 0.1
		down(w)
		T.eq(w:seq().why, "thirst")
		T.ok(run_until(w, function() return not w:seq() end, 90000), "awake")
		local t = {}
		th.save_state(t)
		T.ok(t.drink.last_drink <= limit - 300, "thirst " .. t.drink.last_drink)  -- lower still when the savior had a drink
		T.ok(w:e(0).stats.Satiety > 0.2, "satiety")
	end
	-- not thirsty: nothing changes
	local w = base()
	local th = w.G.actor_status_thirst
	w.G.actor_status.add_indicator = function() end
	th.load_state{ drink = { last_drink = 1000 } }
	th.create()
	w.G.revival_system_meds.ease_needs(w:actor())
	local t = {}
	th.save_state(t)
	T.eq(t.drink.last_drink, 1000)
	T.eq(w:e(0).stats.Satiety, 1)
end)

T.test("8 quest packages stay on the player", function()
	local w = world.new{}
	w.go_class.is_on_belt = function() return false end
	for _, s in ipairs{ "quest_package_1", "drx_sl_quest_item_1", "mlr_strelok_item_01", "bolt" } do w:item(s, w:actor()) end
	local ids = up(w.G.revival_system_items.start, "collect")(w:actor(), {})
	for _, id in ipairs(ids) do T.eq(w.G.IsItem("quest", w:e(id).section), nil) end
end)

------------------------------------------------------------------------------------------------------------------
-- fight and rescue
------------------------------------------------------------------------------------------------------------------
local CALC = { ["revival_system/rescue/fight_mode"] = "calc" }
T.test("9 the calculation never kills an invulnerable rescuer", function()
	local w = base{ mcm = { ["revival_system/rescue/fight_mode"] = "calc" } }
	w:run(300)
	local f, e = man(w, 5, "us", 100), man(w, 10, "them", 200000)
	w:e(f).infos.npcx_is_companion = true
	w:e(f).invulnerable = true
	down(w, e)
	w:run(4000)
	T.eq(w:e(f).alive, true)
	T.eq(w:e(e).alive, false)
end)

T.test("10 the savior is wounded or attacked while he helps: another rescuer takes over", function()
	for _, how in ipairs{ "wounded", "attacked" } do
		local w = base()
		w.G.math.random = function() return 1 end
		w:run(300)
		local f, g = man(w, 2, "us", 5000), man(w, 40, "us", 100)
		w:e(0).health = 0
		w:actor():kill(w:actor())
		T.ok(run_until(w, function() return w:seq().t_arrive end), "arrived")
		T.eq(w:seq().savior, f:id())
		if how == "wounded" then
			w:e(f).wounded = true
		else
			w:e(f).enemy = man(w, 30, "them"):id()
		end
		T.ok(run_until(w, function() local s = w:seq() return s.savior == g:id() or s.stage ~= "knock" end), how)
		T.eq(w:seq().savior, g:id())
		T.eq(w:seq().stage, "knock")
	end
end)

T.test("10 nobody else is free: no quick revival by a wounded savior, and the rescue still ends", function()
	local w = base()
	w.G.math.random = function() return 1 end
	w:run(300)
	local f = man(w, 2, "us", 5000)
	w:e(0).health = 0
	w:actor():kill(w:actor())
	run_until(w, function() return w:seq().t_arrive end)
	w:e(f).enemy = man(w, 300, "us"):id()  -- an enemy of his only, for good
	w:e(w:e(f).enemy).side = nil
	w:e(f).rel = { [w:e(f).enemy] = 2 }
	T.ok(run_until(w, function() local s = w:seq() return not s or s.stage ~= "knock" end, 120000), "the rescue goes on")
	local s = w:seq()
	T.eq(s and s.quick_done, nil)
end)

T.test("10 combat ends the kneeling", function()
	local w = base()
	local m = w.G.revival_system_help
	local _, f, i = find(m, "kneeling")
	debug.setupvalue(f, i, true)
	w.G.action_base = { finalize = function() end }
	m.action_revival_help.finalize{ object = { set_desired_position = function() end, set_desired_direction = function() end } }
	T.eq(m.kneels(), false)
end)

-- the savior 12 m away; f(now) moves him, now = ms since his run started. Returns his world entry and its seq when f says stop
local function runner(f)
	local w = base()
	w.G.math.random = function() return 1 end
	w:run(300)
	local n = man(w, 12, "us")
	w:e(0).health = 0
	w:actor():kill(w:actor())
	T.ok(run_until(w, function() return w:seq().help end), "runs")
	local t0, limit = w.now, w:seq().help.t_end - w.now
	for _ = 1, 700 do
		local s = w:seq()
		if not s or s.stage ~= "knock" or s.help_done then break end
		f(w:e(n), w.now - t0, limit, w)
		w:run(100)
	end
	return w, w:seq(), w.now - t0, limit
end

T.test("arrival: a detour that leads past the player at the time limit is no reason to give up", function()
	local _, s, t, limit = runner(function(e, now, limit)
		local left = limit - 1000 - now  -- 4 m away 1 s before the limit, 8 s past the player and back, then next to him
		if left > 0 then
			e.at = { 4 + 8 * left / (limit - 1000), 0, 0 }
		elseif left > -8000 then
			e.at = { 4, 0, 4 - math.abs(4 + left / 1000) }
		else
			e.at = { 2, 0, 0 }
		end
	end)
	T.ok(s and s.t_arrive, "arrived")
	T.ok(t > limit + 5000)
end)

T.test("arrival: a savior who only stands there is given up at his time limit, one who runs in circles 30 s later", function()
	local _, s, t, limit = runner(function(e, now) e.at = { math.max(5, 12 - now / 1000 * 0.6), 0, 0 } end)
	T.ok(not (s and s.t_arrive), "not arrived")
	T.ok(t <= limit + 5500, "stood " .. t)
	_, s, t, limit = runner(function(e, now) e.at = { 8 + math.sin(now / 1000), 0, 5 * math.cos(now / 1000) } end)
	T.ok(not (s and s.t_arrive), "circles")
	T.ok(t >= limit + 25000 and t <= limit + 31000, "circled " .. t)
end)

T.test("arrival: he kneels 3.4 m away and has arrived; kneeling without being near does not count", function()
	for _, x in ipairs{ 3.4, 10 } do
		local _, s = runner(function(e, now, _, w)
			e.at = { x, 0, 0 }
			local _, f, i = find(w.G.revival_system_help, "kneeling")
			debug.setupvalue(f, i, true)
		end)
		T.eq(s and s.t_arrive ~= nil or false, x < 4)
	end
end)

T.test("11 only the rescuers' kills are billed", function()
	for _, stranger in ipairs{ true, false } do
		local w = base()
		w:run(300)
		local f, e = man(w, 5, "us"), man(w, 10, "them")
		down(w, e)
		w:run(1000)
		w:kill(e, stranger and w:stalker{ at = { 12, 0, 0 } } or f)
		run_until(w, function() return w:seq().fight == "done" end)
		local s = w:seq()
		T.eq(s.kills, 1)
		T.eq(#s.bill.names, stranger and 0 or 1)
		T.eq(s.bill.fee > 0, not stranger)
	end
end)

T.test("12 GAMMA's ballistics: a rescuer takes half of a deadly hit, an enemy still dies", function()
	local w = base()
	local n, e = man(w, 5, "us"), man(w, 10, "them")
	w:run(500)
	w.G.RegisterScriptCallback("npc_on_before_hit", function(npc, shit)
		npc:set_health_ex(math.max(-0.01, npc.health - 0.8))
		shit.power = 0.0001
	end)
	down(w, e)
	w:run(500)
	w:e(n).health = 0.7
	w:hit(n, e, { power = 1 })
	T.ok(w:e(n).health >= 0.3 and w:e(n).health < 0.4, "health " .. w:e(n).health)
	w:e(e).health = 0.7
	w:hit(e, n, { power = 1 })
	T.ok(w:e(e).health <= 0)
end)

T.test("13 the calculated fight is lost: an enemy comes to finish the player", function()
	local w = base{ mcm = { ["revival_system/rescue/fight_mode"] = "calc" } }
	local n, e = man(w, 5, "us", 100), man(w, 10, "them", 200000)
	w:e(e).gun = w:item("wpn_ak74", e):id()
	w:run(500)
	down(w, e)
	w:run(4000)
	T.eq(w:seq().outcome, "lost")
	T.eq(w:seq().finish and w:seq().finish.id, e:id())
end)

------------------------------------------------------------------------------------------------------------------
-- quiet anomalies: the engine switches a zone in the next frame
------------------------------------------------------------------------------------------------------------------
local function zones(n, saved)
	local q, list, cbs, ev = {}, {}, {}, nil
	for i = 1, n do
		local z = { on = not saved }
		list[i] = z
		z.id = function() return i end
		z.section = function() return "zone_mine_electra" end
		z.position = function() return {} end
		z.disable_anomaly = function() q[#q + 1] = function() z.on = false end end
		z.enable_anomaly = function() q[#q + 1] = function() z.on = true end end
		z.is_enabled_anomaly = function() return z.on end
	end
	local m = T.load_script("revival_system_zones", { level = { name = function() return "l01_escape" end, object_by_id = function(i) return not list[i].offline and list[i] or nil end,
			iterate_nearest = function(_, _, f) for i = 1, n do f(list[i]) end end },
		IsAnomaly = function() return true end, ini_sys = { r_string_ex = function() end }, alife_object = function() return { section_name = function() return "zone_mine_electra" end } end,
		revival_system_log = { log = function() end, errf = error }, printf = function(f) T.ok(not f:find("%%[^s]"), "printf fills in only %s: " .. f) end,
		CreateTimeEvent = function(_, _, _, f) ev = f end, ResetTimeEvent = function() end, RemoveTimeEvent = function() ev = nil end,
		RegisterScriptCallback = function(k, f) cbs[k] = f end })
	m.on_game_start()
	m.set_options({ quiet_zones = true })
	local W = { m = m, list = list, cbs = cbs }
	function W.frame() local p = q q = {} for _, f in ipairs(p) do f() end end
	function W.second() W.frame() if ev and ev() then ev = nil end W.frame() end
	function W.saved() local t = {} cbs.save_state(t) return t.revival_system_zones and #t.revival_system_zones.list or 0, t end
	function W.on() local c = 0 for i = 1, n do if list[i].on then c = c + 1 end end return c end
	return W
end
T.test("14 quiet anomalies: the save of a level change knows them, they are on again after the load", function()
	local w = zones(3)
	w.m.start({})
	w.frame()
	T.eq(w.on(), 0)
	w.m.stop()
	local n, data = w.saved()
	T.eq(n, 3)
	local v = zones(3, true)
	v.cbs.load_state(data)
	v.m.stop()
	v.second()
	T.eq(v.on(), 3)
	v.second()
	T.eq(v.saved(), 0)
end)
T.test("14 quiet anomalies: a start that fails, and a second knockdown at once", function()
	local w = zones(3)
	w.m.start({})
	w.m.stop()
	w.second()
	T.eq(w.on(), 3)
	w.second()
	T.eq(w.saved(), 0)
	w.m.start({}) w.frame() w.m.stop() w.m.start({}) w.frame()
	T.eq(w.on(), 0)
	T.eq(w.saved(), 3)
	w.m.stop() w.second() w.second()
	T.eq(w.on(), 3)
	T.eq(w.saved(), 0)
end)

T.test("2.0.2: a zone we switched on leaves the list for good: gone offline before the check, or kept off by someone else", function()
	local w = zones(3)
	w.m.start({})
	w.frame()
	w.m.stop()
	w.frame()
	w.list[1].offline = true
	w.list[2].on, w.list[2].enable_anomaly = false, function() end
	for _ = 1, 15 do w.second() end
	T.eq(w.saved(), 0)
	-- offline before we could switch it on: still listed
	w = zones(1)
	w.m.start({})
	w.frame()
	w.list[1].offline = true
	w.m.stop()
	w.second()
	T.eq(w.saved(), 1)
end)

------------------------------------------------------------------------------------------------------------------
-- the thief of a stash at 0, 0, 0 dies at x
local function thief_dies(x, beacon)
	local w = world.new{}
	local G = w.G
	w.go_class.in_smart_cover = function() return false end
	w:npc{ at = { 50, 0, 0 }, squad = true, online = false, name = "Vasya", rank = 100 }
	local tid = nil
	for id, e in pairs(w.ids) do if e.title == "Vasya" then tid = id end end
	local box = w:entity{ section = "inv_backpack", at = { 0, 0, 0 }, online = false }
	box.class = "cse_alife_item"
	local ST, TH = G.revival_system_stash, G.revival_system_theft
	TH.alife = function()
		return { teleport_object = function(_, id, gv, lv, p) local e = w.ids[id] e.at = { p.x, p.y, p.z } e.gvid, e.lvid = gv, lv end,
			set_switch_online = function() end, object = function(_, id) return w:server(id) end, level_name = function() return G.level.name() end }
	end
	ST.alife = function() return setmetatable({ get_children = function() return function() end end, object = function(_, id) return w:server(id) end }, { __index = function() end }) end
	ST.alife_object = function(id) return w:server(id) end
	w.ids[box.id].section = up(up(ST.is_valid, "valid"), "BOX_SECTION")
	ST.begin(box.id, G.vector():set(0, 0, 0), nil, nil)
	local rec = ST.info(box.id)
	if beacon then rec.beacon = 1 end
	local update = up(TH.on_game_start, "actor_on_update")
	local hourly, check = up(update, "hourly"), up(update, "check_gone")
	up(up(hourly, "roll"), "steal")(rec, w:server(box.id), w:server(tid))
	T.ok(rec.stolen)
	if beacon then
		T.eq(rec.stolen.signal, true)
		rec.stolen.charge = 0.001
		hourly(ST.list(), 1)
		T.eq(rec.stolen.signal, false)
		local n = #w.news
		check(w:actor(), ST.list())
		T.eq(#w.news, n, "the old spot while the thief lives")
	end
	w.ids[tid].alive = false
	w.ids[tid].at = { x, 0, 0 }
	hourly(ST.list(), 1)
	T.eq(rec.stolen, nil)
	T.eq(rec.x, x)
	return w, ST, rec, function() check(w:actor(), ST.list()) return #w.news end
end

T.test("17 the thief of a backpack without a beacon died: the player still learns at the old spot, once", function()
	local w, _, _, look = thief_dies(150)
	local n = #w.news
	T.eq(look(), n + 1)
	T.eq(look(), n + 1)
end)

T.test("2.0.2: a theft told by the beacon, its battery empty: no line at the old spot, thief alive or dead", function()
	local w, _, _, look = thief_dies(150, true)
	local n = #w.news
	T.eq(look(), n)
end)

T.test("17 the thief died next to the old spot: no line, the backpack is right there", function()
	local w, _, _, look = thief_dies(5)
	local n = #w.news
	T.eq(look(), n)
end)

T.test("17 another box opened while the dropped backpack is online: the line still comes; at the backpack it doesn't", function()
	for _, near in ipairs{ false, true } do
		local w, ST, rec, look = thief_dies(80)
		local G = w.G
		local box = { position = function() return G.vector():set(80, 0, 0) end }
		ST.level = setmetatable({ object_by_id = function(id) return id == rec.id and box or nil end }, { __index = G.level })
		w.ids[0].at = { near and 79 or 40, 0, 0 }
		ST.apply_online()
		w.ids[0].at = { 0, 0, 0 }
		local n = #w.news
		T.eq(look(), near and n or n + 1)
	end
end)

T.test("18 what other mods shut down at the cancelled death is on again after the wake-up, if it was on", function()
	for _, on in ipairs{ true, false } do
		local w = base()
		w:run(300)
		man(w, 5, "us")
		local G, opened = w.G, 0
		local compass = { HUD = on and { IsShown = function() return true end, Show = function() end } or nil }
		compass.activate = function() opened = opened + 1 end
		G.zzzz_dogma_gui_compass_05_hud = compass
		G.move_effects = { MovementAllowed = on }
		G.RegisterScriptCallback("actor_on_before_death", function() compass.HUD = nil G.move_effects.MovementAllowed = false end)
		down(w)
		T.ok(w:seq(), "down")
		w:run(2000)
		T.eq(opened, 0)
		T.ok(run_until(w, function() return not w:seq() end, 90000), "awake")
		T.eq(opened, on and 1 or 0)
		T.eq(G.move_effects.MovementAllowed, on)
	end
end)

T.test("1 an engine without level.is_input_captured (Quark): the rescue runs to its end", function()
	local w = base()
	w:run(300)
	man(w, 5, "us")
	w.G.level.is_input_captured = false
	down(w)
	T.ok(w:seq(), "down")
	T.ok(run_until(w, function() return not w:seq() end, 90000), "awake")
	T.ok(w:actor():alive(), "alive")
end)

-- a savior whose vanilla state manager (state_mgr_animation.script) is in this animation / animstate; returns it and his cleared count
local function in_animation(w, n, animation, animstate, marker)
	local G = w.G
	local M = G.state_mgr_animation.animation
	local cleared = { n = 0 }
	local e = w:e(n)
	e.fake.clear_animations = function() cleared.n = cleared.n + 1 end
	e.fake.set_callback = function() end
	local sm = { set_state = function(self, s) self.target_state = s end }
	local function part(name, state)
		return setmetatable({ mgr = sm, npc = n, name = name, anim_path = { animations = { [state or 0] = {} } },
			states = { current_state = state, target_state = state, anim_marker = state and marker, seq_id = 1 } }, { __index = M })
	end
	sm.animation, sm.animstate = part("state_mgr_animation_list", animation), part("state_mgr_animstate_list", animstate)
	G.db.storage[n:id()].state_mgr = sm
	return sm, cleared
end

T.test("a savior who sits (animstate) or plays an animation is free to run at once; our kneeling stays", function()
	for _, c in ipairs{ { nil, "sit_ass", 3 }, { nil, "sit_ass", 1 }, { "search_corpse", nil, 3 }, { "a", "sit_ass", 3 }, { nil, nil, nil, 0 },
		{ "revival_system_kneel", nil, 3, 0 } } do
		local w = base()
		w:run(300)
		local n = man(w, 5, "us")
		w.G.db.storage[n:id()] = w.G.db.storage[n:id()] or {}
		local sm, cleared = in_animation(w, n, c[1], c[2], c[3])
		find(w.G.revival_system_help.action_revival_help, "stop_animation")(n)
		if c[4] then
			T.eq(cleared.n, 0)
			T.eq(sm.animation.states.current_state, c[1])
		else
			T.ok(cleared.n > 0, "cleared")
			for _, p in ipairs{ sm.animation, sm.animstate } do
				T.eq(p.states.current_state, nil)
				T.eq(p.states.target_state, nil)
				T.eq(p.states.anim_marker, nil)
			end
			T.ok(w.G.revival_system_help.take_ended(), "logged")
		end
	end
end)

return T.run()
