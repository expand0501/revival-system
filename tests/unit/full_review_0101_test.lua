-- Offline tests for the findings of docs\reviews\2027-01-01-full-review.md (tools\lua-test.ps1 -Mod revival-system).
-- The number in each name is the finding. All of them fail on the code before the fixes, except the ones called "control".
-- Finding 9 b: rescue_test.lua, "disguise".
local T, S = require("harness"), require("setup_mod")
local up = S.up
local SRC = os.getenv("LUA_TEST_SRC")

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
local function die_now(w) w:e(0).health = 0 w:actor():kill(w:actor()) end

T.test("1 death in a radiation field: radiation, bleeding, or the shot before it, never the field", function()
	for _, c in ipairs{ { "radiation", 0.9, 0 }, { "bleeding", 0, 0.5 }, { "stalker", 0.9, 0, true } } do
		local w = base()
		w:run(5000)
		man(w, 5, "us")
		local e, z = man(w, 10, "them"), man(w, 1)
		local anomaly = w.G.IsAnomaly
		w.G.IsAnomaly = function(o, ...) return o and o.id and o:id() == z:id() or anomaly(o, ...) end
		local st = w.G.IsStalker
		w.G.IsStalker = function(o, ...) if o and o.id and o:id() == z:id() then return false end return st(o, ...) end
		local a = w:e(0)
		a.stats.Radiation, a.stats.Bleeding = c[2], c[3]
		if c[4] then w:hit(w:actor(), e, { power = 0.2 }) end
		w:hit(w:actor(), z, { type = w.G.hit.radiation, power = 0.1 })
		local detect = S.find(w.G.aaa_revival_system, "detect_cause")
		a.health = 0
		T.eq((detect(0)), c[1])
	end
end)

T.test("2 every phrase with followers has one that is always there, also with a thief about to turn", function()
	local f = assert(io.open(SRC .. "/../configs/gameplay/dialogs_revival_system.xml"))
	local xml = f:read("*a") f:close()
	local d = xml:match('<dialog id="revival_system_buyback">(.-)</dialog>')
	local phrases = {}
	for id, body in d:gmatch('<phrase id="(%d+)">(.-)</phrase>') do phrases[id] = body end
	for _, hostile in ipairs{ false, true } do
		for id, body in pairs(phrases) do
			local n, ok = 0, false
			for nx in body:gmatch("<next>(%d+)</next>") do
				n = n + 1
				local pre = phrases[nx]:match("<precondition>[%w_]+%.([%w_]+)</precondition>")
				-- can_pay, can_bargain, can_threaten may always be false
				ok = ok or not pre or pre == "not_hostile" and not hostile or pre == "is_hostile" and hostile
			end
			-- 8 (his answer to a bargain) comes only after can_bargain: never with a thief about to turn
			T.ok(n == 0 or ok or hostile and id == "8", "phrase " .. id .. " hostile " .. tostring(hostile))
		end
	end
end)

-- a stolen backpack; gvx(gv) = the level of a graph vertex
local function stolen()
	local w = base()
	local G = w.G
	local ST = G.revival_system_stash
	local box = w:entity{ section = "inv_backpack", at = { 0, 0, 0 }, online = false }
	box.class = "cse_alife_item"
	local e = w.ids[box.id]
	e.section = up(up(ST.is_valid, "valid"), "BOX_SECTION")
	local shown = {}
	ST.alife = function() return { set_switch_online = function(_, id, on) shown[id] = on end } end
	ST.alife_object = function(id) return w:server(id) end
	ST.game_graph = function() return { valid_vertex_id = function() return true end,
		vertex = function(_, gv) return { level_id = function() return math.floor(gv / 100) end } end } end
	ST.begin(box.id, G.vector():set(0, 0, 0), nil, nil)
	local rec = ST.info(box.id)
	rec.stolen = { id = 999, x = 0, y = 0, z = 0, gv = 110, lv = 1 }
	return w, ST, rec, e, shown
end

T.test("3 the engine corrects the graph vertex of a hidden box: the record stays; another level: not ours", function()
	local _, ST, rec, e = stolen()
	e.gvid = 110
	T.eq(ST.is_valid(rec), true, "control")
	e.gvid = 111
	T.eq(ST.is_valid(rec), true)
	e.gvid = 210
	T.eq(ST.is_valid(rec), false)
end)

T.test("3 a record that is dropped leaves no hidden box", function()
	local _, ST, rec, e, shown = stolen()
	e.gvid, e.at = 110, { 500, 0, 0 }
	ST.apply_online()
	T.eq(ST.info(rec.id), nil)
	T.eq(shown[rec.id], true)
end)

T.test("4 a savior held for the player ignores danger, but not a grenade; free again afterwards", function()
	local w = base()
	local n = man(w, 3, "us")
	local H = w.G.revival_system_help
	local function danger() local fl = { ret_value = true } w.G.SendScriptCallback("npc_on_eval_danger", n, fl) return fl.ret_value end
	H.set_target(n:id(), nil, "stay")
	T.eq(danger(), false)
	w:e(n).fake.best_danger = function() return { type = function() return w.G.danger_object.grenade end } end
	T.eq(danger(), true, "grenade")
	w:e(n).fake.best_danger = function() end
	H.set_target(n:id(), 1, "finish")
	T.eq(danger(), true, "a finisher")
	H.set_target(n:id(), nil, "stay")
	H.clear()
	T.eq(danger(), true, "released")
end)

