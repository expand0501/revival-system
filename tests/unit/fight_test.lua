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

return T.run()
