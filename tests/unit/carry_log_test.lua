-- Offline tests for 2.0.1 (tools\lua-test.ps1 -Mod revival-system), findings 1 and 3 of
-- docs\reviews\2026-12-25-review-2.0.0.md: a running emission / psi storm ends with the carry, the xray log lines and
-- the enemy check after the rescue.
local T = require("harness")

-- managers as the game's: the kill and the count only for a started one
local function carry(surge_on, psi_on)
	local calls = {}
	local function note(s) calls[#calls + 1] = s end
	local sm = { started = surge_on, end_surge = function(self, manual)
		if self.started then note("KILL") end
		note("end_surge " .. tostring(manual)) end }
	local pm = { started = psi_on, finish = function(self, manual)
		if self.started then note("COUNT") end
		note("finish " .. tostring(manual)) end }
	local env = {
		level = { change_game_time = function(d, h, m) note("time " .. d .. " " .. h .. " " .. m) end },
		surge_manager = { get_surge_manager = function() return sm end },
		psi_storm_manager = { get_psi_storm_manager = function() return pm end },
		SendScriptCallback = function(_, _, _, what) note(what) end,
		revival_system_log = { log = function() end, dbg = function() end, errf = error, NO_NODE = 1, ENEMIES = -1000 },
	}
	local c = T.load_script("revival_system_carry", env)
	T.eq(c.travel({ same = true, dist = 500 }, 3, nil, false), 20)
	return table.concat(calls, ", "), sm, pm
end

T.test("carry: a running emission ends after the time skip, nobody is killed", function()
	local calls, sm = carry(true, false)
	T.eq(calls, "time 0 0 20, end_surge true, emission_end")
	T.eq(sm.started, false)
end)

T.test("carry: a running psi storm ends too, not counted", function()
	local calls, _, pm = carry(false, true)
	T.eq(calls, "time 0 0 20, finish true, psi_storm_end")
	T.eq(pm.started, false)
end)

T.test("carry: nothing running, nothing ended", function()
	local calls, sm = carry(false, false)
	T.eq(calls, "time 0 0 20")
	T.eq(sm.time_forwarded, true)
end)

-- review 2.0.1, finding 1: a failing manager or listener must not stop the carry (the tick would end it in a real death)
local function failing(break_manager)
	local errors, events, forced = {}, {}, 0
	local sm = { started = true, end_surge = function() if break_manager then error("bad manager") end end }
	local pm = { started = true, finish = function() end }
	local c = T.load_script("revival_system_carry", {
		level = { change_game_time = function() end },
		surge_manager = { get_surge_manager = function() return sm end },
		psi_storm_manager = { get_psi_storm_manager = function() return pm end },
		level_weathers = { get_weather_manager = function()
			return { forced_weather_change = function() forced = forced + 1 end } end },
		SendScriptCallback = function(_, _, _, what)
			events[#events + 1] = what
			if what == "emission_end" then error("bad listener") end
		end,
		revival_system_log = { log = function() end, dbg = function() end, NO_NODE = 1, ENEMIES = -1000,
			errf = function(f, ...) errors[#errors + 1] = string.format(f, ...) end },
	})
	T.eq(c.travel({ same = true, dist = 500 }, 3, nil, false), 20)
	T.eq(#errors, 1)
	T.eq(sm.started, false)
	T.eq(pm.started, false)
	T.eq(forced, 1)
	return errors[1], table.concat(events, ", ")
end

T.test("carry: an error in an emission_end listener is logged, the psi storm still ends", function()
	local e, events = failing(false)
	T.ok(e:find("bad listener", 1, true), e)
	T.eq(events, "emission_end, psi_storm_end")
end)

T.test("carry: an error in the emission manager is logged, the psi storm still ends", function()
	local e, events = failing(true)
	T.ok(e:find("bad manager", 1, true), e)
	T.eq(events, "psi_storm_end")
end)

T.test("log: info goes to the xray log without Debug, log does not", function()
	local lines = {}
	local l = T.load_script("revival_system_log", { printf = function(f, ...) lines[#lines + 1] = string.format(f, ...) end })
	l.log("hidden %d", 1)
	l.info("knocked down (%s) 100%%", "psy")
	T.eq(#lines, 1)
	T.ok(lines[1]:find("^%[RevivalSystem%] %d+%.%d+%.%d+[%w%-]*: knocked down %(psy%) 100%%$"), lines[1])
end)

T.test("shots: the check after the rescue logs first answers and totals, then unhooks", function()
	local lines, hooks, event, answer = {}, {}, nil, false
	local function obj(id)
		return { id = function() return id end, alive = function() return true end, relation = function() return 2 end,
			section = function() return "boar_weak" end, memory_time = function() return 0 end, see = function() return false end,
			position = function() return { distance_to = function() return 12 end } end }
	end
	local actor, boar = obj(0), obj(7)
	local ignore = {}
	ignore.is_enemy = function(o, e)
		local flags = { override = not answer, result = false }
		if hooks.on_enemy_eval then hooks.on_enemy_eval(o, e, flags) end
		return answer
	end
	local removed = 0
	local s = T.load_script("revival_system_shots", {
		AC_ID = 0, db = { actor = actor }, game_object = { enemy = 2 }, time_global = function() return 1000 end,
		IsStalker = function() return false end, IsMonster = function() return true end, xr_combat_ignore = ignore,
		RegisterScriptCallback = function(n, f) hooks[n] = f end, UnregisterScriptCallback = function(n) hooks[n] = nil end,
		CreateTimeEvent = function(_, _, _, f) event = f end, RemoveTimeEvent = function() removed = removed + 1 end,
		revival_system_log = { dbg = function(t) lines[#lines + 1] = t end },
	})
	s.watch_awake(nil)
	T.eq(ignore.is_enemy(boar, actor), false)
	ignore.is_enemy(boar, actor)
	answer = true
	T.eq(ignore.is_enemy(boar, actor), true)
	T.eq(event(), false)
	T.eq(removed, 1)
	T.eq(hooks.on_enemy_eval, nil)
	local txt = table.concat(lines, "\n")
	T.ok(txt:find("7 boar_weak answered NO about you (12 m, sees you false, noticed never, decided by a mod's on_enemy_eval: NO)", 1, true), txt)
	T.ok(txt:find("7 boar_weak answered YES about you", 1, true), txt)
	T.ok(txt:find("awake total: 7 YES x1, NO x2", 1, true), txt)
	local n = #lines
	ignore.is_enemy(boar, actor)
	T.eq(#lines, n)
end)

return T.run()