-- SndShockEffector (ActorEffector.cpp): keeps the volume, x 0.1, raised in the second half, the kept one written at the end
local function sound_world()
	local now, vol, sets, fxs = 10000, 1, {}, nil
	local env = {
		time_global = function() return now end, hit = { explosion = 9 }, db = { actor = { alive = function() return true end } },
		level = { get_snd_volume = function() return vol end, set_snd_volume = function(v) vol = v sets[#sets + 1] = { now, v } end },
		revival_system_log = { log = function() end, errf = error },
	}
	local fx = T.load_script("revival_system_fx", env)
	local s = { fx = fx, sets = sets }
	function s.vol() return vol end
	function s.boom(down, len)
		if not fxs then fxs = { kept = vol, t = now, len = len } vol = vol * 0.1 end
		fx.note_shock({ type = 9, power = 1 }, down)
	end
	function s.frame(ms)
		now = now + ms
		if fxs then
			local y = 2 * (now - fxs.t) / fxs.len - 1
			if now - fxs.t > fxs.len then vol = fxs.kept fxs = nil
			elseif y > 0 then vol = y * fxs.kept * 0.9 + fxs.kept * 0.1 end
		end
	end
	return s
end

T.test("5 explosion: the volume isn't ours until the engine's deafening is over, then it is, before and while down", function()
	for _, down in ipairs{ false, true } do
		local s = sound_world()
		if not down then s.boom(false, 4000) end
		s.fx.shock_reset()
		s.fx.set_seq({ vol = 1 })
		if down then s.fx.set_world_volume(0.6) s.frame(100) s.boom(true, 4000) end
		-- what is heard: the engine's frames, ours only after every third one
		local last = s.vol()
		for n = 1, 230 do  -- 3.7 s of 4
			s.frame(16)
			if n % 3 == 0 then s.fx.set_world_volume(0.5) end
			T.ok(s.vol() >= last - 1e-6, "no jump down after " .. n * 16 .. " ms")
			last = s.vol()
		end
		for _ = 1, 20 do s.frame(16) end
		for _ = 1, 5 do s.frame(33) s.fx.set_world_volume(0.5) end
		T.near(s.vol(), 0.5, 1e-6, "ours again")
	end
end)

T.test("5 control: no explosion, every volume is ours", function()
	local s = sound_world()
	s.fx.set_seq({ vol = 1 })
	s.fx.set_world_volume(0.3)
	T.near(s.vol(), 0.3, 1e-6)
end)

T.test("6 the knockdown's heartbeat ends when the map opens", function()
	local w = base()
	local G = w.G
	w:run(300)
	local n = man(w, 5, "us")
	die_now(w)
	w:run(300)
	local s = w:seq()
	T.ok(s, "down")
	s.savior = n:id()
	local stopped = 0
	local stop = G.revival_system_fx.stop_sounds
	G.revival_system_fx.stop_sounds = function(...) stopped = stopped + 1 return stop(...) end
	G.revival_system_road.begin = function() return true end
	G.revival_system_carry.minutes = function() return 30 end
	G.revival_system_places.label = function() return "x" end
	local begin = up(up(S.find(G.aaa_revival_system, "STAGES").black, "carry_or_wake"), "road_begin")
	T.eq(begin({ level = "l", name = "n", smart = "s" }), true)
	T.eq(stopped, 1)
end)

T.test("7 theft and beacon count the hours of a level change, once; a save without a clock starts at 0", function()
	for _, old in ipairs{ false, true } do
		local w = base()
		local G = w.G
		local min = 1000
		local real = G.game.get_game_time
		G.game = setmetatable({ get_game_time = function() return w:ctime(min) end }, { __index = G.game })
		G.utils_data.CTime_to_table = function(t) return { at = min } end
		G.revival_system_log.ctime = function(t) return t and t.at and w:ctime(t.at) or nil end
		for _, n in ipairs{ "revival_system_theft", "revival_system_beacon" } do
			G[n].game, G[n].utils_data = G.game, G.utils_data
		end
		local TH, BE = G.revival_system_theft, G.revival_system_beacon
		local update = up(TH.on_game_start, "actor_on_update")
		local got, drained = {}, {}
		up(update, "hourly", function(_, h) got[#got + 1] = h end)
		G.revival_system_stash.list = function() return { {} } end
		G.revival_system_buyback.update = function() end
		up(update, "check_gone", function() end)
		local bu = up(BE.on_game_start, "actor_on_update")
		up(bu, "drain", function(_, h) drained[#drained + 1] = h end)
		local has = w:e(0).fake
		has.object = function(_, sec) return sec == "revival_system_beacon" and {} or nil end
		w.now = w.now + 60000
		update() bu()
		local m = {}
		G.SendScriptCallback("save_state", m)
		if old then
			m.revival_system_theft = nil
			if m.revival_system_beacon then m.revival_system_beacon.t = nil end
		end
		G.SendScriptCallback("actor_on_net_destroy")
		G.SendScriptCallback("load_state", m)
		min = min + 9 * 60
		G.SendScriptCallback("actor_on_first_update")
		update()
		T.eq(#got, 0, "not before the boxes near the player are online")
		drained = {}
		up(bu, "drain", function(_, h) drained[#drained + 1] = h end)
		w.now = w.now + 60000
		update() bu()
		w.now = w.now + 60000
		update() bu()
		T.eq(got[1], not old and 9 or nil)
		T.eq(#got, old and 0 or 1)
		T.near(drained[1], old and 0 or 9, 1e-6)
		T.near(drained[2], 0, 1e-6)
	end
end)

T.test("8 both ammo lists of a gun with a launcher stay, in both modes; without the launcher only its own", function()
	for _, c in ipairs{ { "rifle", "grenade", true }, { "grenade", "rifle", true }, { "rifle", "grenade", false } } do
		local it = T.load_script("revival_system_items", {
			revival_system_log = { log = function() end, errf = error }, ini_sys = {},
			utils_item = { get_ammo = function() return { [c[1]] = true } end },
		})
		local gun_ammo = S.find(it, "gun_ammo")
		local gun = { section = function() return "g" end, id = function() return 5 end,
			cast_WeaponMagazinedWGrenade = function() return { IsGrenadeLauncherAttached = function() return c[3] end,
				AmmoTypeForEach2 = function(_, f) f(0, c[2]) end } end }
		local got = gun_ammo({ item_in_slot = function(_, s) return s == 2 and gun or nil end })
		T.eq(got[c[1]], true)
		T.eq(got[c[2]], c[3] or nil)
	end
end)

-- run 20270101-171641: launcher grenades have a class of their own (S_VOG25, S_OG7B, S_M209), IsAmmo knows only boxes of rounds
T.test("8 launcher grenades stay although IsAmmo says no", function()
	local it = T.load_script("revival_system_items", {
		revival_system_log = { log = function() end, errf = error }, ini_sys = { r_string_ex = function() end },
		utils_item = { get_ammo = function() return { rifle = true, vog = true } end },
		IsItem = function() return false end, IsAmmo = function(o) return o:section() == "rifle" end,
	})
	local function item(sec, id) return { section = function() return sec end, id = function() return id end,
		cast_WeaponMagazinedWGrenade = function() end } end
	local gun, bag = item("gun", 1), { item("rifle", 2), item("vog", 3), item("junk", 4) }
	local ids = S.find(it, "collect")({ item_in_slot = function(_, s) return s == 2 and gun or nil end,
		iterate_inventory = function(_, f) for _, o in ipairs(bag) do f(nil, o) end end }, { keep_ammo = true })
	T.eq(#ids, 1)
	T.eq(ids[1], 4)
end)

T.test("9 a the fight is won while the savior is offline: he keeps his name; dead: nobody", function()
	for _, alive in ipairs{ true, false } do
		local w = base()
		w:run(300)
		local n, e = man(w, 5, "us"), man(w, 10, "them")
		w:hit(w:actor(), e, { power = 1 })
		die_now(w)
		w:run(200)
		local id, s = n:id(), w:seq()
		T.eq(s.savior, id)
		w:offline(n)
		w.ids[id].alive = alive
		w.G.revival_system_rescue.keep_savior()
		T.eq(s.savior, alive and id or nil)
		T.eq(s.sav_name ~= nil and s.sav_sec ~= nil, alive)
	end
end)

T.test("9 a the base is checked for the savior's faction, also while he is offline", function()
	for _, offline in ipairs{ false, true } do
		local w = base()
		w:run(300)
		local n = w:npc{ at = { 5, 0, 0 }, squad = true, community = "stalker" }
		local id, C = n:id(), w.G.revival_system_carry
		if offline then w:offline(n) end
		w.G.revival_system_places.records = function() return { { id = "p", name = "p", owners = {} } } end
		w.G.revival_system_places.locate = function() return { lid = 1, pos = w.G.vector():set(9, 0, 0), lvid = 1, gvid = 1, level = "x" } end
		up(C.pick, "load_scorcher", function() end)
		up(C.pick, "scorcher", {})
		up(C.pick, "measure", function() return {} end)
		up(C.pick, "smarts_by_level", function() return {} end)
		local seen
		up(C.pick, "scan", function(c, ctx) seen, c.living = ctx, {} end)
		C.best_place = function() end  -- the choice itself: suite places
		C.pick(id, false, false)
		T.ok(seen, "scanned")
		T.eq(seen.sav_comm, "stalker", "offline " .. tostring(offline))
		T.ok(seen.sav_squad, "his squad, offline " .. tostring(offline))
	end
end)

T.test("9 c calculated fight, the only rescuer offline: it waits for him, won without enemies, lost when the time is up", function()
	for _, how in ipairs{ "back", "no enemy", "time" } do
		local w = base{ mcm = { ["revival_system/rescue/fight_mode"] = "calc" } }
		w:run(300)
		local n, e = man(w, 5, "us", 300000), man(w, 10, "them", 100)
		w:hit(w:actor(), e, { power = 1 })
		die_now(w)
		w:run(200)
		local s, id = w:seq(), n:id()
		local R = w.G.revival_system_rescue
		w:offline(n)
		local t = s.t_fight + 3000 + s.lag
		R.update_fight(t)
		T.eq(s.fight, "calc", how)
		if how == "back" then
			w:online(id)
			R.update_fight(t)
			T.eq(s.outcome, "won", how)
		elseif how == "no enemy" then
			w:e(e).alive = false
			R.update_fight(t)
			T.eq(s.outcome, "won", how)
		else
			R.update_fight(s.t_start + s.t_limit)
			T.eq(s.outcome, "lost", how)
		end
	end
end)

T.test("10 no goodwill loss makes anyone hostile: threat, unpaid debt; the normal loss stays whole", function()
	for _, c in ipairs{ { 0, 0, -200 }, { -900, 0, -999 }, { -999, 0, -999 }, { -1200, 500, -1200 }, { 0, -900, -99 } } do
		local w = base()
		local n = man(w, 2)
		w.faction_goodwill.stalker = c[1]
		w:e(n).fake.general_goodwill = function() return w.faction_goodwill.stalker + c[2] end
		w.G.revival_system_dialog.lose_goodwill("stalker", 200, "test", n:id())
		T.eq(w.faction_goodwill.stalker, c[3], "goodwill " .. c[1] .. ", personal " .. c[2])
	end
end)

-- Claude autotest by Expand: Immersive Tasks (run.ps1 -Suite imt, suites\imt.md).
-- DEVELOPMENT TOOL, never part of a released mod. Only "lie", "saveload", "pay_threat", "pay_threat_fail",
-- "fit" and "remove_check" write a save (claude_autotest); "map_change" and "remove_make" write others (-Isolated only).
-- Does nothing unless the game was started with -claudeimt=<run id>=<scenario,scenario,...>.
-- luacheck: globals imt_core imt_map imt_mcm imt_rules imt_dialog imt_bargain coh_contracts ui_mcm

local TAG, NAME = "[claude_autotest_imt]", "claude_autotest_imt.log"
local SETTLE    = 6000
local TEST_SAVE = "claude_autotest"

local RUN_ID, SAVE
local S, ctx, file
local OV, SEEN = {}, {}
local DATA, NIL = nil, {}
local SC = {}
local gen = 0
local raw_printf = printf
local function out(fmt, ...)
	local text = select("#", ...) > 0 and string.format(fmt, ...) or fmt
	raw_printf("%s %s", TAG, text)
	if not file then
		local fs = getFS and getFS()
		local path = fs and fs:update_path("$logs$", NAME)
		file = path and io.open(path, "a")
		if not file then return end
	end
	file:write(os.date("%H:%M:%S"), " ", text, "\n")
	file:flush()
end

local function check(name, ok, fmt, ...)
	local d = fmt and (select("#", ...) > 0 and string.format(fmt, ...) or fmt) or ""
	if ok then
		ctx.pass = ctx.pass + 1
		out("CHECK PASS %s | %s", name, d)
	else
		ctx.fail[#ctx.fail + 1] = name
		out("CHECK FAIL %s | %s", name, d)
	end
end
local function skip(name, why)
	ctx.skip[#ctx.skip + 1] = name
	out("CHECK SKIP %s | %s", name, why)
end
local function eq(name, got, want)
	check(name, got == want, "got %s, expected %s", tostring(got), tostring(want))
end

local STALKER = { "sim_default_stalker_2", "sim_default_stalker_1" }
local function node_at(dist, angle)
	local actor = db.actor
	local lvid, pos = actor:level_vertex_id(), actor:position()
	local d = device().cam_dir
	local base = math.atan2(d.x, d.z)
	-- all directions; shorter distances when houses and fences leave no room for the wanted one
	for _, part in ipairs({ 1, 0.7, 0.5 }) do
		local d2 = dist * part
		for i = 0, 23 do
			local off = math.floor((i + 1) / 2) * 15 * (i % 2 == 0 and 1 or -1)
			local a = base + math.rad(angle + off)
			local v = level.vertex_in_direction(lvid, vector():set(math.sin(a), 0, math.cos(a)), d2)
			if v and v ~= 4294967295 and v ~= lvid then
				local p = level.vertex_position(v)
				if p and p:distance_to(pos) > d2 * 0.6 then return v, p end
			end
		end
	end
end
local function spawn(name, sections, dist, angle)
	local sec
	for _, s in ipairs(sections) do
		if system_ini():section_exist(s) then sec = s break end
	end
	if not sec then check("spawn_" .. name, false, "no section") return end
	local v, p = node_at(dist, angle)
	if not v then check("spawn_" .. name, false, "no AI node") return end
	local se = alife_create(sec, p, v, db.actor:game_vertex_id())
	if not se then check("spawn_" .. name, false, "alife_create failed: %s", sec) return end
	ctx.ids[name] = se.id
	out("spawned %s: %s id %d", name, sec, se.id)
end
local function obj(name)
	local id = ctx.ids[name]
	return id and level.object_by_id(id)
end
local function wait_online(names)
	local deadline
	return function()
		deadline = deadline or time_global() + 15000
		for _, n in ipairs(names) do
			if not obj(n) then
				if time_global() < deadline then return "again" end
				check("online_" .. n, false, "not online after 15 s (test setup)")
			end
		end
		return 1500
	end
end

local function give_pda()
	for _, sec in ipairs({ "device_pda_3", "device_pda_2", "device_pda_milspec" }) do
		if system_ini():section_exist(sec) and system_ini():r_bool_ex(sec, "tab_relations", true) then
			local old = db.actor:item_in_slot(8)
			if old then db.actor:move_to_ruck(old) end
			alife_create_item(sec, db.actor)
			ctx.want.pda = sec
			return
		end
	end
	check("pda_model", false, "no PDA section with the Relations tab")
end
local function equip_pda()
	local item = ctx.want.pda and db.actor:object(ctx.want.pda)
	if item then db.actor:move_to_slot(item, 8) end
end

------------------------------------------------------------------------------------------------------------------
-- Helpers
------------------------------------------------------------------------------------------------------------------

-- The runner's own copy of the mod's defaults and numbers: a changed value shows up in "basics".
local DEFAULTS = {
	enabled = true, difficulty = 1, balance = "normal", custom_balance = false, location_check = true, loc_found = 60,
	second_chance = true, radius = 200, scan_interval = 15, rumour_min = 1, rumour_max = 24, report_timer = 1,
	check_max = 24, goodwill_mult = 1, refuse_work = true, pda_bonus = 25, remote_report = true, angry_clients = true, debug = false,
	advance = true, advance_share = 40, advance_fee = 20, advance_days = 3, blameless_free = true, no_side_goodwill = true,
	bargain = true, bargain_extra = 20, bargain_base = 15, bargain_goodwill = 45,
	bargain_loss = 50, threat = true, threat_extra = 50, threat_base = 25, threat_loss = 150, threat_days = 3, extra_cap = 5000, show_odds = true,
	deal = true, bribe = 100, fake_found = 50, contract_chance = 50,
}

local function state() return imt_core.get_state() end
local function rec() return ctx.task and state().tasks[ctx.task] end
local function info() return task_manager.get_task_manager().task_info[ctx.task] end
local function marks() return #SEEN end
local function seen(text, from)
	for i = (from or 0) + 1, #SEEN do
		if string.find(SEEN[i], text, 1, true) then return SEEN[i] end
	end
end
-- Polls until f() is true; after "ms" goes on anyway, the checks of the next step then fail.
local function wait_for(f, ms)
	local deadline
	return function()
		deadline = deadline or time_global() + ms
		if not f() and time_global() < deadline then return "again" end
		deadline = nil
	end
end
local function goodwill(faction) return relation_registry.community_goodwill(faction, AC_ID) end

-- A task of the game's own files that uses this status function and isn't running.
local function pick_task(functor)
	for i = 1, 120 do
		local id = "simulation_task_" .. i
		if task_manager.task_ini:section_exist(id) and task_manager.task_ini:r_string_ex(id, "status_functor") == functor
		and not task_manager.get_task_manager().task_info[id] and not db.actor:get_task(id, true) then
			return id
		end
	end
end

local function give_bounty(target_id, giver_id)
	ctx.task = pick_task("bounty_task")
	if not ctx.task then check("task", false, "no free bounty task (test setup)") return end
	axr_task_manager.bounties_by_id[ctx.task] = target_id
	ctx.target = target_id
	task_manager.get_task_manager():give_task(ctx.task, giver_id)
	out("task %s: target %s, giver %s", ctx.task, tostring(target_id), tostring(giver_id))
end

-- Spawned giver and target, then a bounty between them.
local function bounty_setup(extra)
	local names = { "giver", "target" }
	local steps = {
		function()
			spawn("giver", STALKER, 6, 0)
			spawn("target", STALKER, 25, 40)
			if extra then
				spawn(extra, STALKER, 30, 60)
				names[3] = extra
			end
		end,
		function() return 500 end,
	}
	local wait
	steps[#steps + 1] = function()
		wait = wait or wait_online(names)
		return wait()
	end
	steps[#steps + 1] = function() give_bounty(ctx.ids.target, ctx.ids.giver) end
	steps[#steps + 1] = wait_for(function() return rec() and rec().marker end, 8000)
	steps[#steps + 1] = function()
		check("covered", rec() ~= nil, "record of %s", tostring(ctx.task))
		if not rec() then return end
		eq("stage_0", info().stage, 0)
		return 1500
	end
	return steps
end

local function append(steps, more)
	for i = 1, #more do steps[#steps + 1] = more[i] end
	return steps
end

-- Every spot on this object except the mod's own ones. A giver or target must not be marked by the task.
local function task_spots(id)
	local n = 0
	for _, spot in pairs(level.map_get_object_spots_by_id(id)) do
		if string.find(spot.spot_type, "task", 1, true) then n = n + 1 end
	end
	return n
end

local function pass_timer() rec().start = imt_core.now_h() - 50 end
local function make_due()
	local c = state().checks
	for i = 1, #c do c[i].due = imt_core.now_h() - 0.01 end
end

------------------------------------------------------------------------------------------------------------------
-- Scenarios
------------------------------------------------------------------------------------------------------------------

SC.basics = {
	function()
		for k, v in pairs(DEFAULTS) do eq("default_" .. k, imt_mcm.defaults[k], v) end
		for k in pairs(imt_mcm.defaults) do check("known_default_" .. k, DEFAULTS[k] ~= nil, "in the runner's copy") end
		for _, n in ipairs({ "bounty_task", "assault_task_status_functor" }) do
			local f, found = task_status_functor[n], false
			local s = debug.getinfo(f, "S").source
			for _ = 1, 4 do
				if not f or found then break end
				found = string.find(debug.getinfo(f, "S").source, "imt_core", 1, true) ~= nil
				local inner
				for i = 1, 20 do
					local name, value = debug.getupvalue(f, i)
					if name == "orig" then inner = value end
				end
				f = inner
			end
			check("wrapped_" .. n, found, "outer: %s", s)
		end
		for _, id in ipairs({ "ui_mcm_menu_imt", "ui_mcm_imt_rumour_min", "ui_mcm_imt_rumour_max", "st_imt_report_open",
			"st_imt_accept_1", "st_imt_late_1", "st_imt_adv_offer_1", "ui_mcm_imt_advance", "st_imt_lie_bounty_neutral_1", "st_imt_why_lied",
			"ui_mcm_imt_goodwill_title", "ui_mcm_imt_blameless_free", "ui_mcm_imt_no_side_goodwill",
			"ui_mcm_imt_balance", "ui_mcm_imt_custom_balance", "ui_mcm_imt_location_check", "ui_mcm_imt_second_chance",
			"ui_mcm_lst_imt_hard", "st_imt_second_1", "st_imt_lie_zone_neutral_1",
			"ui_mcm_imt_bargain", "ui_mcm_imt_threat", "st_imt_bargain_say", "st_imt_threat_say", "st_imt_odds_risky", "st_imt_why_threat" }) do
			local s = game.translate_string(id)
			check("string_" .. id, s ~= id, s)
		end
		check("item", system_ini():section_exist("imt_target_pda"), "imt_target_pda")
		-- formulas against fixed values
		eq("lie_1", imt_rules.lie_penalty(0, 1), 150)
		eq("lie_3", imt_rules.lie_penalty(2, 1), 300)
		eq("rumour_low", imt_rules.rumour_delay(6, 24, 0), 6)
		eq("rumour_high", imt_rules.rumour_delay(24, 6, 1), 24)
		eq("verdict", imt_rules.verdict(1, 2, false), "early")
	end,
}

-- The proof of the circle: its size on the PDA map against the distance between two markers one diameter apart.
local RADIUS = 200 -- the Normal preset
local function centre(static)
	local r = Frect()
	static:GetAbsoluteRect(r)
	return (r.x1 + r.x2) / 2, (r.y1 + r.y2) / 2, r.x2 - r.x1, r.y2 - r.y1
end
local function other_level()
	-- biggest difference in pixels per metre to the current level
	local here, best, diff = imt_map.scale(level.name()), nil, 0
	for _, name in ipairs({ "l01_escape", "l02_garbage", "l05_bar", "jupiter", "zaton", "k00_marsh", "l03_agroprom", "l08_yantar" }) do
		local k = name ~= level.name() and imt_map.scale(name)
		if here and k and math.abs(math.log(k / here)) > diff then best, diff = name, math.abs(math.log(k / here)) end
	end
	return best
end
local function place_rulers(name)
	local se
	for _, smrt in pairs(SIMBOARD.smarts) do
		if smrt.smrt and imt_map.level_of(smrt.smrt) == name then se = smrt.smrt break end
	end
	if not se then check("place_" .. name, false, "no smart terrain there (test setup)") return end
	local p, lv, gv = se.position, se.m_level_vertex_id, se.m_game_vertex_id
	local m = { level = name, x = p.x, z = p.z }
	for key, d in pairs({ w = { -RADIUS, 0 }, e = { RADIUS, 0 }, s = { 0, -RADIUS }, n = { 0, RADIUS } }) do
		m[key] = imt_map.create_marker(p.x + d[1], p.y, p.z + d[2], lv, gv)
		level.map_add_object_spot(m[key], "imt_circle_1", "ruler")
	end
	m.rec = { marker = imt_map.create_marker(p.x, p.y, p.z, lv, gv), level = name }
	imt_map.show_circle(m.rec, RADIUS)
	ctx.rulers = m
	out("rulers on %s, %s, %.4f px per metre", name, tostring(m.rec.spot), imt_map.scale(name) or 0)
end
local function measure(label)
	local m = ctx.rulers
	if not (m and m.rec.spot) then check("circle_" .. label, false, "no circle") return end
	local function at(id, spot)
		local static = level.map_get_object_spot_static(id, spot)
		if static then return centre(static) end
	end
	local cx, cy, w, h = at(m.rec.marker, m.rec.spot)
	local ex, _ = at(m.e, "imt_circle_1")
	local wx, _ = at(m.w, "imt_circle_1")
	local _, ny = at(m.n, "imt_circle_1")
	local _, sy = at(m.s, "imt_circle_1")
	if not (cx and ex and wx and ny and sy) then check("circle_" .. label, false, "a spot is missing") return end
	local dx, dy = math.abs(ex - wx), math.abs(sy - ny)
	out("DATA circle %s: circle %.1f x %.1f, rulers %.1f x %.1f, centre %.1f %.1f", label, w, h, dx, dy, cx, cy)
	check("drawn_" .. label, dx > 1 and dy > 1, "the spots are on the map")
	check("width_" .. label, dx > 1 and math.abs(w / dx - 1) < 0.06, "circle / true diameter = %.3f", w / math.max(dx, 0.001))
	check("height_" .. label, dy > 1 and math.abs(h / dy - 1) < 0.06, "circle / true diameter = %.3f", h / math.max(dy, 0.001))
	-- a spot outside the visible map isn't attached to it, its place on the screen is then meaningless
	local vis = true
	for _, v in ipairs({ ex, wx, ny, sy }) do vis = vis and v > 0 and v < 1024 end
	if vis then
		check("centre_" .. label, math.abs(cx - (ex + wx) / 2) < dx * 0.03 + 0.5 and math.abs(cy - (ny + sy) / 2) < dy * 0.03 + 0.5,
			"off by %.1f, %.1f", cx - (ex + wx) / 2, cy - (ny + sy) / 2)
	end
	return w
end
-- The map can't be zoomed from Lua: its zoom buttons are clicked from outside (suites\\imt.md).
local function circle_steps(which)
	local last, stable, n, deadline
	return {
		function()
			ctx.lvl = which == 1 and level.name() or other_level()
			check("level_" .. which, ctx.lvl ~= nil, tostring(ctx.lvl))
			if ctx.lvl then place_rulers(ctx.lvl) end
			return 1000
		end,
		function()
			if ctx.rulers then level.map_pan_to(ctx.lvl, ctx.rulers.x, ctx.rulers.z, true) end
			return 5000
		end,
		function()
			last, stable, n, deadline = nil, nil, 0, time_global() + 60000
			out("WAIT zoom %d: zoom the PDA map with its buttons", which)
		end,
		function()
			local m = ctx.rulers
			local static = m and m.rec.spot and level.map_get_object_spot_static(m.rec.marker, m.rec.spot)
			if not static then check("circle_" .. which, false, "no circle") return end
			local _, _, w = centre(static)
			if stable == w and (not last or math.abs(w / last - 1) > 0.1) then
				n, last = n + 1, w
				measure(ctx.lvl .. "_" .. n)
			end
			stable = w
			if n < 6 and time_global() < deadline then return "again" end
			check("zooms_" .. which, n >= 3, "%d zoom levels measured", n)
		end,
	}
end
SC.circle = append(append({
	function() give_pda() return 1500 end,
	function()
		equip_pda()
		return 1500
	end,
	function()
		local dev = db.actor:item_in_slot(8)
		if dev and get_console_cmd(1, "g_3d_pda") then
			db.actor:make_item_active(dev)
		else
			ActorMenu.get_pda_menu():ShowDialog(true)
		end
		return 4000
	end,
	function() ActorMenu.get_pda_menu():SetActiveSubdialog("eptTasks") return 3000 end,
}, circle_steps(1)), circle_steps(2))

-- Killed by the player: nothing shows it, refusals, then the report, payment and an honest truth check.
SC.kill = append(bounty_setup(), {
	function()
		local r, se = rec(), alife_object(ctx.target)
		local d = imt_rules.distance_2d(r.x, r.z, se.position.x, se.position.z)
		check("inside_circle", d < RADIUS and d > 5, "target %.0f m from the centre", d)
		eq("target_unmarked", task_spots(ctx.target), 0)
		eq("points_at_marker", info().current_target, r.marker)
		check("circle_spot", r.spot ~= nil and level.map_has_object_spot(r.marker, r.spot) ~= 0, tostring(r.spot))
		eq("early", imt_core.report(ctx.task, false), "early")
		ctx.marker = r.marker
		obj("target"):kill(db.actor)
	end,
	wait_for(function() return rec() and rec().done end, 8000),
	function() return 2500 end,
	function()
		local r = rec()
		check("done", r and r.done, "kill noticed")
		eq("still_stage_0", info().stage, 0)
		eq("marker_unchanged", r.marker, ctx.marker)
		eq("giver_unmarked", task_spots(ctx.ids.giver), 0)
		check("no_vanilla_turn_in", axr_task_manager.get_first_finished_task(obj("giver"), true) ~= ctx.task, "turn-in topic stays locked")
		check("no_rumour", r.rumour == nil, "own kill")
		check("pda_on_body", r.pda and alife_object(r.pda) and alife_object(r.pda).parent_id == ctx.target, "target PDA %s", tostring(r.pda))
		pass_timer()
		imt_dialog.list_tasks(db.actor, obj("giver"))
		check("dialog_line", imt_dialog.has_1(), imt_dialog.report_text_1())
		check("no_pda_line", not imt_dialog.has_pda_1(), "PDA isn't in the bag")
		ctx.money = db.actor:money()
		ctx.pda = r.pda
		eq("accepted", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function()
		check("paid", db.actor:money() > ctx.money, "%d -> %d", ctx.money, db.actor:money())
		check("task_over", db.actor:get_task(ctx.task, true) == nil, "engine task closed")
		eq("checks_waiting", #state().checks, 1)
		local due = state().checks[1].due - imt_core.now_h()
		check("due_range", due > 5.9 and due <= 24, "%.1f h", due)
		ctx.good = goodwill(state().checks[1].faction)
		ctx.faction = state().checks[1].faction
		make_due()
		return 9000 -- old markers go after 3 ticks of 2 s
	end,
	function()
		eq("check_gone", #state().checks, 0)
		eq("no_lie", state().lies[ctx.faction], nil)
		eq("goodwill_same", goodwill(ctx.faction), ctx.good)
		check("pda_removed", alife_object(ctx.pda) == nil or alife_object(ctx.pda):section_name() ~= "imt_target_pda", "with the task")
		check("marker_removed", alife_object(ctx.marker) == nil or alife_object(ctx.marker):section_name() ~= "space_restrictor", "released")
	end,
})

SC.pda = append(bounty_setup(), {
	function() obj("target"):kill(db.actor) end,
	wait_for(function() return rec() and rec().pda and level.object_by_id(rec().pda) end, 8000),
	function()
		local o = rec() and rec().pda and level.object_by_id(rec().pda)
		check("pda_online", o ~= nil, "on the body")
		if o then obj("target"):transfer_item(o, db.actor) end
		return 1500
	end,
	function()
		check("has_pda", imt_core.has_pda(ctx.task), "in the bag")
		imt_dialog.list_tasks(db.actor, obj("giver"))
		check("pda_line", imt_dialog.has_pda_1(), imt_dialog.report_pda_text_1())
		ctx.money = db.actor:money()
		eq("trusted", imt_core.report(ctx.task, true), "pda")
	end,
	wait_for(function() return seen("bonus ") end, 8000),
	function() return 1500 end,
	function()
		local bonus = tonumber(string.match(seen("bonus ") or "", "bonus (%d+)"))
		local total = db.actor:money() - ctx.money
		check("bonus", bonus and math.abs(bonus - (total - bonus) * 0.25) <= 1, "bonus %s of %d", tostring(bonus), total)
		eq("no_check", #state().checks, 0)
	end,
})

-- Two lies to the same faction: goodwill, growth, refusal of work; heat when Contract on Your Head is there.
local function lie_steps(n)
	return {
		function()
			ctx.from = marks()
			pass_timer()
			eq("believed_" .. n, imt_core.report(ctx.task, false), "ok")
		end,
		wait_for(function() return rec() == nil end, 8000),
		function()
			local c = state().checks[1]
			if not c then check("check_" .. n, false, "no truth check") return end
			ctx.faction, ctx.good = c.faction, goodwill(c.faction)
			make_due()
		end,
		wait_for(function() return seen("lie " .. n .. " to", ctx.from) end, 8000),
		function()
			local want = 150 * (1 + 0.5 * (n - 1)) * (game_difficulties.get_eco_factor("goodwill") or 1)
			local lost = ctx.good - goodwill(ctx.faction)
			check("goodwill_" .. n, math.abs(lost - want) <= 2, "lost %s, expected %s", tostring(lost), tostring(want))
			eq("lies_" .. n, state().lies[ctx.faction], n)
			check("refuse_" .. n, (state().refuse[ctx.ids.giver] ~= nil) == (n > 1), "work refused from the second lie")
		end,
	}
end
SC.lie = append(append(append(append(bounty_setup(), {
	-- Contract on Your Head puts its table into the save data at a save
	function() exec_console_cmd("save " .. TEST_SAVE) return 4000 end,
}), lie_steps(1)), {
	function() give_bounty(ctx.ids.target, ctx.ids.giver) end,
	wait_for(function() return rec() and rec().marker end, 8000),
}), append(lie_steps(2), {
	function()
		eq("no_work", axr_task_manager.get_first_available_task(obj("giver"), true), nil)
		if not coh_contracts then skip("heat", "Contract on Your Head is not enabled") return end
		check("heat", seen("heat +40") and seen("heat +120"), "both lies raise heat")
		local data = alife_storage_manager.get_state().coh_contracts
		local g = data and data.grudges and data.grudges[ctx.faction]
		if not data then skip("reason", "no save data of that mod yet") return end
		local found = 0
		for _, id in ipairs(g and g.events or {}) do if id == "st_imt_why_lied" then found = found + 1 end end
		eq("reason_once", found, 1)
	end,
}))

-- Reported first, killed before the check: not a lie.
SC.late_kill = append(bounty_setup(), {
	function()
		pass_timer()
		eq("believed", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function() obj("target"):kill(db.actor) return 1500 end,
	function()
		ctx.faction = state().checks[1] and state().checks[1].faction
		make_due()
		return 5000
	end,
	function()
		eq("checks", #state().checks, 0)
		eq("no_lie", ctx.faction and state().lies[ctx.faction], nil)
		check("true_line", seen("the report was true") ~= nil, "log line")
	end,
})

SC.rumour = append(bounty_setup("killer"), {
	function()
		for _, o in ipairs({ obj("target") }) do
			local st = db.storage[o:id()]
			if st then st.tagged_by_actor = nil end
			o:kill(obj("killer"))
		end
	end,
	wait_for(function() return rec() and rec().rumour end, 8000),
	function()
		local r = rec()
		if not (r and r.rumour) then check("rumour_set", false, "no rumour after another's kill") return end
		local h = r.rumour - imt_core.now_h()
		check("delay", h > 2.8 and h <= 5, "%.2f h with limits 3 and 5", h)
		eq("still_stage_0", info().stage, 0)
		ctx.faction, ctx.good = r.faction, goodwill(r.faction)
		r.rumour = imt_core.now_h() - 0.01
	end,
	wait_for(function() return rec() == nil end, 12000),
	function()
		check("called_off", seen("closed (late)") ~= nil, "the giver calls the job off")
		check("task_over", db.actor:get_task(ctx.task, true) == nil, "engine task closed")
		eq("goodwill_same", goodwill(ctx.faction), ctx.good)
	end,
})

-- Advance: paid out, held back at the report, a second one that is cancelled, paid back in time or not.
SC.advance = append(append(append(bounty_setup(), {
	function()
		ctx.faction = rec().faction
		if goodwill(ctx.faction) < 0 then skip("goodwill", "below 0, no advance") end
		imt_dialog.list_money(db.actor, obj("giver"))
		check("dialog_line", imt_dialog.adv_has_1(), imt_dialog.adv_text_1())
		imt_dialog.adv_ask_1()
		check("offer", imt_dialog.has_offer(), imt_dialog.get_answer())
		ctx.money = db.actor:money()
		imt_dialog.take_advance()
		return 1500
	end,
	function()
		local adv = rec().adv
		check("advance", adv ~= nil, imt_dialog.get_answer())
		if not adv then return end
		eq("money_in", db.actor:money() - ctx.money, adv.sum)
		check("status_line", string.find(imt_core.task_info(ctx.task), tostring(adv.sum), 1, true) ~= nil, imt_core.task_info(ctx.task))
		ctx.owed, ctx.money = adv.sum + adv.fee, db.actor:money()
		pass_timer()
		eq("accepted", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return seen("held back ") end, 8000),
	function() return 1500 end,
	function()
		local took, got = string.match(seen("held back ") or "", "held back (%d+) of (%d+)")
		eq("held_back", tonumber(took), ctx.owed)
		eq("pay", db.actor:money() - ctx.money, (tonumber(got) or 0) - (ctx.owed or 0))
		state().checks = {}
		give_bounty(ctx.ids.target, ctx.ids.giver)
	end,
	wait_for(function() return rec() and rec().marker end, 8000),
}), {
	function()
		check("second", imt_advance.take(ctx.task), "advance for another job")
		task_manager.get_task_manager():set_task_cancelled(ctx.task)
	end,
	wait_for(function() return rec() == nil end, 8000),
	function()
		local d = state().debts[1]
		check("debt", d ~= nil, "after the cancel")
		if not d then return end
		check("payable", #imt_advance.payable(obj("giver")) == 1, imt_advance.pay_line(d.n))
		ctx.good = goodwill(ctx.faction)
		d.till = imt_core.now_h() - 0.01
	end,
}), {
	wait_for(function() return #state().debts == 0 end, 8000),
	function()
		eq("lie_counted", state().lies[ctx.faction], 1)
		check("goodwill_lost", goodwill(ctx.faction) < ctx.good, "%s -> %s", tostring(ctx.good), tostring(goodwill(ctx.faction)))
	end,
})

-- Hardcore: an offline target made right beside a neutral or friendly squad of the running simulation.
local function make_pair()
	for id in pairs(SIMBOARD.squads) do
		local s = alife_object(id)
		if s and s:clsid() == clsid.online_offline_group_s and not is_squad_monster[s.player_id] and s:npc_count() > 0
		and not s.online and imt_map.level_of(s) ~= level.name() then
			local rel = game_relations.get_squad_goodwill_to_actor_by_id(id)
			if rel == "neutral" or rel == "friend" then
				local se = alife_create(STALKER[1], s.position, s.m_level_vertex_id, s.m_game_vertex_id)
				return se and se.id, id
			end
		end
	end
end
SC.hardcore = {
	function() spawn("giver", STALKER, 6, 0) end,
	wait_online({ "giver" }),
	function()
		local target, observer = make_pair()
		if not target then skip("pair", "no neutral squad on another level") return end
		out("observer squad %d", observer)
		ctx.giver_id = ctx.ids.giver
		give_bounty(target, ctx.ids.giver)
	end,
	wait_for(function() return not ctx.task or (rec() and rec().marker) end, 8000),
	function()
		if not ctx.task then return end
		local r = rec()
		check("covered", r ~= nil, "record")
		if not r then return end
		eq("no_circle", r.spot, nil)
		local se = alife_object(ctx.target)
		check("exact_start", imt_rules.distance_2d(r.x, r.z, se.position.x, se.position.z) < 60, "first marker at the target")
		r.x = r.x + 400 -- as if seen somewhere else before
		ctx.from, ctx.old = marks(), r.marker
	end,
	wait_for(function() return not ctx.task or seen(ctx.task .. ": seen by squad", ctx.from) end, 40000),
	function()
		if not ctx.task then return end
		if not seen(ctx.task .. ": seen by squad", ctx.from) then skip("sighting", "nobody near the target during the scans") return end
		check("marker_moved", rec().marker ~= ctx.old, "%s -> %s", tostring(ctx.old), tostring(rec().marker))
		ctx.marker = rec().marker
		alife_object(ctx.target):on_death(alife_object(ctx.giver_id)) -- as in sim_offline_combat
		return 1000
	end,
	wait_for(function() return not ctx.marker or (rec() and rec().done) end, 10000),
	function()
		if not ctx.marker then return end
		check("done_offline", rec() and rec().done, "offline death noticed")
		ctx.from = marks()
		return 15000
	end,
	function()
		if not ctx.marker then return end
		check("dead_not_seen", not seen(ctx.task .. ": seen by squad", ctx.from), "no sightings of a dead target")
		check("rumour_set", rec().rumour ~= nil, "killed by someone else")
		eq("marker_stays", rec().marker, ctx.marker)
	end,
}

-- An empty location: cleared at once, shown to nobody.
SC.zone = {
	function() spawn("giver", STALKER, 6, 0) end,
	wait_online({ "giver" }),
	function()
		ctx.task = pick_task("assault_task_status_functor")
		local smart
		for id, smrt in pairs(SIMBOARD.smarts) do
			if smrt.smrt and is_empty(smrt.squads) and imt_map.level_of(smrt.smrt) == level.name() then smart = id break end
		end
		if not (ctx.task and smart) then skip("place", "no free task or empty location") ctx.task = nil return end
		save_var(db.actor, ctx.task, { smart_id = smart, is_enemy = true })
		task_manager.get_task_manager():give_task(ctx.task, ctx.ids.giver)
		out("task %s, smart %s", ctx.task, SIMBOARD.smarts[smart].smrt:name())
	end,
	wait_for(function() return not ctx.task or (rec() and rec().done) end, 15000),
	function()
		if not ctx.task then return end
		check("covered", rec() ~= nil, "record")
		if not rec() then return end
		check("task_info", type(imt_core.task_info(ctx.task)) == "string", tostring(imt_core.task_info(ctx.task)))
		check("done", rec().done, "cleared")
		eq("kind", rec().kind, "zone")
		eq("still_stage_0", info() and info().stage, 0)
		check("circle", rec().spot ~= nil, tostring(rec().spot))
		pass_timer()
		eq("accepted", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function()
		if not ctx.task then return end
		check("task_over", db.actor:get_task(ctx.task, true) == nil, "engine task closed")
	end,
}

-- A location held by mutants: the report is believed (no truth check for locations), then the place is cleared, done without a PDA.
-- A spawned squad got a script target at once (run 20261217-083212) and the task ignores such squads, so the scenario
-- uses a mutant squad the simulation already keeps at a location of this level.
local function mutant_task(fac, exclude)
	for i = 1, 120 do
		local id = "simulation_task_" .. i
		if id ~= exclude and task_manager.task_ini:section_exist(id)
		and task_manager.task_ini:r_string_ex(id, "status_functor") == "assault_task_status_functor"
		and not task_manager.get_task_manager().task_info[id] and not db.actor:get_task(id, true) then
			local params = task_manager.task_ini:r_string_ex(id, "status_functor_params") or ""
			for p in string.gmatch(params, "[^,%s]+") do
				if p == fac then return id end
			end
		end
	end
end
-- the task counts only these squads (tasks_assault.evaluate_smarts_squads)
local function holds(sq, smart_id)
	return sq and sq.current_target_id == smart_id and sq.current_action == 1 and sq.stay_time ~= nil
		and not sq:get_script_target() and sq:npc_count() > 0 and tasks_assault.is_legit_mutant_squad(sq)
end
local MUTANT_SQUADS = { "simulation_mix_dogs", "simulation_dog", "simulation_pseudodog", "simulation_boar", "simulation_flesh" }
-- A squad the game keeps at a location can get a new target at any moment: keep it there for the scenario.
local function keep_there(sq, smart_id)
	sq.get_script_target = function() return nil end
	sq.assigned_target_id, sq.current_target_id, sq.current_action, sq.stay_time = smart_id, smart_id, 1, game.get_game_time()
	sq.idle_time = 1e9
end
local function find_mutant_place()
	local far, empty = 250, nil -- a spawned squad goes out of the online radius
	local pos = db.actor:position()
	for smart_id, smrt in pairs(SIMBOARD.smarts) do
		local se = smrt.smrt
		if se and imt_map.level_of(se) == level.name() and not simulation_objects.base_smarts[se:name()] then
			for sq_id in pairs(smrt.squads) do
				local sq = alife_object(sq_id)
				local id = sq and is_squad_monster[sq.player_id] and holds(sq, smart_id) and mutant_task(sq.player_id)
				if id then keep_there(sq, smart_id) return smart_id, sq, id end
			end
			-- a lair suits mutants at any hour; elsewhere the first update moves the squad on and the place counts as
			-- clear (inferred: day-only mutants; runs 20261223-175123 fail, -175633 pass)
			if is_empty(smrt.squads) and se.props and (se.props.lair or 0) > 0 and se.position:distance_to(pos) > far then empty, far = smart_id, se.position:distance_to(pos) end
		end
	end
	if not empty then return end
	for _, sec in ipairs(MUTANT_SQUADS) do
		local fac = system_ini():section_exist(sec) and system_ini():r_string_ex(sec, "faction")
		local id = fac and is_squad_monster[fac] and mutant_task(fac)
		if id then
			local sq = SIMBOARD:create_squad(alife_object(empty), sec)
			if not sq then return end
			-- a spawned squad takes a script target from its section (target 1458, run 20261217-083212): keep it here,
			-- arrived and staying, as the simulation sets it
			sq.scripted_target, sq.random_targets, sq.action_condlist = nil, nil, nil
			sq.get_script_target = function() return nil end -- see held_squad
			sq.assigned_target_id, sq.current_target_id, sq.current_action, sq.stay_time = empty, empty, 1, game.get_game_time()
			return empty, sq, id
		end
	end
end
-- Log what the game's clear check sees for the scenario's squad (mutant_zone said "done" with the squad held).
local function sim_state(sq_id)
	local sq = sq_id and alife_object(sq_id)
	if not sq then return "gone" end
	local target = sq:get_script_target()
	local se = ctx.smart and simulation_objects.get_server_entity(ctx.smart)
	local valid = se and se:target_precondition(sq, true)
	return string.format("valid %s target %s action %s script %s first_update %s stay %s npcs %s fac %s listed %s",
		tostring(valid), tostring(sq.current_target_id), tostring(sq.current_action), tostring(target), tostring(sq.first_update),
		tostring(sq.stay_time ~= nil), tostring(sq:npc_count()), tostring(sq.player_id), tostring(SIMBOARD.squads[sq_id] ~= nil))
end
local eval_orig
local function watch_eval()
	if eval_orig then return end
	eval_orig = tasks_assault.evaluate_squads_smarts
	tasks_assault.evaluate_squads_smarts = function(task_id, var, squad, smart)
		local res = eval_orig(task_id, var, squad, smart)
		if task_id == ctx.task and squad and squad.id == ctx.squad then
			out("eval %s -> %s: %s", task_id, tostring(res), sim_state(squad.id))
		end
		return res
	end
end
local function give_zone(id)
	watch_eval()
	ctx.task = id
	out("before give %s: %s", id, sim_state(ctx.squad))
	save_var(db.actor, id, { smart_id = ctx.smart, is_enemy = true })
	task_manager.get_task_manager():give_task(id, ctx.ids.giver)
	out("task %s, smart %s, squad %s", id, SIMBOARD.smarts[ctx.smart].smrt:name(), tostring(ctx.squad))
end
SC.mutant_zone = {
	function() spawn("giver", STALKER, 6, 0) end,
	wait_online({ "giver" }),
	function()
		local smart_id, sq, id = find_mutant_place()
		if not smart_id then skip("place", "no mutant squad holding a location of this level with a free task") return end
		ctx.smart, ctx.squad = smart_id, sq.id
		out("mutant squad %s (%s, %s), %d m away", sq.id, sq:section_name(), sq.player_id,
			sq.position:distance_to(db.actor:position()))
		give_zone(id)
	end,
	wait_for(function() return not ctx.squad or (rec() and rec().marker) end, 8000),
	function()
		if not ctx.squad then return end
		check("covered", rec() ~= nil, "record")
		if not rec() then ctx.squad = nil return end
		eq("kind", rec().kind, "zone")
		eq("mutants", rec().mutants, true)
		check("circle", rec().spot ~= nil, tostring(rec().spot))
		return 6000
	end,
	function()
		if not ctx.squad then return end
		out("at not_done: stage %s, %s", tostring(task_manager.get_task_manager().task_info[ctx.task] and task_manager.get_task_manager().task_info[ctx.task].stage), sim_state(ctx.squad))
		check("not_done", not rec().done, "the squad still holds the place")
		ctx.from = marks()
		pass_timer()
		eq("believed", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return not ctx.squad or rec() == nil end, 8000),
	function()
		if not ctx.squad then return end
		-- a location report has no truth check (0.1.1): the timer is the only test
		eq("no_check", #state().checks, 0)
		check("no_lie", not seen("lie 1 to", ctx.from), "believed while the mutants still hold the place")
		local sq = alife_object(ctx.squad)
		if sq then eq("squad_freed", sq.force_online, nil) end
		local id = sq and mutant_task(sq.player_id)
		if not id then skip("second_task", "squad gone or no other free mutant task") ctx.squad = nil return end
		give_zone(id)
	end,
	wait_for(function() return not ctx.squad or (rec() and rec().marker) end, 8000),
	function()
		if not ctx.squad then return end
		check("covered_2", rec() ~= nil, "record")
		if not rec() then ctx.squad = nil return end
		out("at not_done_2: %s", sim_state(ctx.squad))
		check("not_done_2", not rec().done, "held")
		-- shortcut: the squad is removed, not killed; the PDA rule for mutants is the same either way (rec.mutants)
		local squad = alife_object(ctx.squad)
		if squad then SIMBOARD:remove_squad(squad) end
	end,
	wait_for(function() return not ctx.squad or (rec() and rec().done) end, 15000),
	function()
		if not ctx.squad then return end
		check("done", rec() and rec().done, "cleared after the squad is gone")
		if not rec() then return end
		eq("no_pda", rec().pda, nil)
		pass_timer()
		ctx.from = marks()
		eq("accepted", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return not ctx.squad or rec() == nil end, 8000),
	function()
		if not ctx.squad then return end
		check("task_over", db.actor:get_task(ctx.task, true) == nil, "engine task closed")
		eq("no_check_2", #state().checks, 0)
		check("no_lie_2", not seen("lie 1 to", ctx.from), "no lie for a location")
	end,
}

-- 0.1.1: location tasks never put a PDA on a body (the squad was looked up after the victim had left it).
-- A spawned squad has a script target, so the game calls the place clear at once: this also proves the PDA after "done".
SC.zone_pda = {
	function() spawn("giver", STALKER, 6, 0) end,
	wait_online({ "giver" }),
	function()
		ctx.task = mutant_task("bandit")
		local best, smart = 120, nil
		for id, smrt in pairs(SIMBOARD.smarts) do
			local se = smrt.smrt
			if se and is_empty(smrt.squads) and imt_map.level_of(se) == level.name() then
				local d = se.position:distance_to(db.actor:position())
				if d < best then best, smart = d, id end
			end
		end
		local sq = ctx.task and smart and SIMBOARD:create_squad(alife_object(smart), "bandit_sim_squad_novice")
		if not sq then skip("place", "no free task, empty location within 120 m or squad") ctx.task = nil return end
		ctx.smart, ctx.squad = smart, sq.id
		give_zone(ctx.task)
	end,
	wait_for(function()
		local sq = not ctx.task or alife_object(ctx.squad)
		return sq == true or (sq and rec() and level.object_by_id(sq:commander_id()))
	end, 15000),
	function()
		if not ctx.task then return end
		local sq = alife_object(ctx.squad)
		local leader = sq and level.object_by_id(sq:commander_id())
		check("ready", rec() and leader, "record and leader online")
		if not (rec() and leader) then ctx.task = nil return end
		ctx.leader = leader:id()
		for m in sq:squad_members() do
			local o = m.id ~= ctx.leader and level.object_by_id(m.id)
			if o then ctx.member = m.id o:kill(db.actor) break end
		end
		return 4000
	end,
	function()
		if not ctx.task then return end
		if ctx.member then eq("member_no_pda", rec().pda, nil) end
		level.object_by_id(ctx.leader):kill(db.actor)
	end,
	wait_for(function() return not ctx.task or (rec() and rec().pda and level.object_by_id(rec().pda)) end, 8000),
	function()
		if not ctx.task then return end
		local o = rec() and rec().pda and level.object_by_id(rec().pda)
		local parent = o and o:parent()
		check("leader_pda", parent and parent:id() == ctx.leader, "on the leader's body")
		if not parent then return end
		parent:transfer_item(o, db.actor)
		return 1500
	end,
	function()
		if not ctx.task then return end
		local sq = alife_object(ctx.squad)
		if sq then SIMBOARD:remove_squad(sq) end
		eq("trusted", imt_core.report(ctx.task, true), "pda")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function() if ctx.task then eq("closed", rec(), nil) end end,
}

-- Real clicks in the dialog: ask about the target, then report the job (input from outside, suites\imt.md).
-- One question per person and day, so the line is gone at the second talk.
SC.dialog = append(bounty_setup(), {
	function()
		db.actor:run_talk_dialog(obj("giver"), false)
		return 3000
	end,
	function()
		check("talking", db.actor:is_talking(), "dialog window")
		out("WAIT click ask: I'm looking for someone > the target > bye (120 s)")
	end,
	wait_for(function() return not imt_core.can_ask(obj("giver")) end, 120000),
	function()
		check("asked", not imt_core.can_ask(obj("giver")), "asked by click")
		if db.actor:is_talking() then db.actor:stop_talk() end
		obj("target"):kill(db.actor)
	end,
	wait_for(function() return rec() and rec().done end, 8000),
	function()
		pass_timer()
		ctx.money = db.actor:money()
		db.actor:run_talk_dialog(obj("giver"), false)
		return 3000
	end,
	function() out("WAIT click report: The job is done > the task > bye (120 s)") end,
	wait_for(function() return rec() == nil end, 120000),
	function()
		check("reported", rec() == nil, "reported by click")
		check("paid", db.actor:money() > ctx.money, "money %d -> %d", ctx.money, db.actor:money())
		if db.actor:is_talking() then db.actor:stop_talk() end
	end,
})

-- The giver dies and the game passes the task on: the new giver must take the report.
SC.new_giver = append(bounty_setup("heir"), {
	function()
		check("covered", rec() ~= nil, "record")
		info().task_giver_id = ctx.ids.heir -- as axr_task_manager.squad_on_npc_death does
		return 2000
	end,
	function()
		if not rec() then return end
		eq("giver", rec().giver, ctx.ids.heir)
		eq("new_giver_lists_it", imt_core.tasks_of(obj("heir"))[1], ctx.task)
		eq("old_giver_does_not", imt_core.tasks_of(obj("giver"))[1], nil)
	end,
})

-- Hardcore: an answer about a dead target carries the time of the answer, and nobody is asked about themselves.
SC.dead_time = append(bounty_setup(), {
	function()
		local own = false
		for _, id in ipairs(imt_core.bounties(obj("target"))) do own = own or id == ctx.task end
		check("not_about_itself", not own, "the target isn't asked about itself")
		obj("target"):kill(db.actor)
	end,
	wait_for(function() return rec() and rec().done end, 8000),
	function()
		if not rec() then return end
		rec().seen = "old"
		for _ = 1, 200 do
			if imt_core.ask(obj("giver"), ctx.task) then break end
		end
		local _, mo, d, h, mi = game.get_game_time():get(0, 0, 0, 0, 0, 0, 0)
		eq("time_is_now", rec().seen, string.format("%02d.%02d, %02d:%02d", d, mo, h, mi))
	end,
})

-- Mod switched off: the vanilla marker and the vanilla stage.
SC.disabled = {
	function() spawn("giver", STALKER, 6, 0) spawn("target", STALKER, 25, 40) end,
	wait_online({ "giver", "target" }),
	function() give_bounty(ctx.ids.target, ctx.ids.giver) return 3000 end,
	function()
		eq("no_record", rec(), nil)
		eq("real_target", info().current_target, ctx.ids.target)
		obj("target"):kill(db.actor)
		return 4000
	end,
	function()
		eq("vanilla_stage", info().stage, 1)
		eq("vanilla_giver", info().current_target, ctx.ids.giver)
	end,
}

-- The dialogs are offered (window to be looked at on the screenshot).
SC.talk = append(bounty_setup(), {
	function()
		db.actor:run_talk_dialog(obj("giver"), false)
		return 3000
	end,
	function()
		check("talking", db.actor:is_talking(), "dialog window")
		out("screenshot dialog")
		return 8000
	end,
	function()
		db.actor:stop_talk()
		ctx.from = marks()
		check("can_ask", imt_core.can_ask(obj("giver")), "first question today")
		imt_core.ask(obj("giver"), ctx.task)
		check("asked_once", not imt_core.can_ask(obj("giver")), "one question per day")
	end,
})

-- 1.3.0: rewards change only the paying faction's goodwill; off = the game's side changes.
local FACTIONS = { "stalker", "dolg", "freedom", "csky", "ecolog", "killer", "army", "bandit", "monolith" }
local function all_goodwill()
	local t = {}
	for _, f in ipairs(FACTIONS) do t[f] = goodwill(f) end
	return t
end
local function changed_since(before)
	local out_list = {}
	for _, f in ipairs(FACTIONS) do
		if goodwill(f) ~= before[f] then out_list[#out_list + 1] = f end
	end
	return table.concat(out_list, ",")
end
local function set_option(id, v)
	OV["imt/" .. id] = v
	imt_mcm.load_settings()
end
local function reward()
	-- every faction above 0, so the game's effect has an enemy to take goodwill from
	for _, f in ipairs(FACTIONS) do relation_registry.set_community_goodwill(f, AC_ID, 500) end
	local before = all_goodwill()
	xr_effects.inc_faction_goodwill_to_actor(db.actor, nil, { "dolg", "100", true })
	return changed_since(before)
end

SC.rewards = {
	function()
		local s = debug.getinfo(xr_effects.inc_faction_goodwill_to_actor, "S").source
		check("wrapped", string.find(s, "imt_rewards", 1, true) ~= nil, s)
		for _ = 1, 10 do
			local got = reward()
			if got ~= "dolg" then check("only_payer", false, "changed: %s", got) return end
		end
		check("only_payer", true, "10 rewards")
	end,
	function()
		set_option("no_side_goodwill", false)
		local side
		for _ = 1, 10 do
			local got = reward()
			if got ~= "dolg" then side = got break end
		end
		check("off_side_changes", side ~= nil, "changed: %s", tostring(side))
	end,
}

-- 1.3.0: a task that fails through nobody's fault keeps the goodwill. The mod is off otherwise (vanilla bounty),
-- the target is removed from the world, so the game's status function fails the task.
local function lose_target()
	ctx.good = all_goodwill()
	local se = alife_object(ctx.ids.target)
	if not se then check("target", false, "no target to remove (test setup)") return end
	alife_release(se)
end
local function task_over() return db.actor:get_task(ctx.task, true) == nil end
local function log_task(when)
	local t = info()
	out("%s: task %s stage %s last_check %s, target object %s, bounty id %s", when, tostring(ctx.task),
		tostring(t and t.stage), tostring(t and t.last_check_task), tostring(alife_object(ctx.ids.target)),
		tostring(axr_task_manager.bounties_by_id[ctx.task]))
end

SC.blameless = {
	function() set_option("blameless_free", false) spawn("giver", STALKER, 6, 0) spawn("target", STALKER, 25, 40) end,
	wait_online({ "giver", "target" }),
	function() give_bounty(ctx.ids.target, ctx.ids.giver) return 3000 end,
	lose_target,
	function() log_task("released") return 3000 end,
	function() log_task("3 s later") end,
	wait_for(task_over, 40000),
	function() log_task("end of wait") return 2000 end,
	function()
		check("off_failed", task_over(), "task over")
		check("off_costs", changed_since(ctx.good) ~= "", "lost with: %s", changed_since(ctx.good))
		set_option("blameless_free", true)
		ctx.from = marks() -- the task can fail as soon as it is given
		spawn("target", STALKER, 25, 320)
	end,
	wait_online({ "target" }),
	function() give_bounty(ctx.ids.target, ctx.ids.giver) return 3000 end,
	lose_target,
	function() log_task("released") return 3000 end,
	function() log_task("3 s later") end,
	wait_for(task_over, 40000),
	function() log_task("end of wait") return 2000 end,
	function()
		check("on_over", task_over(), "task over")
		eq("on_keeps_goodwill", changed_since(ctx.good), "")
		check("on_log", seen("cancelled without penalty", ctx.from) ~= nil, "log line")
	end,
}

-- Saved with the target dead and not reported, plus a lie waiting for its check.
SC.saveload = append(bounty_setup(), {
	function() obj("target"):kill(db.actor) end,
	wait_for(function() return rec() and rec().done end, 8000),
	function()
		state().checks[1] = { id = "test", kind = "bounty", due = imt_core.now_h() + 1000, done = true, faction = "stalker",
			name = "test", level = level.name() }
		state().lies.dolg = 2
		out("DATA saveload %s %d %d %d", ctx.task, rec().marker, rec().pda or 0, ctx.ids.giver)
		exec_console_cmd("save " .. TEST_SAVE)
		return 4000
	end,
	function() return "load", TEST_SAVE end,
	function()
		local id, marker, pda, giver = string.match(DATA or "", "^(%S+) (%d+) (%d+) (%d+)$")
		if not id then check("data", false, "no ids after the load") return end
		ctx.task, ctx.marker, ctx.pda, ctx.ids.giver = id, tonumber(marker), tonumber(pda), tonumber(giver)
		return 4000
	end,
	function()
		local r = rec()
		if not info() then check("save_written", false, "the task isn't in this save: it was not written (test setup)") return end
		check("record", r and r.done, "kept, done")
		if not r then return end
		eq("marker", r.marker, ctx.marker)
		eq("pda", r.pda or 0, ctx.pda)
		eq("stage", info().stage, 0)
		check("circle_back", r.spot and level.map_has_object_spot(r.marker, r.spot) ~= 0, tostring(r.spot))
		eq("lies", state().lies.dolg, 2)
		eq("checks", #state().checks, 1)
		pass_timer()
		eq("accepted", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function() check("task_over", db.actor:get_task(ctx.task, true) == nil, "reported after the load") end,
})

------------------------------------------------------------------------------------------------------------------
-- 1.4.0: more pay (imt_bargain). A win or a failure is forced by the lowest and highest chance (100 / 0 %).
-- The job is a vanilla bounty with "enabled" off, made ready by its stage: nobody is killed, so nobody turns hostile.
------------------------------------------------------------------------------------------------------------------

-- giver of a faction that isn't the player's own (threats) with a known goodwill of 500
local function neutral_giver()
	local mine = get_actor_true_community()
	for _, f in ipairs({ "csky", "ecolog", "freedom", "stalker" }) do
		if f ~= mine and relation_registry.community_relation(f, character_community(db.actor)) > -500 then
			relation_registry.set_community_goodwill(f, AC_ID, 500)
			ctx.faction = f
			out("player %s, giver %s", mine, f)
			spawn("giver", { "sim_default_" .. f .. "_2", "sim_default_" .. f .. "_1" }, 5, 0)
			return
		end
	end
	check("neutral_faction", false, "none that is not hostile (test setup)")
end
-- The limits have no option: written into the mod's live settings, until the next set_option.
local function force(kind, percent)
	imt_mcm.cfg[kind .. "_min"] = percent
	imt_mcm.cfg[kind .. "_max"] = percent
end
local function make_ready()
	info().stage = task_manager.task_ini:r_float_ex(ctx.task, "stage_complete") or 254
end
local function hand_in()
	make_ready()
	eq("turn_in_offered", axr_task_manager.get_first_finished_task(obj("giver"), true), ctx.task)
	ctx.from, ctx.money = marks(), db.actor:money()
	dialogs.npc_sim_set_finished_task_complete(db.actor, obj("giver"))
end
local function kinds()
	return (imt_dialog.can_bargain() and "bargain" or "") .. (imt_dialog.can_threaten() and ",threat" or "")
end
-- The player's line, then the giver's answer line, whose action pays
local function answer(line)
	imt_dialog[line]()
	imt_dialog.pay_won()
end
local function job_steps()
	return {
		neutral_giver,
		function() spawn("target", STALKER, 25, 40) end,
		wait_online({ "giver", "target" }),
		function() give_bounty(ctx.ids.target, ctx.ids.giver) return 3000 end,
	}
end
-- What the pay must be, from the mod's log line "<id>: <extra> on top of <pay>" and the money itself
local function check_extra(percent)
	local extra, pay = string.match(seen(" on top of ", ctx.from) or "", "(%d+) on top of (%d+)")
	extra, pay = tonumber(extra), tonumber(pay)
	check("extra_known", extra and pay and pay > 0, "%s on top of %s", tostring(extra), tostring(pay))
	if not extra then return end
	local want = math.min(math.floor(pay * percent / 100 / 50 + 0.5) * 50, 5000)
	eq("extra", extra, want)
	eq("money", db.actor:money() - ctx.money, pay + extra)
end
local function goodwill_lost(name, before, base)
	local want = base * (game_difficulties.get_eco_factor("goodwill") or 1)
	local lost = before - goodwill(ctx.faction)
	check(name, math.abs(lost - want) <= 2, "lost %s, expected %s", tostring(lost), tostring(want))
end
local function heat_of(faction)
	local api = coh_contracts and coh_contracts.api
	return api and api.heat and (api.heat()[faction] or 0)
end
local function check_heat(before)
	if not before then skip("heat", "Contract on Your Head is not enabled") return end
	check("heat_line", seen("heat +15 for " .. ctx.faction, ctx.from) ~= nil, "log line")
	local got = heat_of(ctx.faction) - before
	check("heat", got > 0 and got <= 45, "+%.1f (15 x that mod's multiplier)", got)
end

-- After the pay has come: both lines, a success, no goodwill lost, one try
SC.pay_bargain = append(job_steps(), {
	function() force("bargain", 100) hand_in() return 3000 end,
	function()
		check("job_over", task_over(), "engine task closed")
		check("paid", db.actor:money() > ctx.money, "%d -> %d", ctx.money, db.actor:money())
		eq("offered", kinds(), "bargain,threat")
		check("odds_word", string.find(imt_dialog.bargain_text(), game.translate_string("st_imt_odds_likely"), 1, true) ~= nil,
			imt_dialog.bargain_text())
		out("threat line: %s", imt_dialog.threat_text())
		ctx.good, ctx.heat = goodwill(ctx.faction), heat_of(ctx.faction)
		answer("bargain")
		out("answer: %s", imt_dialog.get_answer())
		eq("goodwill_same", goodwill(ctx.faction), ctx.good)
		eq("one_try", kinds(), "")
		eq("remembered", (state().bargains[ctx.ids.giver] or {}).n, 1)
		check("no_heat", not seen("heat +", ctx.from), "bargaining raises none")
		return 1000
	end,
	function() check_extra(20) end,
})

-- Refused: 50 goodwill, no money, still work from him
SC.pay_bargain_fail = append(job_steps(), {
	function() force("bargain", 0) hand_in() return 3000 end,
	function()
		ctx.money = db.actor:money()
		ctx.good = goodwill(ctx.faction)
		answer("bargain")
		out("answer: %s", imt_dialog.get_answer())
		goodwill_lost("goodwill", ctx.good, 50)
		eq("not_angry", state().angry[ctx.ids.giver], nil)
		eq("one_try", kinds(), "")
		return 1500
	end,
	function() eq("no_money", db.actor:money(), ctx.money) end,
})

-- Answered at once, before the engine has paid: the extra comes with the pay. Goodwill and heat go in the same moment.
SC.pay_threat = append(job_steps(), {
	-- Contract on Your Head puts its table into the save data at a save
	function() exec_console_cmd("save " .. TEST_SAVE) return 4000 end,
	function()
		force("threat", 100)
		hand_in()
		eq("offered_at_once", kinds(), "bargain,threat")
		ctx.good, ctx.heat = goodwill(ctx.faction), heat_of(ctx.faction)
		answer("threaten")
		out("answer: %s", imt_dialog.get_answer())
		goodwill_lost("goodwill", ctx.good, 150)
		check_heat(ctx.heat)
		eq("not_angry", state().angry[ctx.ids.giver], nil)
		return 3000
	end,
	function()
		check_extra(50)
		if not ctx.heat then return end
		local data = alife_storage_manager.get_state().coh_contracts
		local g = data and data.grudges and data.grudges[ctx.faction]
		if not data then skip("reason", "no save data of that mod yet") return end
		local found = 0
		for _, id in ipairs(g and g.events or {}) do if id == "st_imt_why_threat" then found = found + 1 end end
		eq("reason_once", found, 1)
	end,
})

-- Failed threat: no money, no work from him, also after a load; the next job's roll is the same after the load.
local function roll_line()
	local from = marks()
	imt_bargain.begin(ctx.task, ctx.ids.giver)
	return string.match(seen(ctx.task .. ": bargain ", from) or "", "roll ([%d%.]+).-roll ([%d%.]+)")
end
SC.pay_threat_fail = append(job_steps(), {
	function() force("threat", 0) hand_in() return 3000 end,
	function()
		ctx.money = db.actor:money()
		ctx.good, ctx.heat = goodwill(ctx.faction), heat_of(ctx.faction)
		answer("threaten")
		out("answer: %s", imt_dialog.get_answer())
		goodwill_lost("goodwill", ctx.good, 150)
		check_heat(ctx.heat)
		local left = (state().angry[ctx.ids.giver] or 0) - imt_core.now_h()
		check("angry_72h", left > 71 and left <= 72, "%.1f h", left)
		eq("no_work", axr_task_manager.get_first_available_task(obj("giver"), true), nil)
		check("not_enemy", obj("giver"):relation(db.actor) ~= game_object.enemy, "he stays peaceful")
		return 1500
	end,
	function()
		eq("no_money", db.actor:money(), ctx.money)
		give_bounty(ctx.ids.target, ctx.ids.giver)
		return 3000
	end,
	function()
		local b, t = roll_line()
		check("roll", b ~= nil, "bargain %s, threat %s", tostring(b), tostring(t))
		if not b then return end
		out("DATA pay_threat_fail %s %d %s %s", ctx.task, ctx.ids.giver, b, t)
		exec_console_cmd("save " .. TEST_SAVE)
		return 4000
	end,
	function() return "load", TEST_SAVE end,
	function()
		local id, giver, b, t = string.match(DATA or "", "^(%S+) (%d+) (%S+) (%S+)$")
		if not id then check("data", false, "no ids after the load") return end
		ctx.task, ctx.ids.giver = id, tonumber(giver)
		if not info() then check("save_written", false, "the task isn't in this save: it was not written (test setup)") return end
		check("still_angry", state().angry[ctx.ids.giver] ~= nil, "saved")
		local b2, t2 = roll_line()
		eq("same_roll_bargain", b2, b)
		eq("same_roll_threat", t2, t)
	end,
})

-- The mod's own report dialog: the proof bonus counts as pay. The giver isn't a loner: one who sees a loner die may resent it,
-- and then no line is offered (run 20261222-233355).
SC.pay_report = append(job_steps(), {
	wait_for(function() return rec() and rec().marker end, 8000),
	function()
		check("covered", rec() ~= nil, "record of %s", tostring(ctx.task))
		force("bargain", 100)
		obj("target"):kill(db.actor)
	end,
	wait_for(function() return rec() and rec().pda and level.object_by_id(rec().pda) end, 8000),
	function()
		local o = rec() and rec().pda and level.object_by_id(rec().pda)
		check("pda_online", o ~= nil, "on the body")
		if o then obj("target"):transfer_item(o, db.actor) end
		return 1500
	end,
	function()
		ctx.from, ctx.money = marks(), db.actor:money()
		imt_dialog.list_tasks(db.actor, obj("giver"))
		imt_dialog.report_pda_1(db.actor, obj("giver"))
		out("attitude: giver %s, goodwill of %s %s", tostring(obj("giver"):general_goodwill(db.actor)), ctx.faction, tostring(goodwill(ctx.faction)))
		if not imt_dialog.can_bargain() then skip("offered", "no line: his attitude after the kill?") ctx.none = true end
		return 3000
	end,
	function()
		if ctx.none then return end
		check("proof_bonus", seen("bonus ", ctx.from) ~= nil, "log line")
		answer("bargain")
		return 1000
	end,
	function() if not ctx.none then check_extra(20) end end,
})

-- Real clicks in the game's own dialog for a finished job (input from outside, suites\imt.md)
SC.pay_dialog = append(job_steps(), {
	function()
		force("threat", 100)
		make_ready()
		ctx.from, ctx.money, ctx.good = marks(), db.actor:money(), goodwill(ctx.faction)
		db.actor:run_talk_dialog(obj("giver"), false)
		return 3000
	end,
	function()
		check("talking", db.actor:is_talking(), "dialog window")
		out("WAIT click pay: the finished job > the [Threaten ...] line > bye (120 s)")
	end,
	wait_for(function() return seen(": threat worked", ctx.from) end, 120000),
	function()
		check("clicked", seen(": threat worked", ctx.from) ~= nil, "threatened by click")
		return 3000
	end,
	function()
		check_extra(50)
		if db.actor:is_talking() then db.actor:stop_talk() end
	end,
})

------------------------------------------------------------------------------------------------------------------
-- 1.5.0: preset, second chance, location lies, asking around
------------------------------------------------------------------------------------------------------------------

SC.preset = {
	function()
		set_option("custom_balance", false)
		for _, case in ipairs({ { "easy", 150, 40, 0 }, { "normal", 200, 60, 1 }, { "hard", 300, 80, 3 } }) do
			set_option("balance", case[1])
			eq(case[1] .. "_radius", imt_mcm.cfg.radius, case[2])
			eq(case[1] .. "_loc_found", imt_mcm.cfg.loc_found, case[3])
			eq(case[1] .. "_timer", imt_mcm.cfg.report_timer, case[4])
		end
		set_option("radius", 75)
		eq("hidden_slider_ignored", imt_mcm.cfg.radius, 300)
		set_option("custom_balance", true)
		eq("custom_slider", imt_mcm.cfg.radius, 75)
		local tree = imt_mcm.on_mcm_load()
		local hidden = 0
		for _, o in ipairs(tree.gr) do
			if o.type == "track" then
				hidden = hidden + 1
				set_option("custom_balance", false)
				check("hidden_" .. o.id, o.precondition and not o.precondition[1](), "not shown without Custom balance")
			end
		end
		check("sliders", hidden > 0, "%d sliders", hidden)
	end,
}

local function second_steps(killed)
	return {
		function()
			state().lies = {}
			pass_timer()
			eq("believed", imt_core.report(ctx.task, false), "ok")
		end,
		wait_for(function() return rec() == nil end, 8000),
		function()
			local c = state().checks[1]
			if not c then check("check", false, "no truth check") return end
			ctx.faction, ctx.good, ctx.from = c.faction, goodwill(c.faction), marks()
			make_due()
		end,
		wait_for(function() return state().checks[1] and state().checks[1].second end, 8000),
		function()
			local c = state().checks[1]
			check("second_chance", c and c.second, "check waits")
			if not c then return end
			goodwill_lost("half", ctx.good, 75)
			eq("lie_on_record", state().lies[ctx.faction], 1)
			local h = c.due - imt_core.now_h()
			check("one_day", h > 23.5 and h <= 24, "%.2f h", h)
			if killed then obj("target"):kill(db.actor) end
			return 2000
		end,
		function()
			ctx.good = goodwill(ctx.faction) -- after the kill, which costs goodwill by itself (a loner target)
			make_due()
			return 6000
		end,
		function()
			eq("checks", #state().checks, 0)
			if killed then
				eq("lie_removed", state().lies[ctx.faction], nil)
				eq("nothing_more", goodwill(ctx.faction), ctx.good)
			else
				eq("lie_stays", state().lies[ctx.faction], 1)
				goodwill_lost("other_half", ctx.good, 75)
			end
		end,
	}
end
SC.second = append(bounty_setup(), second_steps(true))
SC.second_alive = append(bounty_setup(), second_steps(false))

SC.ask = append(bounty_setup(), {
	function()
		eq("full", rec().full_radius, 200)
		ctx.marker = rec().marker
		local function answered()
			for _ = 1, 200 do
				if imt_core.ask(obj("giver"), ctx.task) then return true end
			end
		end
		check("answer", answered(), "a true answer")
		eq("narrowed", rec().full_radius, 150)
		check("new_marker", rec().marker ~= ctx.marker, "placed again")
		local se = alife_object(ctx.target)
		local d = imt_rules.distance_2d(rec().x, rec().z, se.position.x, se.position.z)
		check("inside", d <= rec().radius, "target %.0f m from the centre, radius %.0f", d, rec().radius)
		for _ = 1, 4 do answered() end
		eq("floor", rec().full_radius, 75)
		return 3000
	end,
	function() eq("stays_narrow", rec().full_radius, 75) end,
})

-- A spawned mutant squad that holds an empty location near the player (as find_mutant_place does far away).
-- Diagnosis: who gives a held squad another location (run 20261223-162106: within 1 s of spawning).
local held = {}
local function trace_assign()
	if held.traced then return end
	held.traced = true
	local orig = SIMBOARD.assign_squad_to_smart
	SIMBOARD.assign_squad_to_smart = function(board, squad, smart_id, ...)
		local place = squad and held[squad.id]
		if place and smart_id ~= place then
			local own = alife_object(place)
			out("squad %d leaves %d for %s: action %s, assigned %s, current %s, task_target %s, script_target %s, stay %s, idle %s, precondition %s",
				squad.id, place, tostring(smart_id), tostring(squad.current_action), tostring(squad.assigned_target_id),
				tostring(squad.current_target_id), tostring(squad.task_target_id), tostring(squad:get_script_target()),
				tostring(squad.stay_time and game.get_game_time():diffSec(squad.stay_time)), tostring(squad.idle_time),
				tostring(own and own:target_precondition(squad, true)))
			out("%s", (string.gsub(debug.traceback(), "%s*\n%s*", " | ")))
		end
		return orig(board, squad, smart_id, ...)
	end
end
local function held_squad(smart_id, sec)
	trace_assign()
	local sq = SIMBOARD:create_squad(alife_object(smart_id), sec)
	if not sq then return end
	held[sq.id] = smart_id
	sq.get_script_target = function() return nil end -- clearing the fields isn't enough: it still got one (run 20261223-164707)
	sq.scripted_target, sq.random_targets, sq.action_condlist = nil, nil, nil
	sq.assigned_target_id, sq.current_target_id, sq.current_action, sq.stay_time = smart_id, smart_id, 1, game.get_game_time()
	return sq
end
local function near_setup()
	return {
		function() spawn("giver", STALKER, 6, 0) end,
		wait_online({ "giver" }),
		function()
			obj("giver"):invulnerable(true) -- the held mutants are near (run 20261223-165323: the giver died mid-scenario)
			local best, smart = 280, nil
			for id, smrt in pairs(SIMBOARD.smarts) do
				local se = smrt.smrt
				if se and is_empty(smrt.squads) and imt_map.level_of(se) == level.name() and not simulation_objects.base_smarts[se:name()] then
					local d = se.position:distance_to(db.actor:position())
					if d < best then best, smart = d, id end
				end
			end
			for _, sec in ipairs(MUTANT_SQUADS) do
				local fac = smart and system_ini():section_exist(sec) and system_ini():r_string_ex(sec, "faction")
				local id = fac and is_squad_monster[fac] and mutant_task(fac)
				local sq = id and held_squad(smart, sec)
				if sq then
					ctx.smart, ctx.squad, ctx.section = smart, sq.id, sec
					out("%d m away", best)
					give_zone(id)
					return
				end
			end
			skip("place", "no empty location within 280 m, free mutant task or squad")
		end,
		wait_for(function() return not ctx.squad or (rec() and rec().marker) end, 8000),
	}
end

-- Why a listed squad leaves the location (run 20261223-155751: "gone" before any kill).
local function squad_state()
	local sq, smart = alife_object(ctx.squad), alife_object(ctx.smart)
	if not (sq and smart) then return "squad or smart gone" end
	return string.format("in_list %s, smart_id %s, assigned %s, current %s, action %s, npcs %d, online %s, accepted %s, done %s",
		tostring(SIMBOARD.smarts[ctx.smart].squads[ctx.squad]), tostring(sq.smart_id), tostring(sq.assigned_target_id),
		tostring(sq.current_target_id), tostring(sq.current_action), sq:npc_count(), tostring(sq.online),
		tostring(smart:target_precondition(sq, true)), tostring(rec() and rec().done))
end
local function watch_squad(ms)
	local deadline, last
	return function()
		if not ctx.squad then return end
		deadline = deadline or time_global() + ms
		local now = squad_state()
		if now ~= last then
			last = now
			local sq, smart = alife_object(ctx.squad), alife_object(ctx.smart)
			out("squad %d (location %d): %s, %d m from it", ctx.squad, ctx.smart, now,
				sq and smart and sq.position:distance_to(smart.position) or -1)
		end
		if time_global() < deadline then return "again" end
		deadline = nil
	end
end

SC.loc_list = append(near_setup(), {
	wait_for(function() return not ctx.squad or (rec() and rec().squads) end, 8000),
	function()
		if not ctx.squad then return end
		local sq, smart = alife_object(ctx.squad), alife_object(ctx.smart)
		out("at listing: %s; %s", squad_state(),
			sq and smart and string.format("%d m from the location", sq.position:distance_to(smart.position)) or "-")
		check("listed", rec().squads and rec().squads[ctx.squad], "the mutant squad is in the location's own list")
		if not (rec().squads and rec().squads[ctx.squad]) then ctx.squad = nil return end
		check("not_done", not rec().done, "held")
		local sq2 = held_squad(ctx.smart, ctx.section)
		ctx.newcomer = sq2 and sq2.id
		check("newcomer", sq2 ~= nil, "second squad")
		out("after the newcomer: %s", squad_state())
	end,
	watch_squad(3000),
	function()
		if not ctx.squad then return end
		local sq = alife_object(ctx.squad)
		for m in sq:squad_members() do
			local o = level.object_by_id(m.id)
			if o and o:alive() then o:kill(db.actor) ctx.killed = m.id break end
		end
		if not ctx.killed then skip("kill", "no member online") end
		return 3000
	end,
	function()
		if not ctx.squad then return end
		if ctx.killed then eq("kill_counted", rec().kills, 1) end
		check("still_not_done", not rec().done, "the first squad is still there")
		ctx.from = marks()
		local sq = alife_object(ctx.squad)
		if sq then SIMBOARD:remove_squad(sq) end
	end,
	wait_for(function() return not ctx.squad or (rec() and rec().done) end, 10000),
	function()
		if not ctx.squad then return end
		check("done", rec().done, "newcomers don't count")
		check("by_list", seen("the squads found there are gone", ctx.from) ~= nil, "log line")
		local sq = ctx.newcomer and alife_object(ctx.newcomer)
		if sq then SIMBOARD:remove_squad(sq) end
	end,
})

SC.loc_lie = append(near_setup(), {
	function()
		if not ctx.squad then return end
		state().lies = {}
		set_option("loc_found", 100)
		check("not_done", not rec().done, "held")
		ctx.from = marks()
		pass_timer()
		eq("believed", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return not ctx.squad or rec() == nil end, 8000),
	function()
		if not ctx.squad then return end
		local c = state().checks[1]
		check("check", c and c.kind == "zone" and c.found, "decided at the report")
		if not c then ctx.squad = nil return end
		ctx.faction, ctx.good = c.faction, goodwill(c.faction)
		make_due()
	end,
	wait_for(function() return not ctx.squad or seen("lie 1 to", ctx.from) end, 8000),
	function()
		if not ctx.squad then return end
		goodwill_lost("goodwill", ctx.good, 150)
		eq("lies", state().lies[ctx.faction], 1)
		local sq = alife_object(ctx.squad)
		if sq then SIMBOARD:remove_squad(sq) end
	end,
})

------------------------------------------------------------------------------------------------------------------
-- Older gaps: a real level change, circles at a level's border, removing the mod
------------------------------------------------------------------------------------------------------------------

-- Another level with a smart terrain: its game vertex, or nil
local function vertex_elsewhere()
	for _, name in ipairs({ "l01_escape", "l02_garbage", "k00_marsh" }) do
		for _, smrt in pairs(SIMBOARD.smarts) do
			local se = name ~= level.name() and smrt.smrt
			if se and imt_map.level_of(se) == name then return se.m_game_vertex_id, name end
		end
	end
end

-- -Isolated only: every level change writes "player - autosave".
SC.map_change = append(bounty_setup(), {
	function()
		if not rec() then return end
		state().checks, state().lies = {}, { dolg = 2 }
		local there, name = vertex_elsewhere()
		if not there then check("other_level", false, "none found (test setup)") return end
		out("DATA map %s %d %d %d %s %s", ctx.task, rec().marker, ctx.ids.giver, db.actor:game_vertex_id(), level.name(), name)
		return "travel", there
	end,
	function()
		local task, marker, giver, back, from, to = string.match(DATA or "", "^(%S+) (%d+) (%d+) (%d+) (%S+) (%S+)$")
		if not task then check("data", false, "no ids after the level change") return end
		ctx.task, ctx.marker, ctx.ids.giver, ctx.back, ctx.home = task, tonumber(marker), tonumber(giver), tonumber(back), from
		eq("arrived", level.name(), to)
		return 5000
	end,
	function()
		local r = rec()
		check("record", r ~= nil and info() ~= nil, "kept on another level")
		if not (r and info()) then return end
		eq("marker", r.marker, ctx.marker)
		eq("marker_level", r.level, ctx.home)
		eq("stage", info().stage, 0)
		check("circle", r.spot and level.map_has_object_spot(r.marker, r.spot) ~= 0, tostring(r.spot))
		eq("lies_kept", state().lies.dolg, 2)
		state().lies[r.faction] = nil
		pass_timer()
		eq("lie_believed", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 10000),
	function()
		eq("check_waits", #state().checks, 1)
		if not ctx.back then return end
		out("DATA map %s %d %d %d %s %s", ctx.task, ctx.marker, ctx.ids.giver, ctx.back, level.name(), ctx.home)
		return "travel", ctx.back
	end,
	function()
		local to = string.match(DATA or "", "(%S+)$")
		eq("back", level.name(), to)
		return 5000
	end,
	function()
		local c = state().checks[1]
		check("check_kept", c ~= nil, "after the second level change")
		if not c then return end
		ctx.faction, ctx.good, ctx.from = c.faction, goodwill(c.faction), marks()
		make_due()
	end,
	wait_for(function() return not ctx.faction or seen("lie 1 to", ctx.from) end, 10000),
	function()
		if not ctx.faction then return end
		eq("lie_counted", state().lies[ctx.faction], 1)
		check("goodwill_lost", goodwill(ctx.faction) < ctx.good, "%s -> %s", tostring(ctx.good), tostring(goodwill(ctx.faction)))
	end,
})

-- Distance of a point to the nearest border, and the runner's own test that a drawn circle is inside (4 % ladder step).
local function border_gap(x, z, b) return math.min(x - b.x1, b.x2 - x, z - b.z1, b.z2 - z) end
local function check_fit(label)
	local r = rec()
	if not (r and r.marker and r.radius) then check("circle_" .. label, false, "no circle") return end
	local b = imt_map.level_map(r.level)
	local gap = border_gap(r.x, r.z, b)
	local dist = math.sqrt((r.x - r.px) ^ 2 + (r.z - r.pz) ^ 2)
	check("inside_" .. label, gap >= r.radius * 1.04 - 0.1, "%.0f m to the border, radius %.0f", gap, r.radius)
	check("holds_target_" .. label, dist <= r.radius, "%.0f m from the centre", dist)
	check("size_" .. label, r.radius >= RADIUS * 0.5 and r.radius <= RADIUS, "%.0f m", r.radius)
end
local function fit_steps(name)
	return {
		function()
			local b, best, gap = imt_map.level_map(name), nil, nil
			for _, smrt in pairs(SIMBOARD.smarts) do
				local se = smrt.smrt
				if b and se and imt_map.level_of(se) == name then
					local d = border_gap(se.position.x, se.position.z, b)
					if d >= 25 and (not gap or d < gap) then best, gap = se, d end
				end
			end
			if not best then check("place_" .. name, false, "no smart terrain (test setup)") return end
			local se = alife_create(STALKER[1], best.position, best.m_level_vertex_id, best.m_game_vertex_id)
			if not se then check("target_" .. name, false, "not created (test setup)") return end
			out("%s: target at %s, %.0f m from the border", name, best:name(), gap)
			give_bounty(se.id, ctx.ids.giver)
		end,
		wait_for(function() return rec() and rec().marker end, 8000),
		function()
			check_fit(name)
			local r = rec()
			if not (r and r.marker) then return end
			level.map_pan_to(r.level, r.x, r.z, true)
			return 3000
		end,
		function() out("WAIT shot %s", name) return 6000 end,
	}
end
SC.fit = append(append(append({
	function() give_pda() spawn("giver", STALKER, 6, 0) return 1500 end,
	wait_online({ "giver" }),
	function() equip_pda() return 1500 end,
	function()
		local dev = db.actor:item_in_slot(8)
		if dev and get_console_cmd(1, "g_3d_pda") then
			db.actor:make_item_active(dev)
		else
			ActorMenu.get_pda_menu():ShowDialog(true)
		end
		return 4000
	end,
	function() ActorMenu.get_pda_menu():SetActiveSubdialog("eptTasks") return 3000 end,
}, fit_steps("l05_bar")), fit_steps("l06_rostok")), {
	-- a circle of 1.1.0 or older that sticks out of its level is placed again after the load
	function()
		local r = rec()
		local b = r and r.marker and imt_map.level_map(r.level)
		if not b then check("old_setup", false, "no circle") return end
		r.x, r.radius, r.full_radius = b.x1 + 20, nil, nil
		out("DATA fit %s %d", ctx.task, r.marker)
		exec_console_cmd("save " .. TEST_SAVE)
		return 4000
	end,
	function() return "load", TEST_SAVE end,
	function()
		local id, marker = string.match(DATA or "", "^(%S+) (%d+)$")
		ctx.task, ctx.marker = id, tonumber(marker)
		check("save_written", id and info() ~= nil, "the task is in the save")
		return 4000
	end,
	function()
		local r = rec()
		check("old_replaced", r and r.marker ~= ctx.marker, "marker %s -> %s", tostring(ctx.marker), tostring(r and r.marker))
		check_fit("old")
	end,
})

-- Removing the mod as the readme says: remove_make finishes one job and cancels one, then saves claude_imt_removed.
-- remove_check loads that save in a profile without the mod.
local REMOVED_SAVE = "claude_imt_removed"
SC.remove_make = append(bounty_setup("second"), {
	function() obj("target"):kill(db.actor) end,
	wait_for(function() return rec() and rec().done and rec().pda end, 8000),
	function()
		if not rec() then return end
		check("pda", rec().pda ~= nil, "on the body")
		ctx.pda = rec().pda
		pass_timer()
		eq("reported", imt_core.report(ctx.task, false), "ok")
	end,
	wait_for(function() return rec() == nil end, 8000),
	function() give_bounty(ctx.ids.second, ctx.ids.giver) end,
	wait_for(function() return rec() and rec().marker end, 8000),
	function() task_manager.get_task_manager():set_task_cancelled(ctx.task) end,
	wait_for(function() return rec() == nil end, 8000),
	function() return 15000 end,
	function()
		local se = ctx.pda and alife_object(ctx.pda)
		check("pda_gone", not (se and se:section_name() == "imt_target_pda"), "released with the job")
		eq("trash", #state().trash, 0)
		local left = {}
		for id in pairs(state().tasks) do
			left[#left + 1] = id
			task_manager.get_task_manager():set_task_cancelled(id)
		end
		out("jobs of the save itself, cancelled too: %s", table.concat(left, ", "))
		return 15000
	end,
	function()
		check("no_jobs", next(state().tasks) == nil, "all covered jobs are over")
		exec_console_cmd("save " .. REMOVED_SAVE)
		return 5000
	end,
})
SC.remove_check = {
	function()
		check("mod_gone", imt_core == nil and imt_mcm == nil, "its scripts aren't loaded")
		check("item_gone", not system_ini():section_exist("imt_target_pda"), "nor its item")
		spawn("giver", STALKER, 6, 0)
		spawn("target", STALKER, 25, 40)
	end,
	wait_online({ "giver", "target" }),
	function() give_bounty(ctx.ids.target, ctx.ids.giver) return 5000 end,
	function()
		check("vanilla_job", info() ~= nil, "a new bounty runs")
		if not info() then return end
		eq("vanilla_marker", info().current_target, ctx.ids.target)
		obj("target"):kill(db.actor)
	end,
	wait_for(function() return info() and info().stage ~= 0 end, 10000),
	function()
		check("vanilla_done", info() and info().stage ~= 0, "the kill is noticed as in the base game")
		exec_console_cmd("save " .. TEST_SAVE)
		return 5000
	end,
	function() out("DATA removed %s", ctx.task) return "load", TEST_SAVE end,
	function()
		ctx.task = DATA
		check("saves_and_loads", ctx.task and info() ~= nil, "without the mod")
	end,
}

local VANILLA_PAY = { ["imt/enabled"] = false, ["ysc/chance_1"] = 0, ["ysc/chance_2"] = 0, ["ysc/chance_3"] = 0, ["ysc/chance_4"] = 0,
	["ysc/pity"] = 0, ["hardcore_saves/enabled"] = false }
local VALUES = {
	pay_bargain = VANILLA_PAY, pay_bargain_fail = VANILLA_PAY, pay_threat = VANILLA_PAY, pay_threat_fail = VANILLA_PAY,
	pay_dialog = VANILLA_PAY,
	pay_report = { ["ysc/chance_1"] = 0, ["ysc/chance_2"] = 0, ["ysc/chance_3"] = 0, ["ysc/chance_4"] = 0, ["ysc/pity"] = 0 },
	hardcore = { ["imt/difficulty"] = 2, ["imt/scan_interval"] = 10 },
	dead_time = { ["imt/difficulty"] = 2 },
	rumour   = { ["imt/rumour_min"] = 5, ["imt/rumour_max"] = 3 }, -- reversed on purpose
	lie      = { ["imt/angry_clients"] = true, ["imt/second_chance"] = false, ["hardcore_saves/enabled"] = false },
	disabled = { ["imt/enabled"] = false },
	advance = { ["ysc/chance_1"] = 0, ["ysc/chance_2"] = 0, ["ysc/chance_3"] = 0, ["ysc/chance_4"] = 0, ["ysc/pity"] = 0 },
	blameless = { ["imt/enabled"] = false },
	saveload = { ["hardcore_saves/enabled"] = false }, -- that mod refuses saves away from a camp
	fit = { ["hardcore_saves/enabled"] = false },
	remove_make = { ["hardcore_saves/enabled"] = false },
	remove_check = { ["hardcore_saves/enabled"] = false },
	mutant_zone = { ["imt/location_check"] = false }, -- its checks expect the report timer alone
}
local function scenario_values(name)
	local t = { ["imt/debug"] = true }
	for k, v in pairs(DEFAULTS) do
		if k ~= "debug" then t["imt/" .. k] = v end
	end
	t["imt/custom_balance"] = true -- the sliders count, so scenarios can set them
	for k, v in pairs(VALUES[name] or {}) do t[k] = v end
	return t
end

local function finish_run(why)
	out("RUN END %s (%s)", RUN_ID, why)
	S.quit = true
	exec_console_cmd("flush")
	exec_console_cmd("quit")
end

local function load_save(name)
	gen = gen + 1
	S.loading = true
	exec_console_cmd("load " .. name)
end

local function result()
	local errors = {}
	for i = 1, #SEEN do
		local l = SEEN[i]
		if string.find(l, "[IMT] !", 1, true) then
			errors[#errors + 1] = l
		end
	end
	if #errors > 0 then check("no_mod_error_lines", false, table.concat(errors, " / ")) end
	local v = #ctx.fail > 0 and "FAIL" or (#ctx.skip > 0 and "UNCLEAR" or (ctx.pass > 0 and "PASS" or "UNCLEAR"))
	out("RESULT %s %s %d checks passed, failed: %s, skipped: %s", ctx.name, v, ctx.pass,
		#ctx.fail > 0 and table.concat(ctx.fail, ", ") or "-", #ctx.skip > 0 and table.concat(ctx.skip, ", ") or "-")
	S.i = S.i + 1
	if not S.list[S.i] then
		finish_run("done")
		return
	end
	load_save(SAVE)
end

local function new_ctx(name)
	return { name = name, sc = SC[name], step = 1, pass = 0, fail = {}, skip = {}, ids = {}, want = {} }
end

local function step(now)
	if S.quit or S.loading then return end
	if now < (S.next or 0) then return end
	S.next = now + 200
	if not db.actor then return end
	if not ctx then
		local name = S.list[S.i]
		ctx = new_ctx(name)
		out("SCENARIO %s", name)
		if not ctx.sc then
			check("known", false, "unknown scenario")
			result()
			return
		end
		if S.resume_step then
			ctx.step = S.resume_step
			ctx.pass = S.resume_pass or 0
			if S.resume_fail and S.resume_fail ~= "-" then
				for w in string.gmatch(S.resume_fail, "[^,]+") do ctx.fail[#ctx.fail + 1] = w end
			end
			S.resume_step = nil
		end
	end
	if not db.actor:alive() then
		check("alive", false, "the player died")
		result()
		return
	end
	local f = ctx.sc[ctx.step]
	if not f then
		result()
		return
	end
	if ctx.fail[1] and string.find(ctx.fail[#ctx.fail], "^online_") then
		result()
		return
	end
	local ok, r, arg = pcall(f)
	if not ok then
		check("step_" .. ctx.step, false, "script error: %s", tostring(r))
		ctx.step = ctx.step + 1
		return
	end
	if r == "again" then return end
	if r == "load" then
		out("RELOAD %s %d %d %s", ctx.name, ctx.step + 1, ctx.pass, #ctx.fail > 0 and table.concat(ctx.fail, ",") or "-")
		load_save(arg)
		return
	elseif r == "travel" then
		out("RELOAD %s %d %d %s", ctx.name, ctx.step + 1, ctx.pass, #ctx.fail > 0 and table.concat(ctx.fail, ",") or "-")
		S.loading = true
		gen = gen + 1
		local v = game_graph():vertex(arg)
		ChangeLevel(v:level_point(), v:level_vertex_id(), arg, vector():set(0, 0, 0))
		return
	end
	ctx.step = ctx.step + 1
	S.next = now + (type(r) == "number" and r or 300)
end

local function actor_on_first_update()
	S.next = time_global() + SETTLE
	S.loading = nil
	gen = gen + 1
	local my = gen
	
	-- keep spawned and stray NPCs from killing the player during a scenario
	level.add_call(function()
		if my ~= gen then return true end
		if db.actor and db.actor:alive() then db.actor.health = 1 end
		-- no hits at all: friends of a killed loner shoot back (run 20261217-072156 ended in a death)
		bind_stalker_ext.invulnerable_time = time_global() + 60000
		local ok, why = pcall(step, time_global())
		if not ok then
			out("! runner error: %s", tostring(why))
			finish_run("runner error")
			return true
		end
		return false
	end, function() end)
	out("loaded: %s, scenario %d of %d", tostring(level.name()), S.i, #S.list)
end

local function results_so_far()
	local fs = getFS and getFS()
	local path = fs and fs:update_path("$logs$", NAME)
	local f = path and io.open(path, "r")
	if not f then return nil end
	local n, reload, data
	for line in f:lines() do
		if string.find(line, "RUN BEGIN " .. RUN_ID .. ":", 1, true) then
			n, reload, data = 0, nil, nil
		elseif n and string.find(line, " RESULT ", 1, true) then
			n = n + 1
			reload, data = nil, nil
		elseif n then
			reload = string.match(line, " RELOAD (.-)%s*$") or reload
			data = string.match(line, " DATA %S+ (.-)%s*$") or data
		end
	end
	f:close()
	return n, reload, data
end

local function install()
	local get = ui_mcm and ui_mcm.get
	if get then
		ui_mcm.get = function(path, ...)
			local v = path and OV[path]
			if v ~= nil then
				if v == NIL then return nil end
				return v
			end
			return get(path, ...)
		end
	end
	_G.printf = function(fmt, ...)
		if type(fmt) == "string" then
			local ok, text = pcall(string.format, fmt, ...)
			text = ok and text or fmt
			if string.find(text, "[IMT]", 1, true) then
				SEEN[#SEEN + 1] = text
				out("mod: %s", text)
			end
		end
		return raw_printf(fmt, ...)
	end
	-- no real death, no timed autosave during a run
	local send = SendScriptCallback
	_G.SendScriptCallback = function(name, ...)
		if name == "actor_on_death" then return end
		return send(name, ...)
	end
	if type(game_autosave_new) == "table" and type(game_autosave_new.autosave) == "function" then
		game_autosave_new.autosave = function()
			ResetTimeEvent("actor", "autosave_new", 600)
			return false
		end
	end
end

function on_game_start()
	local cl = command_line and command_line() or ""
	local id, list = string.match(cl, "%-claudeimt=([%w_%-]+)=([%w_,]+)")
	if not id then return end
	RUN_ID = id
	SAVE = string.match(cl, "server%((.-)/single/alife/load%)")
	S = { i = 1, list = {} }
	for s in string.gmatch(list, "[^,]+") do S.list[#S.list + 1] = s end
	local n, reload, data = results_so_far()
	if n then
		S.i = n + 1
		out("scripts were reloaded by the load")
		if not S.list[S.i] then return end
	end
	out(n and "==== RUN GOES ON %s: %s" or "==== RUN BEGIN %s: %s, save '%s', %s", RUN_ID, list, tostring(SAVE), os.date("%Y-%m-%d"))
	local rname, rstep, rpass, rfail = string.match(reload or "", "^(%S+) (%d+) (%d+) (%S+)$")
	if rname and rname == S.list[S.i] then
		S.resume_step = tonumber(rstep)
		S.resume_pass, S.resume_fail = tonumber(rpass), rfail
		DATA = data
	end
	for k, v in pairs(scenario_values(S.list[S.i])) do OV[k] = v end
	install()
	if imt_mcm then imt_mcm.load_settings() end -- nil in remove_check
	RegisterScriptCallback("actor_on_first_update", actor_on_first_update)
end
T.test("decision 2: a psy death in a psychic field is psy damage with its own switch", function()
	for _, c in ipairs{ { true, false, true }, { false, true, false } } do  -- field, psy, rescued
		local w = base{ mcm = { ["revival_system/causes/cause_psy_field"] = c[1], ["revival_system/causes/cause_psy"] = c[2] } }
		w:run(5000)
		man(w, 5, "us")
		local z = man(w, 1)
		local IA, IS = w.G.IsAnomaly, w.G.IsStalker
		local function is_z(o) return o and o.id and o:id() == z:id() end
		w.G.IsAnomaly = function(o, ...) return is_z(o) or IA(o, ...) end
		w.G.IsStalker = function(o, ...) return not is_z(o) and IS(o, ...) end
		w:hit(w:actor(), z, { type = w.G.hit.telepatic, power = 0.5 })
		die_now(w)
		T.eq(w:seq() ~= nil, c[3])
		if c[3] then T.eq(w:seq().cause, "psy") T.eq(w:seq().why, "psy") end
	end
end)

T.test("decision 3: only wounded enemies left: the fight is won at once and they live; a healthy one keeps it open", function()
	for _, healthy in ipairs{ false, true } do
		local w = base()
		w:run(300)
		local n, e, e2 = man(w, 5, "us"), man(w, 10, "them"), man(w, 12, "them")
		w:hit(w:actor(), e, { power = 1 })
		die_now(w)
		w:run(200)
		T.eq(w:seq().fight, "real")
		w:e(e).wounded, w:e(e2).wounded = true, not healthy
		w.G.revival_system_rescue.update_fight(w.now)
		T.eq(w:seq().outcome, not healthy and "won" or nil)
		T.ok(w:e(e).alive)
		local fl = {}
		w.G.SendScriptCallback("on_enemy_eval", n, e, fl)
		T.eq(fl.result, false, "a rescuer leaves the wounded one alone")
	end
end)

return T.run()
