-- Offline tests for the findings of docs\reviews\2027-01-01-review-2.0.1-changes.md (tools\lua-test.ps1 -Mod revival-system).
-- The number in each name is the finding. All of them fail on 2.0.1, except the ones called "control". Finding 8: review_201_full_test.lua.
local T, S, world = require("harness"), require("setup_mod"), require("world")
local find, up = S.find, S.up

local function base(o)
	o = o or {} o.mcm = o.mcm or {} o.mcm["revival_system/main/debug"] = true
	local w = S.new(o) w:e(0).side = "us"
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
	for _ = 1, (ms or 30000) / 100 do if f() then return true end w:run(100) end
	return f()
end
-- three rescuers in three squads meet one bandit; random = a fixed result of every roll
local function ambush(offline, foe_rank)
	local w = base()
	for k, v in pairs{ in_smart_cover = false, invulnerable = false, is_body_turning = false } do w.go_class[k] = function() return v end end
	w.go_class.set_health_ex = function() end
	local r = {}
	local story = {}
	for i = 1, 3 do r[i] = w:npc{ at = { 1 + i, 0, 0 }, squad = true, rank = 5000 } end
	local ids = { r[1]:id(), r[2]:id(), r[3]:id() }
	w:npc{ at = { 400, 0, 0 }, community = "bandit", section = "sim_default_bandit_1", online = false, rank = foe_rank }
	local foe = w.next_id - 1
	local sq = w:entity{ section = "bandit_sim_squad_novice", community = "bandit", online = false }
	sq.class, sq.members = "cse_alife_online_offline_group", { foe }
	w.ids[foe].squad = sq.id
	w:server(foe)
	w.ids[foe].so.fake = { on_death = function() w.ids[foe].alive = false end }
	if offline then for i = 1, 3 do w:offline(r[i]) local e = w.ids[ids[i]] w:server(ids[i]) e.so.fake = e.so.fake or {} e.so.fake.on_death = function() e.alive = false end end end
	local J = { savior = ids[1], rescuers = ids, dead = {}, boost = 1, kills = {}, lost = 0 }
	local fight = up(w.G.revival_system_road.update, "fight")
	up(fight, "J", J)
	local won = fight({ id = sq.id })
	w:flush()
	local alive = 0 for i = 1, 3 do if w.ids[ids[i]].alive ~= false then alive = alive + 1 end end
	return won, alive, J.lost
end

T.test("1 a lost ambush: the next rescuer fights on, the rescue is lost only when nobody lives", function()
	for _, offline in ipairs{ false, true } do
		local won, alive, lost = ambush(offline, 400000)
		T.eq(won, alive > 0, "offline " .. tostring(offline))
		T.eq(lost, 3 - alive)
		T.ok(won or lost == 3, "every rescuer fought")
	end
end)

T.test("1 control: weak attackers, nobody falls", function()
	local won, alive = ambush(false, 1)
	T.eq(won, true)
	T.eq(alive, 3)
end)

