-- Offline tests for the calculated fight and the rescue price (tools\lua-test.ps1 -Mod revival-system).
-- In-game counterparts: autotest scenarios fight_calc, rivals_calc, refactor_1_7 (price factor, simulate).
local T = require("harness")

local fight = T.load_script("revival_system_fight")

local function pair(a, b)
	a.opp[#a.opp + 1] = b
	b.opp[#b.opp + 1] = a
end

T.test("hit_of stays within power * 0.2 .. 0.3", function()
	math.randomseed(1)
	for _ = 1, 1000 do
		local h = fight.hit_of(10000)
		T.ok(h >= 2000 and h <= 3000, "hit " .. h)
	end
	T.eq(fight.hit_of(0), 0)
end)

T.test("simulate: no opponents ends at once, nobody is hurt", function()
	local R = { fight.fighter(5000, 100, true), fight.fighter(5000, 100, true) }
	T.eq(fight.simulate(R, {}, 10), 2)
	T.eq(R[1].hp, 100); T.eq(R[2].hp, 100)
end)

T.test("simulate: 0 rounds changes nothing", function()
	local R, E = { fight.fighter(5000, 100, true) }, { fight.fighter(5000, 100) }
	fight.versus(R, E)
	T.eq(fight.simulate(R, E, 0), 1)
	T.eq(R[1].hp, 100); T.eq(E[1].hp, 100)
end)

T.test("simulate: a far stronger rescuer wins and is the killer", function()
	math.randomseed(7)
	local R, E = { fight.fighter(27000, 27000, true) }, { fight.fighter(1500, 1500) }
	fight.versus(R, E)
	T.eq(fight.simulate(R, E), 1)
	T.ok(E[1].hp <= 0, "enemy still alive")
	T.eq(E[1].killer, R[1])
end)

T.test("simulate: same seed, same result", function()
	local function run()
		math.randomseed(42)
		local R = { fight.fighter(6000, 6000, true), fight.fighter(4000, 4000, true) }
		local E = { fight.fighter(7000, 7000), fight.fighter(3000, 3000) }
		fight.versus(R, E)
		local n = fight.simulate(R, E)
		return n, R[1].hp, R[2].hp, E[1].hp, E[2].hp
	end
	local a = { run() }
	local b = { run() }
	for i = 1, #a do T.eq(b[i], a[i], "value " .. i) end
end)

-- 0.6.45: rescuers hostile to each other fight it out; exactly one walks away (a dead rival never hits back)
T.test("simulate: rivals leave exactly one survivor", function()
	for seed = 1, 50 do
		math.randomseed(seed)
		local a, b = fight.fighter(5000, 5000, true), fight.fighter(5000, 5000, true)
		pair(a, b)
		local n = fight.simulate({ a, b }, {})
		T.eq(n, 1, "seed " .. seed)
		local dead = a.hp > 0 and b or a
		T.ok(dead.killer == a or dead.killer == b, "seed " .. seed .. ": killer not set")
	end
end)

-- rescue / buy-back price factor by goodwill: 1 - goodwill / 6000, clamped to 0.75 .. 1.25
local goodwill = 0
local dialog = T.load_script("revival_system_dialog", {
	relation_registry = { community_goodwill = function() return goodwill end },
})
T.test("price_factor: goodwill -> 0.75 .. 1.25", function()
	local cases = { { 0, 1 }, { 1500, 0.75 }, { 3000, 0.75 }, { -1500, 1.25 }, { -6000, 1.25 }, { 600, 0.9 }, { -600, 1.1 } }
	for _, c in ipairs(cases) do
		goodwill = c[1]
		T.near(dialog.price_factor("stalker"), c[2], 1e-9, "goodwill " .. c[1])
	end
	goodwill = nil   -- community_goodwill returning nil counts as 0
	T.eq(dialog.price_factor("stalker"), 1)
end)

-- 1.10.0: two distances and the enemy who joins by a hit. A line of people at x metres from the player.
local ENEMY, NEUTRAL, FRIEND = 2, 1, 0
local function world(list)
	local objs, actor, hooks = {}, { rel = {} }, {}
	for i, d in ipairs(list) do
		local o = { mem = d.mem or 0, health = 1 }
		function o.id() return i end
		function o.alive() return true end
		function o.position() return { distance_to_sqr = function() return d.x * d.x end } end
		function o.relation(_, who) return who == actor and d.rel or (d.rel == ENEMY) ~= (list[who:id()].rel == ENEMY) and ENEMY or FRIEND end
		function o.has_info() return d.comp or false end
		function o.wounded() return false end
		function o.critically_wounded() return false end
		function o.character_community() return "stalker" end
		function o.memory_time() return o.mem end
		function o.character_rank() return 1000 end
		function o.rank() return 1000 end
		function o.set_health_ex(self, h) self.health = h end
		objs[i] = o
	end
	local env = T.load_script("revival_system_fight", {
		AC_ID = 0, db = { actor = actor }, time_global = function() return 1000 end,
		game_object = { friend = FRIEND, neutral = NEUTRAL, enemy = ENEMY },
		IsStalker = function(o) return o ~= nil and o ~= actor end, IsMonster = function() return false end,
		get_object_story_id = function() return nil end,
		RegisterScriptCallback = function(name, f) hooks[name] = f end,
		revival_system_log = { log = function() end },
		level = { object_by_id = function(id) return objs[id] end,
			iterate_nearest = function(_, r, f) for i, d in ipairs(list) do if d.x <= r then f(objs[i]) end end end },
	})
	return env, objs, hooks
end
local function ids(t) table.sort(t) return table.concat(t, ",") end

T.test("pick_sides: enemies by radius, others by their own distance, companions up to 150 m", function()
	local list = { { x = 50, rel = ENEMY }, { x = 70, rel = ENEMY }, { x = 50, rel = FRIEND }, { x = 70, rel = FRIEND },
		{ x = 90, rel = NEUTRAL }, { x = 140, rel = FRIEND, comp = true }, { x = 160, rel = FRIEND, comp = true } }
	local fight2 = world(list)
	local s = fight2.pick_sides({}, 60, 100, nil, nil, true, { rescue_radius = 80 })
	T.eq(ids(s.enemies), "1") T.eq(ids(s.rescuers), "3,4,6")
	s = fight2.pick_sides({}, 60, 100, nil, nil, true, { rescue_radius = 60 })
	T.eq(ids(s.rescuers), "3,6") -- the rescuer distance may be the smaller one
	s = fight2.pick_sides({}, 150, 100, nil, nil, true, { rescue_radius = 60 })
	T.eq(ids(s.enemies), "1,2") T.eq(ids(s.rescuers), "3,6")
end)

T.test("pick_sides: seen or heard = up to 150 m, only who noticed the player or is very close", function()
	local fight2 = world({ { x = 10, rel = ENEMY }, { x = 14, rel = FRIEND }, { x = 40, rel = FRIEND },
		{ x = 145, rel = FRIEND, mem = 500 }, { x = 155, rel = FRIEND, mem = 500 } })
	local s = fight2.pick_sides({}, 60, 100, nil, nil, true, { since = 400, rescue_radius = fight2.RESCUE_R_MAX, found_r = 15 })
	T.eq(ids(s.rescuers), "2,4")
end)

T.test("an enemy from outside the radius joins once, by a hit on a rescuer", function()
	local fight2, objs, hooks = world({ { x = 50, rel = ENEMY }, { x = 90, rel = ENEMY }, { x = 20, rel = FRIEND }, { x = 30, rel = NEUTRAL } })
	local s = fight2.pick_sides({}, 60, 0, nil, nil, true, { rescue_radius = 80 })
	T.eq(#fight2.take_joined(), 0) -- no fight yet
	fight2.start(s, 2)
	fight2.begin_real()
	local hit = hooks.npc_on_before_hit
	local function shot(to, from)
		local shit = { draftsman = objs[from], power = 1 }
		hit(objs[to], shit)
		return shit.power
	end
	shot(1, 2) shot(3, 4)
	T.eq(#fight2.take_joined(), 0) -- hits on others, or by someone who is no enemy
	T.eq(shot(3, 2), 0.5) -- the rescuer still takes half
	shot(3, 2)
	T.eq(ids(fight2.take_joined()), "2")
	T.eq(#fight2.take_joined(), 0)
	T.eq(shot(2, 3), 2) -- and deals double damage to him
	T.eq(fight2.add_enemy(2), false)
	hit(objs[3], { power = 1 }) -- nobody's hit (fall, anomaly)
end)

return T.run()
