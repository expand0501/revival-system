-- Offline tests for 2.0.1 (tools\lua-test.ps1 -Mod revival-system), findings 2 and 3 of
-- docs\reviews\2026-12-25-review-2.0.1.md: every arm, leg, torso and head bone has its limb; a death cancelled during
-- the wake-up keeps the wake-up health.
local T = require("harness")

-- bones 2 to 45 of the stalker skeleton, first and last of each limb
local RANGES = { { 2, 2, "torso" }, { 3, 6, "leftleg" }, { 7, 10, "rightleg" }, { 11, 13, "torso" }, { 14, 19, "head" },
	{ 20, 32, "leftarm" }, { 33, 45, "rightarm" } }

local function each_bone(f)
	local n = 0
	for _, r in ipairs(RANGES) do
		for bone = r[1], r[2] do
			f(bone, r[3])
			n = n + 1
		end
	end
	T.eq(n, 44)
end

local function upvalue(fn, name, value)
	for i = 1, 60 do
		local n, v = debug.getupvalue(fn, i)
		if not n then break end
		if n == name then
			if value ~= nil then debug.setupvalue(fn, i, value) end
			return v
		end
	end
	error("no upvalue " .. name)
end

T.test("full limb fix: bones 2 to 45 hurt their own limb, others stay with BHS", function()
	local last_damaged_hitbox
	local bhs = { health = { head = 1, torso = 1, leftarm = 1, rightarm = 1, leftleg = 1, rightleg = 1 } }
	bhs.actor_on_hit_callback = function() last_damaged_hitbox = "random" end
	local fix = T.load_script("../../01 Full limb fix/gamedata/scripts/revival_system_limb_fix",
		{ zzz_player_injuries = bhs, printf = function() end })
	fix.on_game_start()
	each_bone(function(bone, limb)
		last_damaged_hitbox = nil
		bhs.actor_on_hit_callback(bone)
		T.eq(last_damaged_hitbox, limb)
	end)
	for _, bone in ipairs({ 0, 46, 65535 }) do
		bhs.actor_on_hit_callback(bone)
		T.eq(last_damaged_hitbox, "random")
	end
end)

T.test("knockdown: bones 2 to 45 count for their own limb", function()
	local now = 0
	local bhs = { health = { head = 90, torso = 90, leftarm = 90, rightarm = 90, leftleg = 90, rightleg = 90 },
		maxhp = { head = 100, torso = 100, leftarm = 100, rightarm = 100, leftleg = 100, rightleg = 100 }, timedhp = {} }
	local wrong
	bhs.recieved_damage = function() bhs.health[wrong] = bhs.health[wrong] - 1 end
	local limbs = T.load_script("revival_system_limbs", { zzz_player_injuries = bhs, db = { actor = { health = 1 } },
		time_global = function() return now end,
		revival_system_log = { log = function() end, errf = error } })
	limbs.bind({ cfg = { limb_bone = true } })
	limbs.patch_limbs()
	each_bone(function(bone, limb)
		now = now + 1000
		wrong = limb == "torso" and "leftarm" or "torso"  -- BHS's random redirect
		bhs.recieved_damage(1, bone)
		local r = limbs.limbs_now(now, 100)
		T.eq(r.hurt[limb], true)
		T.eq(r.hurt[wrong], nil)
	end)
end)

T.test("a death cancelled while waking keeps the wake-up health, full in the other stages", function()
	local handler, health
	local core = T.load_script("aaa_revival_system", {
		db = { actor = { set_health_ex = function(_, h) health = h end } },
		RegisterScriptCallback = function(name, f) if name == "actor_on_before_death" then handler = f end end,
	})
	upvalue(core.late_start, "saves", T.permissive("saves"))
	upvalue(core.late_start, "hud", T.permissive("hud"))
	local limbs = 0
	core.late_start()  -- registers the handler
	upvalue(handler, "limbs_part", { restore_limbs = function() limbs = limbs + 1 end })
	upvalue(upvalue(handler, "wake_health"), "cfg").wake_health = 20
	for stage, want in pairs({ wake = 0.2, knock = 1, black = 1, road = 1, carried = 1 }) do
		upvalue(handler, "seq", { stage = stage })
		local flags = {}
		handler(0, flags)
		T.eq(flags.ret_value, false)
		T.eq(health, want)
	end
	T.eq(limbs, 1)  -- 2.0.1: Body Health System's reset taken back, in stage "wake" only
end)

return T.run()