T.test("1 the first rescuer and the only attacker kill each other: the next one carries on", function()
	local w = base()
	local road, n = w.G.revival_system_road, 0
	local ids, r = {}, {}
	for k, v in pairs{ in_smart_cover = false, invulnerable = false, is_body_turning = false } do w.go_class[k] = function() return v end end
	for i = 1, 2 do r[i] = w:npc{ at = { 1 + i, 0, 0 }, squad = true, rank = 5000 } ids[i] = r[i]:id() end
	w:npc{ at = { 400, 0, 0 }, community = "bandit", section = "sim_default_bandit_1", online = false, rank = 5000 }
	local foe = w.next_id - 1
	local sq = w:entity{ section = "bandit_sim_squad_novice", community = "bandit", online = false }
	sq.class, sq.members = "cse_alife_online_offline_group", { foe }
	w.ids[foe].squad = sq.id
	w:server(foe)
	w.ids[foe].so.fake = { on_death = function() end }  -- still "alive" for the rest of this tick, as an online one
	w.G.revival_system_fight.simulate = function(R, E) n = n + 1 R[1].hp, E[1].hp = 0, 0 return 0 end
	local J = { savior = ids[1], rescuers = ids, dead = {}, boost = 1, kills = {}, lost = 0 }
	local fight = up(road.update, "fight")
	up(fight, "J", J)
	T.eq(fight({ id = sq.id }), true)
	T.eq(J.savior, ids[2])
	T.eq(J.lost, 1)
	T.eq(#J.kills, 1, "the attacker is counted once")
	T.eq(n, 1, "no fight against a dead man")
end)

T.test("2 GAMMA's ballistics: a boosted rescuer survives one deadly hit, not the second, nor the shot on the ground", function()
	for _, wounded in ipairs{ false, true } do
		local w = base()
		local n, e = man(w, 5, "us"), man(w, 10, "them")
		w:run(500)
		w.G.RegisterScriptCallback("npc_on_before_hit", function(npc, shit)
			npc:set_health_ex(math.max(0, npc.health - 5)) shit.power = 0.0001
		end)
		down(w, e)
		w:run(500)
		w:e(n).health, w:e(n).wounded = 1, wounded
		w:hit(n, e, { power = 1 })
		T.eq(w:e(n).health > 0, not wounded, "first hit, wounded " .. tostring(wounded))
		if not wounded then
			w:hit(n, e, { power = 1 })
			T.ok(w:e(n).health <= 0, "second hit")
		end
	end
end)

local function talk_world()
	local w = base{}
	w:run(300)
	local n = man(w, 2, "us") w:e(n).community = "stalker"
	local a, f = w:e(0).fake, w:e(n).fake
	local st = { talks = 0 }
	a.run_talk_dialog = function() st.talks = st.talks + 1 end
	for _, k in ipairs{ "enable_talk", "set_start_dialog", "allow_break_talk_dialog", "restore_default_start_dialog" } do f[k] = function() end end
	w.G.actor_menu.is_hud_free = function() return not st.window end
	w.G.task_manager.get_task_manager().give_task = function() end
	local D = w.G.revival_system_dialog
	T.ok(D.begin({ id = n:id(), sec = n:section(), name = "S", cause = "other", pct = 100, gw = 100, hours = 72, interest = 50 }), "begin")
	return w, D, n, st
end
local function count(D) local c = 0 for _ in pairs(D.debts_open()) do c = c + 1 end return c end

-- the save of a level change, and the load after it
local function travel(w)
	local m = {}
	w.G.SendScriptCallback("save_state", m)
	w.G.SendScriptCallback("actor_on_net_destroy")
	w.G.SendScriptCallback("load_state", m)
	w.G.SendScriptCallback("actor_on_first_update")
	return m
end

T.test("3 level change while the talk waits: a debt, once", function()
	local w, D, n, st = talk_world()
	st.window = true
	w:run(60000, 250)
	local sum = D.active().debt_sum
	travel(w)
	T.eq(count(D), 1)
	T.eq(D.debts_open()[1].sum, sum)
	w.G.task_manager.get_task_manager().task_info.revival_system_debt_1 = {}
	travel(w)
	T.eq(count(D), 1)
	T.eq(D.debts_open()[1].sum, sum, "not charged again")
end)

T.test("3 control: a free or answered talk leaves no debt at a level change", function()
	for _, k in ipairs{ "free", "answer" } do
		local w, D = talk_world()
		D.active()[k] = k == "free" and true or "paid"
		travel(w)
		T.eq(count(D), 0, k)
	end
end)

T.test("4 an invulnerable rescuer who turned hostile is never killed by the calculation", function()
	local w = base{ mcm = { ["revival_system/rescue/fight_mode"] = "calc" } }
	w:run(300)
	local f, g, e = man(w, 5, "us", 100), man(w, 7, "us", 300000), man(w, 10, "them", 100)
	w:e(f).invulnerable = true
	down(w, e)
	w:run(200)
	w:e(f).side = "them"
	w:run(6000)
	T.eq(w:e(f).alive, true)
	T.eq(w:e(e).alive, false, "the others are settled")
end)

local function psy_world()
	local w = base() local n = man(w, 5, "us") local psy = w.G.arszi_psy
	psy.on_game_start() psy.on_game_load() w:run(1000) return w, n, psy
end

T.test("5 plain Anomaly: a psy death that is not the storm's is rescued during a psi storm", function()
	local w, n, psy = psy_world()
	w.G.psi_storm_manager.is_started = function() return true end
	psy.set_psy_health(-0.5)
	run_until(w, function() return w:seq() or not w:actor():alive() end)
	T.ok(w:seq())
end)

T.test("6 plain Anomaly: a psi storm death is never rescued, also when the storm ends during the death scene", function()
	for _, ends in ipairs{ false, true } do
		local w, n, psy = psy_world()
		local on = true
		w.G.psi_storm_manager.is_started = function() return on end
		w:hit(w:actor(), w:actor(), { type = w.G.hit.telepatic, power = 1.5 })
		psy.set_psy_health(-0.5)
		w:run(1500)
		on = not ends
		run_until(w, function() return w:seq() or not w:actor():alive() end)
		T.ok(not w:seq(), "ends " .. tostring(ends))
	end
end)

T.test("7 saved by another mod after the failed rescue: what the death shut down is on again", function()
	local w = base()
	w:run(300)
	local n = man(w, 5, "us")
	local G = w.G
	G.move_effects = { MovementAllowed = true }
	G.RegisterScriptCallback("actor_on_before_death", function() G.move_effects.MovementAllowed = false end)
	down(w)
	w:run(1000)
	w:e(0).fake.kill = function()  -- the death event comes, then another mod saves him
		G.SendScriptCallback("actor_on_before_death", 0, { ret_value = true })
	end
	w:kill(n, n)
	run_until(w, function() return not w:seq() end, 60000)
	w:run(4000)
	T.eq(w:actor():alive(), true)
	T.eq(G.move_effects.MovementAllowed, true)
end)

return T.run()
