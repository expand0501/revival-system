-- Offline tests for decisions 2, 3, 4, 6 and the arena of docs\reviews\2026-12-29-full-review-2.0.1.md (tools\lua-test.ps1 -Mod
-- revival-system). A file of its own: the files can run side by side.
local T, S = require("harness"), require("setup_mod")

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

-- the talk after a paid rescue is waiting to open; talks = how often it was opened
local function talk_world(mcm)
	local w = base{ mcm = mcm or {} }
	w:run(300)
	local n = man(w, 2, "us")
	w:e(n).community = "stalker"
	local a, f = w:e(0).fake, w:e(n).fake
	local st = { talks = 0 }
	a.run_talk_dialog = function() st.talks = st.talks + 1 end
	for _, k in ipairs{ "enable_talk", "set_start_dialog", "allow_break_talk_dialog", "restore_default_start_dialog" } do f[k] = function() end end
	w.G.actor_menu.is_hud_free = function() return not st.window end
	w.G.main_hud_shown = function() return false end  -- hud_draw 0
	local D = w.G.revival_system_dialog
	T.ok(D.begin({ id = n:id(), sec = n:section(), name = "S", cause = "other", pct = 100, gw = 100, hours = 72, interest = 50 }), "begin")
	return w, D, n, st
end

T.test("decision 2: the talk opens with the HUD hidden", function()
	local w, _, _, st = talk_world()
	w:run(2000)
	T.eq(st.talks > 0, true)
end)

T.test("decision 2: a window, a scope or his fight stops the clock, for 2 minutes at most", function()
	for _, how in ipairs{ "window", "scope", "binoc", "fight" } do
		local w, D, n, st = talk_world()
		local e = man(w, 60, nil)
		local function block(on)
			if how == "window" then st.window = on
			elseif how == "scope" then w.G.axr_main.scoped_weapon_is_zoomed = on
			elseif how == "binoc" then w.G.axr_main.binoc_is_zoomed = on
			else w:e(n).enemy = on and e:id() or nil end
		end
		block(true)
		w:run(60000, 250)
		T.eq(st.talks, 0, how)
		T.ok(D.active(), how .. ": still waiting after 60 s")
		block(false)
		w:run(2000)
		T.ok(st.talks > 0, how .. ": opens afterwards")
		w, D, n, st = talk_world()
		e = man(w, 60, nil)
		block(true)
		w:run(125000, 250)
		T.eq(D.active(), nil, how .. ": over after 2 minutes")
	end
end)

T.test("decision 2: a talk with somebody else is no time to open his", function()
	local w, D, n, st = talk_world()
	st.window = true
	w:run(1000)
	st.window = false
	w:e(0).fake.is_talking = function() return st.other end
	st.other = true
	w:run(40000, 250)
	st.other = false
	w:run(500)
	T.ok(D.active(), "still waiting")
	w:run(2000)
	T.ok(st.talks > 0, "opens afterwards")
end)

T.test("decision 3: refusing never makes his faction hostile", function()
	-- faction goodwill, his personal goodwill and rank bonus on top, faction goodwill afterwards
	for _, c in ipairs{ { 0, 0, -200 }, { -900, 0, -999 }, { -900, 3000, -999 }, { -999, 0, -999 }, { -1200, 500, -1200 }, { 0, -900, -99 } } do
		local w, D, n = talk_world()
		w.faction_goodwill.stalker = c[1]
		w:e(n).fake.general_goodwill = function() return w.faction_goodwill.stalker + c[2] end
		D.on_refuse()
		T.eq(w.faction_goodwill.stalker, c[3], "goodwill " .. c[1] .. ", personal " .. c[2])
	end
end)

T.test("decision 4: no quick revival during an emission or psi storm", function()
	for _, m in ipairs{ "none", "surge_manager", "psi_storm_manager" } do
		local w = base()
		w.G.math.random = function() return 1 end
		w:run(300)
		man(w, 5, "us")
		w.G.revival_system_meds.find = function() return { sec = "medkit", src = "virtual" } end
		down(w)
		local s = w:seq()
		T.ok(s, "down")
		s.t_arrive, s.quick = s.t_start, nil
		if m ~= "none" then w.G[m].is_started = function() return true end end
		w.G.revival_system_rescue.decide()
		T.eq(s.quick and true or false, m == "none", m)
	end
end)

T.test("decision 6: a debt to a man who is hostile now is void without a penalty, not while disguised", function()
	-- faction goodwill, disguised, his rank bonus, online, hours to pay, void
	for _, c in ipairs{ { 0, false, 0, true, 72, false }, { -1000, false, 0, true, 72, true }, { -1000, true, 0, true, 72, false },
		{ -1100, false, 600, true, 72, false }, { -1000, false, 0, false, 72, false }, { -1000, false, 0, false, 0, true } } do
		local w, D, n = talk_world()
		w.G.task_manager.get_task_manager().give_task = function() end
		w.G.gameplay_disguise.is_actor_disguised = function() return c[2] end
		D.on_debt()
		local r = D.debts_open()[1]
		T.ok(r, "debt")
		w.faction_goodwill.stalker = c[1]
		w:e(n).fake.general_goodwill = function() return c[1] + c[3] end
		r.h = c[5]
		if not c[4] then w:offline(n) end
		local res = w.G.task_status_functor.revival_system_debt(nil, "revival_system_debt_1")
		T.eq(res == "fail", c[6], "goodwill " .. c[1] .. ", bonus " .. c[3] .. ", online " .. tostring(c[4]))
		T.eq(w.faction_goodwill.stalker, c[1])
	end
end)

T.test("arena: no rescue in a fight there, elsewhere and before it as always", function()
	for _, c in ipairs{ { "l05_bar", "bar_arena_fight_3", nil, false }, { "l05_bar", "bar_arena_start", true, false }, { "l05_bar", "bar_arena_start", false, true },
		{ "l05_bar", "bar_arena_fight_10", nil, true }, { "l01_escape", "bar_arena_fight_3", nil, true }, { "l05_bar", nil, nil, true } } do
		local w = base()
		w:run(300)
		man(w, 5, "us")
		w.G.level.name = function() return c[1] end
		if c[2] then w:e(0).infos[c[2]] = true end
		w.G.db.zone_by_name.bar_arena_sr = { inside = function() return c[3] end }
		down(w)
		T.eq(w:seq() ~= nil, c[4], tostring(c[1]) .. " " .. tostring(c[2]) .. " " .. tostring(c[3]))
	end
end)

return T.run()
