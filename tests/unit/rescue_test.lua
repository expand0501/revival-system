-- Offline tests for the end of the real fight and who may finish the player (tools\lua-test.ps1 -Mod revival-system).
-- 2.0.0, findings 1 and 2 of docs\reviews\2026-12-24-review-1.10.0.md.
local T = require("harness")

local ENEMY = 2
local now, online, offline, hooks

local function npc(id, x)
	local o = { health = 1 }
	function o.id() return id end
	function o.alive() return true end
	function o.position()
		return { x = x, distance_to_sqr = function(_, b) return (x - b.x) ^ 2 end, distance_to = function(_, b) return math.abs(x - b.x) end }
	end
	function o.relation() return ENEMY end
	function o.has_info() return false end
	function o.wounded() return false end
	function o.critically_wounded() return false end
	function o.best_enemy() return nil end
	function o.best_weapon() return {} end
	function o.enable_memory_object() end
	function o.level_vertex_id() return 0 end
	function o.rank() return 1000 end
	function o.character_rank() return 1000 end
	function o.character_name() return "npc" .. id end
	function o.section() return "stalker" end
	return o
end

-- rescuer 1, enemies as listed; near = ids the radius scan finds. Returns the rescue, finish and fight parts and seq.
local function world(enemies, near, cfg)
	now, online, offline, hooks = 5000, { [1] = npc(1, 10) }, {}, {}
	for _, id in ipairs({ 2, 9 }) do online[id] = npc(id, id * 10) end
	local env = {
		AC_ID = 0, db = { actor = npc(0, 0) }, time_global = function() return now end,
		game_object = { friend = 0, neutral = 1, enemy = ENEMY },
		level = { object_by_id = function(id) return online[id] end, remove_pp_effector = function() end,
			iterate_nearest = function(_, _, f) for _, id in ipairs(near) do f(online[id]) end end },
		alife = function() return { object = function(_, id) return offline[id] end } end,
		IsStalker = function() return true end, IsMonster = function() return false end, IsWounded = function() return false end,
		IsWeapon = function() return true end, IsMelee = function() return false end,
		character_community = function() return "bandit" end, get_object_story_id = function() return nil end,
		RegisterScriptCallback = function(name, f) hooks[name] = f end, UnregisterScriptCallback = function() end,
		revival_system_log = { log = function() end, errf = error, NO_NODE = 1 },
		revival_system_dialog = { kill_fee = function() return 0 end },
	}
	local fight = T.load_script("revival_system_fight", env)
	env.revival_system_fight = fight
	local fin = T.load_script("revival_system_finish", env)
	env.revival_system_finish = fin
	local rescue = T.load_script("revival_system_rescue", env)
	local core = { cfg = cfg or { stall_calc = false, radius = 60, finish_lost = true, finish_mutants = true, calc_black = 0 },
		FAILED = { lost = true } }
	fin.bind(core) rescue.bind(core)
	local seq = { rescuers = { 1 }, enemies = enemies, blind = {}, fight = "real", t_fight = 4000, t_start = 4000, t_limit = 30000 }
	fin.set_seq(seq) rescue.set_seq(seq)
	fight.start({ rescuers = seq.rescuers, enemies = seq.enemies }, 1)
	fight.begin_real()
	return rescue, fin, fight, seq, env
end

local function go_offline(id)
	online[id] = nil
	offline[id] = { clsid = function() end, alive = function() return true end }
end

T.test("only an offline rescuer left, enemy here: open until the time is up, then lost", function()
	local rescue, _, _, seq = world({ 2 }, {})
	rescue.update_fight(now)
	T.eq(seq.fight, "real")
	go_offline(1)
	rescue.update_fight(now)
	T.eq(seq.fight, "real")
	rescue.update_fight(4000 + 30000)
	T.eq(seq.fight, "done") T.eq(seq.outcome, "lost")
end)

T.test("only an offline rescuer left, enemy here: lost after the time without hits", function()
	local rescue, _, _, seq = world({ 2 }, {}, { stall_calc = true, stall_time = 8, radius = 60, calc_black = 0 })
	go_offline(1)
	rescue.update_fight(4000 + 7999)
	T.eq(seq.fight, "real")
	rescue.update_fight(4000 + 8000)
	T.eq(seq.outcome, "lost")
end)

T.test("an offline rescuer who comes back goes on fighting", function()
	local rescue, _, _, seq = world({ 2 }, {})
	local o = online[1]
	go_offline(1)
	rescue.update_fight(now)
	online[1] = o
	rescue.update_fight(now + 500)
	T.eq(seq.fight, "real")
	online[2] = nil
	rescue.update_fight(now + 1000)
	T.eq(seq.outcome, "won")
end)

T.test("only an offline rescuer left and no enemy: won; rescuer gone for good: lost", function()
	local rescue, _, _, seq = world({ 2 }, {})
	go_offline(1)
	online[2] = nil
	rescue.update_fight(now)
	T.eq(seq.outcome, "won")
	rescue, _, _, seq = world({ 2 }, {})
	online[1] = nil
	rescue.update_fight(now)
	T.eq(seq.outcome, "lost")
end)

T.test("an enemy who walked in can finish the player, listed once", function()
	local rescue, fin, _, seq, env = world({}, { 9 })
	rescue.scan_enemies()
	rescue.scan_enemies()
	T.eq(table.concat(seq.enemies, ","), "9")
	seq.outcome = "lost"
	T.eq((fin.pick("lost", env.db.actor)), 9)
end)

T.test("an enemy already on the list is not added again", function()
	local rescue, _, fight, seq = world({}, { 9 })
	seq.enemies[1] = 9 -- the fight refused him at first
	rescue.scan_enemies()
	T.eq(table.concat(seq.enemies, ","), "9")
	T.eq(fight.add_enemy(9), false)
end)

T.test("an enemy who joined by a hit just before the fight was lost can finish the player", function()
	local rescue, fin, _, seq, env = world({}, {})
	hooks.npc_on_before_hit(online[1], { draftsman = online[9], power = 1 })
	online[1] = nil -- that hit killed him; no scan ran in between
	rescue.update_fight(now)
	T.eq(seq.outcome, "lost")
	T.eq(table.concat(seq.enemies, ","), "9")
	T.ok(seq.blind[9], "still sees the player")
	T.eq((fin.pick("lost", env.db.actor)), 9)
end)

-- 2.0.1, finding 2 of docs\reviews\2026-12-25-review-2.0.0.md; every npc of world() is hostile to the player
T.test("disguise: the last online rescuer turned hostile, one offline: the real fight stays open, then lost", function()
	local rescue, _, fight, seq = world({ 2 }, {})
	online[3] = npc(3, 20)
	seq.rescuers = { 1, 3 }
	fight.start({ rescuers = { 1, 3 }, enemies = { 2 } }, 1)
	go_offline(3)
	T.eq(rescue.check_disguise(), false)
	rescue.update_fight(now)
	T.eq(seq.fight, "real")
	rescue.update_fight(4000 + 30000)
	T.eq(seq.outcome, "lost")
end)

T.test("disguise: nobody offline: exposed; one offline, the fight is over: the rescue goes on (review 2027-01-01, 9 b)", function()
	local rescue = world({ 2 }, {})
	T.eq(rescue.check_disguise(), true)
	local rescue2, _, fight, seq = world({ 2 }, {})
	online[3] = npc(3, 20)
	seq.rescuers, seq.fight = { 1, 3 }, "done"
	fight.start({ rescuers = { 1, 3 }, enemies = { 2 } }, 1)
	go_offline(3)
	T.eq(rescue2.check_disguise(), false)
end)

return T.run()
