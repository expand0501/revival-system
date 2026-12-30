-- Offline tests for 2.0.1 (tools\lua-test.ps1 -Mod revival-system), docs\reviews\2026-12-25-review-2.0.1-second.md:
-- start dialogs of debts and thieves against the meet manager, a thief left before his last answer, a script error
-- after a successful rescue. The MCM findings: tools\lua-test\mcm_balance_test.lua.
local T = require("harness")

local ENEMY, NEUTRAL = 2, 1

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

local function npc(id)
	local o = { dialog = "default", rel = NEUTRAL, talking = false, wounded = false, sets = 0 }
	function o.id() return id end
	function o.alive() return true end
	function o.is_talking() return o.talking end
	function o.character_name() return "npc" .. id end
	function o.general_goodwill() return 0 end
	function o.name() return "npc" .. id end
	function o.relation() return o.rel end
	function o.set_start_dialog(_, d) o.dialog = d end
	function o.restore_default_start_dialog() o.dialog = "default" end
	function o.force_set_goodwill() o.rel = ENEMY o.sets = o.sets + 1 end
	return o
end

-- the first update of xr_meet's manager: "nil" differs from its empty start value
local function meet_first_update(o) o:restore_default_start_dialog() end

local function debt_world()
	local o = npc(7)
	local hour = { diffSec = function() return 0 end }
	local env = {
		db = { actor = npc(0), storage = {} }, level = { object_by_id = function(id) return id == 7 and o or nil end },
		alife = function() return { object = function() return o end } end,
		alife_object = function() return o end, IsWounded = function(n) return n.wounded end,
		game = { get_game_time = function() return hour end, translate_string = function(s) return s end },
		task_functor = {}, task_status_functor = {}, xr_effects = {}, RegisterScriptCallback = function() end,
		revival_system_log = { log = function() end, errf = error, ctime = function() return hour end, ENEMIES = -1000 },
		relation_registry = { get_general_goodwill_between = function() return 0 end }, AC_ID = 0,
	}
	local d = T.load_script("revival_system_dialog", env)
	d.on_game_start()
	local id, status = next(env.task_status_functor)
	local debts = upvalue(status, "debts")
	debts[1] = { id = 7, sname = "npc7", name = "npc7", sum = 100, h = 72, t = {} }
	return o, function() return status(nil, "revival_system_debt_1") end, id
end

T.test("debt: his dialog is ours in either order with the meet manager", function()
	local o, check, DEBT = debt_world()
	T.eq(check(), nil)
	T.eq(o.dialog, DEBT)
	meet_first_update(o)
	T.eq(o.dialog, "default")
	check()
	T.eq(o.dialog, DEBT)
end)

T.test("debt: nothing is set while he talks or is wounded", function()
	local o, check, DEBT = debt_world()
	o.wounded, o.dialog = true, "dm_surrender_dialog"
	check()
	T.eq(o.dialog, "dm_surrender_dialog")
	o.wounded, o.talking = false, true
	check()
	T.eq(o.dialog, "dm_surrender_dialog")
	o.talking = false
	check()
	T.eq(o.dialog, DEBT)
end)

local function thief(turned)
	local o = npc(5)
	local actor = npc(0)
	local b = T.load_script("revival_system_buyback", {
		db = { actor = actor }, level = { object_by_id = function(id) return id == 5 and o or nil end },
		game_object = { enemy = ENEMY, neutral = NEUTRAL }, IsStalker = function() return true end, IsWounded = function() return false end,
		dialogs = { who_is_npc = function(_, n) return n end },
		revival_system_log = { log = function() end },
		revival_system_stash = { is_valid = function() return true end },
		revival_system_dialog = { busy_with = function() return false end, restore_start_dialog = function(n) n.dialog = "own" end },
	})
	local rec = { id = 1, stolen = { id = 5, name = "npc5", signal = true, turned = turned } }
	return b, o, rec, actor
end

T.test("thief: his offer is there in either order with the meet manager", function()
	local b, o, rec = thief()
	b.update({ rec })
	T.eq(o.dialog, "revival_system_buyback")
	meet_first_update(o)
	b.update({ rec })
	T.eq(o.dialog, "revival_system_buyback")
	b.update({})
	T.eq(o.dialog, "own")
end)

T.test("thief: talk closed after the failed threat, he turns hostile once the talk is over, only once", function()
	local b, o, rec = thief()
	b.update({ rec })
	rec.stolen.turned, o.talking = true, true
	b.update({ rec })
	T.eq(o.rel, NEUTRAL)
	o.talking = false
	b.update({ rec })
	T.eq(o.rel, ENEMY)
	T.eq(o.dialog, "own")
	o.rel = NEUTRAL  -- a later peace
	b.update({ rec })
	T.eq(o.sets, 1)
	T.eq(o.rel, NEUTRAL)
	T.eq(o.dialog, "own")
end)

T.test("thief: hostile already in a save made before 2.0.1: only marked, goodwill not set again", function()
	local b, o, rec = thief(true)
	o.rel = ENEMY
	b.update({ rec })
	T.eq(o.sets, 0)
	T.eq(rec.stolen.turned, "done")
end)

T.test("thief: the last answer picked: hostile at once, not again later", function()
	local b, o, rec, actor = thief()
	b.update({ rec })
	rec.stolen.turned = true
	b.on_hostile(actor, o)
	T.eq(o.rel, ENEMY)
	b.update({ rec })
	T.eq(o.sets, 1)
end)

-- a tick of the core whose stage function fails. opts.broken: name of an upvalue function of finish() that fails too
local function broken_tick(seq, opts)
	opts = opts or {}
	local r = { deaths = 0, revived = 0, settled = 0, errors = {} }
	local actor = { health = 1 }
	function actor.alive() return true end
	function actor.set_health_ex(_, h) actor.health = h end
	function actor.is_talking() return false end
	function actor.item_in_slot() return nil end
	function actor.change_health() end
	function actor.disable_hit_marks() return false end
	local input = false
	local core = T.load_script("aaa_revival_system", {
		db = { actor = actor }, time_global = function() return 100000 end, printf = function() end,
		level = setmetatable({ enable_input = function() input = true end, object_by_id = function() return nil end }, { __index = function() return function() end end }),
		SendScriptCallback = function(n) if n == "revival_system_on_revived" then r.revived = r.revived + 1 end end,
		revival_system_log = { log = function() end, info = function() end, CAUSES = {},
			errf = function(f, ...) r.errors[#r.errors + 1] = string.format(f, ...) end },
		revival_system_balance = { presets = { normal = {} }, fixed = {} },
	})
	local wake_deferred = upvalue(core.on_wake_anim_end, "wake_end_deferred")
	local failed = upvalue(wake_deferred, "tick_failed")
	local wake = upvalue(failed, "wake_after_error")
	local finish = upvalue(wake, "finish")
	local set_seq = upvalue(failed, "set_seq")
	for _, part in ipairs({ "fx", "hud", "saves", "fin", "rescue" }) do upvalue(set_seq, part, T.permissive(part)) end
	local saves = upvalue(set_seq, "saves")
	saves.settle_ironman = function() r.settled = r.settled + 1 end
	upvalue(set_seq, "hud").news_hidden = function() return false end
	local apply = upvalue(wake, "apply_wake_conditions")
	upvalue(apply, "limbs_part", { restore_limbs = function() end })
	local cfg = upvalue(upvalue(apply, "wake_health"), "cfg")
	cfg.wake_health, cfg.news_hide, cfg.debug = 20, 0, false
	upvalue(failed, "die", function() r.deaths = r.deaths + 1 set_seq(nil) end)
	upvalue(finish, "start_dialog", function() end)
	if opts.cleanup_fails then upvalue(finish, "cleanup", function() error("bad cleanup") end) upvalue(wake, "cleanup", function() error("bad cleanup") end) end
	seq.cause, seq.enemies, seq.rescuers, seq.vol = "shot", {}, {}, 1
	if opts.changing then
		upvalue(failed, "changing_level", true)
		upvalue(failed, "pending", { v = 1 })
	else
		set_seq(seq)
	end
	failed(seq, opts.stage or seq.stage, "boom")
	r.health, r.input, r.seq = actor.health, input, upvalue(set_seq, "seq")
	r.pending, r.changing = upvalue(failed, "pending"), upvalue(failed, "changing_level")
	return r
end

T.test("script error after a successful rescue: awake with the wake-up health, counted once", function()
	for _, stage in ipairs({ "black", "road", "carried" }) do
		local r = broken_tick({ stage = stage, outcome = "won" })
		T.eq(r.deaths, 0, stage) T.eq(r.revived, 1, stage) T.eq(r.settled, 1, stage)
		T.near(r.health, 0.2, 1e-6, stage) T.eq(r.input, true, stage) T.eq(r.seq, nil, stage)
	end
	local r = broken_tick({ stage = "wake", outcome = "none" })
	T.eq(r.deaths, 0) T.eq(r.revived, 1) T.eq(r.seq, nil)
end)

T.test("script error while still down or with the rescue lost: the real death as before", function()
	T.eq(broken_tick({ stage = "knock" }).deaths, 1)
	T.eq(broken_tick({ stage = "black", outcome = "luck" }).deaths, 1)
	T.eq(broken_tick({ stage = "road", outcome = "lost" }).deaths, 1)
end)

T.test("script error in the start of the wake-up of a quick revival: awake", function()
	T.eq(broken_tick({ stage = "knock", outcome = "won", quick_done = true }).deaths, 0)
end)

T.test("the level change itself fails: awake here, no carry left in the save, Ironman not settled twice", function()
	local r = broken_tick({ stage = "black", outcome = "won", settled = true, carried = { minutes = 5 } }, { changing = true })
	T.eq(r.deaths, 0) T.eq(r.revived, 1) T.eq(r.settled, 0)
	T.eq(r.pending, nil) T.eq(r.changing, false) T.eq(r.seq, nil) T.eq(r.input, true)
end)

T.test("the clean-up fails as well: input comes back, the sequence is over", function()
	local r = broken_tick({ stage = "wake", outcome = "won" }, { cleanup_fails = true })
	T.eq(r.deaths, 0) T.eq(r.input, true) T.eq(r.seq, nil) T.eq(#r.errors, 2)
end)

return T.run()
